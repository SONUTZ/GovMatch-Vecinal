from pathlib import Path
from datetime import datetime,timedelta,timezone,date
from functools import lru_cache
from typing import Literal
import os,csv,io,json,secrets,sqlite3,threading,hashlib,re
from dataclasses import asdict
from fastapi import FastAPI,HTTPException,Query,UploadFile,File,Depends,Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response,FileResponse
from pydantic import BaseModel,Field,ConfigDict,model_validator
from . import store
from .demo import TOPICS,STATUSES,PRIORITIES,REFERENCE_DATE

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title='GovMatch Vecinal API',version='2.0.0')
@app.get('/api/kaggle-data')
def kaggle_reference():
 from .kaggle_data import kaggle_data
 try:return kaggle_data()
 except (ValueError,FileNotFoundError) as exc:raise HTTPException(503,str(exc))

@app.get('/api/kaggle-files/{filename}')
def kaggle_file(filename:Literal['vw_Desafios_01.csv','vw_Directorio_Startups_GovTech.csv']):
 from govmatch.data import find_data_root
 try:path=find_data_root()/filename
 except ValueError as exc:raise HTTPException(503,str(exc))
 if not path.is_file():raise HTTPException(404,'No se encuentra el CSV de referencia.')
 return FileResponse(path,filename=filename,media_type='text/csv; charset=utf-8',headers={'X-Content-Type-Options':'nosniff'})
origins=os.environ.get('GOVMATCH_CORS','http://localhost:8570,http://127.0.0.1:8570').split(',')
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in origins if x.strip()],allow_methods=['GET','POST','PUT','DELETE'],allow_headers=['Content-Type','Authorization'],allow_credentials=False)
def write_access(authorization:str|None=Header(None)):
 expected=os.environ.get('GOVMATCH_WRITE_TOKEN')
 if expected and not secrets.compare_digest(authorization or '',f'Bearer {expected}'):raise HTTPException(401,'Se requiere una credencial de escritura válida.')
 if os.environ.get('GOVMATCH_ENV')=='production' and not expected:raise HTTPException(503,'La escritura está deshabilitada hasta configurar la autenticación del backend.')
class Complaint(BaseModel):
 model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
 country:str=Field(min_length=2,max_length=80)
 department:str=Field(min_length=2,max_length=100)
 topic:str=Field(min_length=2,max_length=100)
 title:str=Field(min_length=5,max_length=160)
 description:str=Field(min_length=10,max_length=3000)
 status:Literal['Pendiente','En proceso','Resuelto','Cerrado']='Pendiente'
 priority:Literal['Alta','Media','Baja']='Media'
 channel:Literal['WhatsApp','Web','Teléfono','Presencial','Correo','Otro']='Web'
 created_at:datetime
 first_response_at:datetime|None=None
 resolved_at:datetime|None=None
 due_at:datetime|None=None
 @model_validator(mode='after')
 def dates(self):
  for key in ['created_at','first_response_at','resolved_at','due_at']:
   value=getattr(self,key)
   if value:setattr(self,key,(value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value).astimezone(timezone.utc))
  if self.due_at is None:self.due_at=self.created_at+timedelta(days=7)
  if self.due_at<self.created_at:raise ValueError('El plazo no puede ser anterior al ingreso.')
  if self.first_response_at and self.first_response_at<self.created_at:raise ValueError('La primera respuesta no puede ser anterior al ingreso.')
  if self.resolved_at and self.resolved_at<self.created_at:raise ValueError('La resolución no puede ser anterior al ingreso.')
  if self.first_response_at and self.resolved_at and self.first_response_at>self.resolved_at:raise ValueError('La respuesta no puede ser posterior a la resolución.')
  if self.status in ['Resuelto','Cerrado'] and self.resolved_at is None:raise ValueError('Indica la fecha de resolución para este estado.')
  if self.status in ['Pendiente','En proceso'] and self.resolved_at is not None:raise ValueError('Un reclamo abierto no debe tener fecha de resolución.')
  return self
class UpdateComplaint(Complaint):
 revision:int=Field(ge=1)
