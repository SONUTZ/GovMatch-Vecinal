from pathlib import Path
from functools import lru_cache
from typing import Literal
from datetime import datetime,timezone,timedelta
import json,os,secrets,uuid,io,warnings
from fastapi import FastAPI,HTTPException,UploadFile,File,Depends,Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ConfigDict,model_validator
from PIL import Image,ImageOps,UnidentifiedImageError
from .storage import Store,STATUSES
from .logic import AREAS,classify_area

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title='GovMatch Vecinal · prototipo operativo',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=[v.strip() for v in os.environ.get('GOVMATCH_PORTAL_ORIGINS','http://localhost:8570,http://127.0.0.1:8570').split(',') if v.strip()],allow_methods=['GET'],allow_headers=['Authorization'])
@lru_cache
def store():return Store(os.environ.get('GOVMATCH_DATA_DIR',str(ROOT/'.runtime')))
def operator(authorization:str|None=Header(None)):
 token=os.environ.get('GOVMATCH_OPERATOR_TOKEN')
 if token and not secrets.compare_digest(authorization or '',f'Bearer {token}'):raise HTTPException(401,'Clave de operador requerida.')
class Report(BaseModel):
 model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
 country:Literal['Perú','Argentina','México','Uruguay','Bolivia']|None=None
 department:str|None=Field(None,min_length=2,max_length=100)
 topic:Literal['Limpieza urbana','Vías y baches','Alumbrado público','Agua y saneamiento','Convivencia vecinal','Otro']|None=None
 title:str|None=Field(None,min_length=5,max_length=160)
 description:str=Field(min_length=10,max_length=2000)
 location:str=Field(min_length=5,max_length=200)
 latitude:float|None=Field(None,ge=-90,le=90)
 longitude:float|None=Field(None,ge=-180,le=180)
 photo_id:str|None=Field(None,max_length=40)
 @model_validator(mode='after')
 def coordinates(self):
  metadata=[self.country,self.department,self.topic,self.title]
  if any(v is not None for v in metadata) and not all(v is not None for v in metadata):raise ValueError('Completa país, departamento / región, problemática y título.')
  if (self.latitude is None)!=(self.longitude is None):raise ValueError('Indica latitud y longitud juntas o deja ambas vacías.')
  return self
class SimulatedReport(Report):channel:Literal['whatsapp_simulado','telefono_simulado']
class LinkDecision(BaseModel):
 model_config=ConfigDict(extra='forbid')
 source_case_id:str=Field(max_length=40)
 target_case_id:str=Field(max_length=40)
 decision:Literal['confirmar','rechazar']
 note:str=Field(default='',max_length=500)
class UpdateCase(BaseModel):
 model_config=ConfigDict(extra='forbid')
 status:Literal['Recibido','Asignado','En atención','Resuelto']
 area:str|None=Field(None,max_length=80)
 closure_response:str|None=Field(None,max_length=2000)
 photo_id:str|None=Field(None,max_length=40)
 version:int=Field(ge=1)
def run(operation):
 try:return operation()
 except LookupError as e:raise HTTPException(404,str(e))
 except ValueError as e:raise HTTPException(409,str(e))
@app.get('/api/health')
def health():return {'app':'govmatch-vecinal-operativo','synthetic':True,'operator_protected':bool(os.environ.get('GOVMATCH_OPERATOR_TOKEN'))}
@app.get('/api/config')
def config():
 reference=json.loads((ROOT/'data/challenge_reference.json').read_text(encoding='utf8')) if (ROOT/'data/challenge_reference.json').exists() else {'status':'no_disponible','instruction':'Coloca GovMatch_Vecinal_Entrega.zip o vw_Desafios_01.csv en data/reference/.'}
 return {'statuses':STATUSES,'areas':list(AREAS)+['Revisión municipal'],'countries':['Perú','Argentina','México','Uruguay','Bolivia'],'topics':['Limpieza urbana','Vías y baches','Alumbrado público','Agua y saneamiento','Convivencia vecinal','Otro'],'challenge':reference,'web_examples':json.loads((ROOT/'data/demo_reports.json').read_text(encoding='utf8')),'is_synthetic':True}