def serialized(value):return value.model_dump(mode='json')
def filters(country=None,department=None,topic=None,status=None,priority=None,start=None,end=None,search=None):return dict(country=country,department=department,topic=topic,status=status,priority=priority,start=start.isoformat() if isinstance(start,date) else start,end=end.isoformat() if isinstance(end,date) else end,search=search)
@app.get('/api/health')
def health():return {'app':'govmatch-vecinal','version':'2.0.0','storage':'sqlite','model_available':(ROOT/'models/Qwen2.5-0.5B-Instruct/config.json').exists(),'write_protected':bool(os.environ.get('GOVMATCH_WRITE_TOKEN'))}
@app.get('/api/dashboard')
def dashboard(source:Literal['demo','real']='demo',country:str|None=None,department:str|None=None,topic:str|None=None,status:str|None=None,priority:str|None=None,start:date|None=None,end:date|None=None,search:str|None=Query(None,max_length=100),authorization:str|None=Header(None)):
 if source=='real':write_access(authorization)
 rows=store.all_records(source);chosen=store.filtered(rows,filters(country,department,topic,status,priority,start,end,search))
 return {'summary':store.summarize(chosen,source),'available_total':len(rows),'filters':{'countries':sorted({r['country'] for r in rows}),'departments':sorted({r['department'] for r in rows if not country or r['country']==country}),'topics':sorted({r['topic'] for r in rows}),'statuses':STATUSES,'priorities':PRIORITIES}}
@app.get('/api/complaints')
def complaints(source:Literal['demo','real']='demo',country:str|None=None,department:str|None=None,topic:str|None=None,status:str|None=None,priority:str|None=None,start:date|None=None,end:date|None=None,search:str|None=Query(None,max_length=100),page:int=Query(1,ge=1),limit:int=Query(12,ge=1,le=5000),authorization:str|None=Header(None)):
 if source=='real':write_access(authorization)
 rows=store.filtered(store.all_records(source),filters(country,department,topic,status,priority,start,end,search));offset=(page-1)*limit
 return {'items':rows[offset:offset+limit],'total':len(rows),'page':page,'limit':limit,'source':source}
@app.post('/api/complaints',dependencies=[Depends(write_access)],status_code=201)
def create(value:Complaint,source:Literal['demo','real']='real'):return store.create_record(serialized(value),source)
@app.put('/api/complaints/{record_id}',dependencies=[Depends(write_access)])
def update(record_id:str,value:UpdateComplaint):
 payload=serialized(value);revision=payload.pop('revision')
 try:result=store.update_record(record_id,payload,revision)
 except ValueError as exc:raise HTTPException(409,str(exc))
 if result is None:raise HTTPException(404,'El reclamo no existe.')
 return result
@app.delete('/api/complaints/{record_id}',dependencies=[Depends(write_access)])
def delete(record_id:str):
 if not store.delete_record(record_id):raise HTTPException(404,'El reclamo no existe.')
 return {'deleted':record_id}
@app.get('/api/complaints-export')
def export(source:Literal['demo','real']='demo',authorization:str|None=Header(None)):
 if source=='real':write_access(authorization)
 rows=store.all_records(source);out=io.StringIO();writer=csv.DictWriter(out,fieldnames=store.FIELDS);writer.writeheader();writer.writerows({k:("'"+v if isinstance(v,str) and re.match(r'^\s*[=+@-]',v) else v) for k,v in row.items()} for row in rows)
 return Response('\ufeff'+out.getvalue(),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':f'attachment; filename="reclamos_{source}.csv"'})
def parse_upload(content,source='real'):
 if len(content)>2_000_000:raise HTTPException(413,'El CSV debe ocupar menos de 2 MB.')
 try:text=content.decode('utf-8-sig');reader=csv.DictReader(io.StringIO(text));records=[];errors=[]
 except UnicodeError:raise HTTPException(422,'Usa un CSV codificado en UTF-8.')
 if not reader.fieldnames or not {'country','department','topic','title','description','created_at'}.issubset(reader.fieldnames):raise HTTPException(422,'Faltan columnas: country, department, topic, title, description, created_at.')
 for index,row in enumerate(reader,2):
  if index>2001:raise HTTPException(413,'Importa hasta 2.000 registros por archivo.')
  try:
   if source=='real' and str(row.get('source','')).lower().strip() in ['demo','ficticio','ficticia']:raise ValueError('El archivo identifica esta fila como ficticia; no se puede importar como registro real.')
   payload={k:v for k,v in row.items() if k in Complaint.model_fields and v not in ['',None]}
   records.append(serialized(Complaint.model_validate(payload)))
  except Exception as exc:errors.append({'record':index,'reason':str(exc)[:350]})
 return records,errors
@app.post('/api/import/preview',dependencies=[Depends(write_access)])
async def preview(source:Literal['demo','real']='real',file:UploadFile=File(...)):
 content=await file.read(2_000_001);records,errors=parse_upload(content,source)
 with store.connection() as db:duplicate=bool(db.execute('SELECT 1 FROM imports WHERE source=? AND file_hash=?',(source,hashlib.sha256(content).hexdigest())).fetchone())
 if duplicate:errors.append({'record':0,'reason':'Este archivo ya fue importado en la fuente seleccionada.'})
 return {'valid_records':len(records),'errors':errors[:30],'error_count':len(errors),'sample':records[:5],'can_import':bool(records) and not errors}
@app.post('/api/import',dependencies=[Depends(write_access)])
async def import_file(source:Literal['demo','real']='real',file:UploadFile=File(...)):
 content=await file.read(2_000_001);records,errors=parse_upload(content,source);file_hash=hashlib.sha256(content).hexdigest()
 if errors or not records:raise HTTPException(422,{'message':'No se importó ningún registro. Corrige todos los errores.','errors':errors[:30]})
 # One transaction: a failed row cannot leave a partially imported file.
 from uuid import uuid4
 with store.connection() as db:
  if db.execute('SELECT 1 FROM imports WHERE source=? AND file_hash=?',(source,file_hash)).fetchone():raise HTTPException(409,'El archivo ya fue importado en esta fuente.')
  for payload in records:
   row={'id':('DEMO-' if source=='demo' else 'REC-')+uuid4().hex[:12].upper(),'source':source,**payload,'updated_at':store.utcnow(),'revision':1}
   db.execute('INSERT INTO complaints ('+','.join(store.FIELDS)+') VALUES ('+','.join('?' for _ in store.FIELDS)+')',[row.get(k) for k in store.FIELDS])
  db.execute('INSERT INTO audit(action,complaint_id,at) VALUES (?,?,?)',('import',str(len(records)),store.utcnow()));db.execute('INSERT INTO imports VALUES (?,?,?,?)',(source,file_hash,len(records),store.utcnow()));db.commit()
 return {'imported':len(records),'source':source,'is_synthetic':source=='demo'}
@lru_cache(maxsize=1)
def official_resources():
 from govmatch import load_data,GovMatch
 data=load_data();return data,GovMatch(data)
@app.get('/api/official')
def official():
 data,_=official_resources()
 return {'catalog_records':len(data['catalog']),'challenge_records':len(data['challenges']),'challenges':data['challenges'],'maturity':data['maturity'].to_dict('records'),'catalog':data['catalog'][['candidate_id','nombre_empresa','sector_vertical','pagina_web','record_number','source_file']].to_dict('records'),'note':'Los retos son respuestas anónimas; no son reclamos individuales ni tienen geografía enlazable.'}
class Recommendation(BaseModel):
 model_config=ConfigDict(extra='forbid')
 query:str=Field(min_length=10,max_length=6000)
 channel:str=Field(default='desconocido',max_length=100)
 tools:str=Field(default='desconocido',max_length=200)
 technical_capacity:Literal['limitada','integracion','desconocida']='desconocida'
 budget:Literal['limitado','disponible','desconocido']='desconocido'
 country:str=Field(default='desconocido',max_length=80)
 hard_requirements:list[Literal['offline_certificado','codigo_abierto','on_premise']]=Field(default_factory=list,max_length=3)
 use_model:bool=False
@lru_cache(maxsize=2)
def recommendation_service(use_model:bool=False):
 from govmatch.service import RecommendationService
 from govmatch.web import WebVerifier
 data,engine=official_resources();model=None
 if use_model:
  from govmatch.model import OpenModel
  manifest=json.loads((ROOT/'model_manifest.json').read_text())
  model=OpenModel(ROOT/manifest['local_folder'],revision=manifest['revision'])
 return RecommendationService(data,verifier=WebVerifier(ROOT/'.cache/web',allow_search=True),model=model,engine=engine)

@app.post('/api/recommendations',dependencies=[Depends(write_access)])
def recommend(value:Recommendation):
 from govmatch import MunicipalityProfile
 try:
  service=recommendation_service(value.use_model)
  profile=MunicipalityProfile(value.channel,value.tools,value.technical_capacity,value.budget,value.country,tuple(value.hard_requirements))
  return service.recommend(value.query,profile)
 except ValueError as exc:raise HTTPException(422,str(exc))