@app.get('/api/demo-image/{kind}')
def demo_image(kind:Literal['report','closure']):return FileResponse(ROOT/'data'/('foto_reporte.jpg' if kind=='report' else 'evidencia_resolucion.jpg'),media_type='image/jpeg')
@app.post('/api/reports',status_code=201)
def create_report(value:Report):return run(lambda:store().create(value.model_dump(),channel='web'))
@app.post('/api/simulated-reports',dependencies=[Depends(operator)],status_code=201)
def simulated(value:SimulatedReport):
 data=value.model_dump();channel=data.pop('channel');return run(lambda:store().create(data,channel=channel))
@app.post('/api/demo',dependencies=[Depends(operator)])
def prepare_demo():
 examples=json.loads((ROOT/'data/demo_reports.json').read_text(encoding='utf8'));results=[]
 for i,row in enumerate(examples[1:3]):
  payload=Report(description=row['description'],location=row['location']).model_dump()
  result=store().create(payload,row['channel'],demo_key=row['id'],created_at=(datetime.now(timezone.utc)-timedelta(minutes=20-i*10)).isoformat());results.append(result)
 return {'reports':results,'note':'Solo WhatsApp y teléfono simulados. Crea los dos reportes web usando el formulario del vecino. No se borran ni reinician registros.'}
@app.get('/api/tracking/{code}')
def tracking(code:str):
 result=store().tracking(code)
 if not result:raise HTTPException(404,'Código no encontrado. Revisa los caracteres y guiones.')
 return result
@app.get('/api/cases',dependencies=[Depends(operator)])
def cases():return {'cases':store().list_cases()}
@app.get('/api/cases/{case_id}',dependencies=[Depends(operator)])
def detail(case_id:str):
 result=store().detail(case_id)
 if not result:raise HTTPException(404,'El caso no existe.')
 return result
@app.post('/api/links',dependencies=[Depends(operator)])
def link(value:LinkDecision):return run(lambda:store().decide_link(value.source_case_id,value.target_case_id,value.decision,value.note))
@app.put('/api/cases/{case_id}',dependencies=[Depends(operator)])
def update(case_id:str,value:UpdateCase):
 if value.area and value.area not in list(AREAS)+['Revisión municipal']:raise HTTPException(422,'Selecciona un área del listado.')
 return run(lambda:store().update_case(case_id,**value.model_dump()))
@app.post('/api/media')
async def upload(kind:Literal['report','closure']='report',file:UploadFile=File(...),authorization:str|None=Header(None)):
 if kind=='closure':operator(authorization)
 content=await file.read(4_000_001)
 if len(content)>4_000_000:raise HTTPException(413,'La imagen debe ocupar menos de 4 MB.')
 try:
  with warnings.catch_warnings():
   warnings.simplefilter('error',Image.DecompressionBombWarning)
   image=Image.open(io.BytesIO(content))
   if image.width*image.height>20_000_000:raise ValueError('Imagen demasiado grande.')
   image.load();image=ImageOps.exif_transpose(image).convert('RGB');image.thumbnail((1600,1600))
 except (UnidentifiedImageError,OSError,ValueError,Image.DecompressionBombError,Image.DecompressionBombWarning):raise HTTPException(422,'Adjunta una foto JPEG, PNG o WebP válida; no se admite contenido ejecutable ni archivos falsos.')
 media_id=uuid.uuid4().hex;directory=store().root/'media';directory.mkdir(exist_ok=True);filename=media_id+'.jpg';image.save(directory/filename,'JPEG',quality=88);store().add_media(media_id,kind,filename)
 return {'photo_id':media_id,'url':'/api/media/'+media_id,'kind':kind,'note':'Imagen normalizada sin metadatos EXIF.'}
@app.get('/api/media/{media_id}')
def media(media_id:str):
 value=store().media(media_id)
 if not value:raise HTTPException(404,'La foto no existe.')
 return FileResponse(store().root/'media'/value['filename'],media_type='image/jpeg',headers={'X-Content-Type-Options':'nosniff'})
if (ROOT/'web/dist').is_dir():app.mount('/',StaticFiles(directory=ROOT/'web/dist',html=True),name='web')
