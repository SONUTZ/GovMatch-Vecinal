from pathlib import Path
from datetime import datetime,timezone,timedelta
from contextlib import contextmanager
import sqlite3,uuid,secrets,threading,json
from .logic import compare_reports,classify_area

LOCK=threading.RLock()
STATUSES=['Recibido','Asignado','En atención','Resuelto']
def now():return datetime.now(timezone.utc).isoformat()
class Store:
 def __init__(self,root):
  self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True);self.path=self.root/'govmatch.sqlite3'
  with self.db() as db:
   db.executescript('''CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,status TEXT NOT NULL,area TEXT,closure_response TEXT,closure_photo TEXT,updated_at TEXT NOT NULL,version INTEGER NOT NULL,merged_into TEXT REFERENCES cases(id));
CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY,code TEXT NOT NULL UNIQUE,case_id TEXT NOT NULL REFERENCES cases(id),description TEXT NOT NULL,location TEXT NOT NULL,latitude REAL,longitude REAL,created_at TEXT NOT NULL,channel TEXT NOT NULL,photo TEXT,demo_key TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),at TEXT NOT NULL,message TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS decisions(a TEXT NOT NULL,b TEXT NOT NULL,decision TEXT NOT NULL,note TEXT NOT NULL,at TEXT NOT NULL,PRIMARY KEY(a,b));
CREATE TABLE IF NOT EXISTS media(id TEXT PRIMARY KEY,kind TEXT NOT NULL,filename TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS report_case ON reports(case_id);''')
   # Migración aditiva: los registros anteriores conservan códigos y datos originales.
   columns={r['name'] for r in db.execute('PRAGMA table_info(reports)')}
   for field in ['country','department','topic','title']:
    if field not in columns:db.execute(f'ALTER TABLE reports ADD COLUMN {field} TEXT')
   db.commit()
 @contextmanager
 def db(self,write=False):
  with LOCK:
   db=sqlite3.connect(self.path,timeout=20);db.row_factory=sqlite3.Row;db.execute('PRAGMA foreign_keys=ON')
   try:
    if write:db.execute('BEGIN IMMEDIATE')
    yield db
    if write:db.commit()
   except Exception:db.rollback();raise
   finally:db.close()
 def event(self,db,case_id,message):db.execute('INSERT INTO events(case_id,at,message) VALUES(?,?,?)',(case_id,now(),message))
 def add_media(self,media_id,kind,filename):
  with self.db(True) as db:db.execute('INSERT INTO media VALUES(?,?,?,?)',(media_id,kind,filename,now()))
 def media(self,media_id):
  with self.db() as db:
   r=db.execute('SELECT * FROM media WHERE id=?',(media_id,)).fetchone();return dict(r) if r else None
 def create(self,payload,channel='web',demo_key=None,created_at=None):
  with self.db(True) as db:
   if demo_key:
    row=db.execute('SELECT * FROM reports WHERE demo_key=?',(demo_key,)).fetchone()
    if row:return self._receipt(db,dict(row))
   if payload.get('photo_id'):
    photo=db.execute('SELECT * FROM media WHERE id=? AND kind=\'report\'',(payload['photo_id'],)).fetchone()
    if not photo:raise ValueError('La foto inicial no existe o no corresponde a un reporte.')
   case_id='CAS-'+uuid.uuid4().hex[:10].upper();report_id=uuid.uuid4().hex;code='GV-'+secrets.token_hex(2).upper()+'-'+secrets.token_hex(2).upper();created=created_at or now()
   db.execute('INSERT INTO cases VALUES(?,?,NULL,NULL,NULL,?,1,NULL)',(case_id,'Recibido',now()))
   db.execute('INSERT INTO reports(id,code,case_id,description,location,latitude,longitude,created_at,channel,photo,demo_key,country,department,topic,title) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(report_id,code,case_id,payload['description'],payload['location'],payload.get('latitude'),payload.get('longitude'),created,channel,payload.get('photo_id'),demo_key,payload.get('country'),payload.get('department'),payload.get('topic'),payload.get('title')))
   self.event(db,case_id,'Reporte web recibido.' if channel=='web' else 'Reporte recibido por '+channel.replace('_',' ')+'; canal de simulación.')
   row=dict(db.execute('SELECT * FROM reports WHERE id=?',(report_id,)).fetchone());return self._receipt(db,row)
 def _root(self,db,case_id):
  seen=set()
  while case_id not in seen:
   seen.add(case_id);row=db.execute('SELECT * FROM cases WHERE id=?',(case_id,)).fetchone()
   if row is None:return None
   if not row['merged_into']:return dict(row)
   case_id=row['merged_into']
  raise ValueError('Se detectó una vinculación circular.')
 def _receipt(self,db,report):
  case=self._root(db,report['case_id']);return {'code':report['code'],'case_id':case['id'],'status':case['status'],'is_synthetic':True,'channel':report['channel']}
 def tracking(self,code):
  with self.db() as db:
   report=db.execute('SELECT * FROM reports WHERE code=?',(code.strip().upper(),)).fetchone()
   if not report:return None
   report=dict(report);case=self._root(db,report['case_id'])
   return {**{k:report[k] for k in ['country','department','topic','title']},'code':report['code'],'status':case['status'],'area':case['area'],'last_updated':case['updated_at'],'description':report['description'],'location':report['location'],'channel':report['channel'],'is_synthetic':True,'closure_response':case['closure_response'] if case['status']=='Resuelto' else None,'evidence_photo_url':'/api/media/'+case['closure_photo'] if case['status']=='Resuelto' and case['closure_photo'] else None,'history':[dict(e) for e in db.execute('SELECT at,message FROM events WHERE case_id=? ORDER BY id',(case['id'],))]}
 def list_cases(self):
  with self.db() as db:
   cases=[dict(r) for r in db.execute('SELECT * FROM cases WHERE merged_into IS NULL ORDER BY updated_at DESC,id')]
   for c in cases:
    reports=[dict(r) for r in db.execute('SELECT * FROM reports WHERE case_id=? ORDER BY created_at,id',(c['id'],))];c['reports']=reports;c['report_count']=len(reports);c['suggested_area']=classify_area(' '.join(r['description'] for r in reports))
   return cases
 def detail(self,case_id):
  with self.db() as db:
   case=self._root(db,case_id)
   if not case:return None
  case=next(c for c in self.list_cases() if c['id']==case['id']);case['suggestions']=self.suggestions(case['id']);return case
 def suggestions(self,case_id):
  cases=self.list_cases();source=next((c for c in cases if c['id']==case_id),None)
  if not source or source['status']=='Resuelto':return []
  with self.db() as db:rejected={(r['a'],r['b']) for r in db.execute("SELECT a,b FROM decisions WHERE decision='rechazar'")}
  result=[]
  for target in cases:
   if target['id']==case_id or target['status']=='Resuelto' or tuple(sorted([case_id,target['id']])) in rejected:continue
   comparisons=[(compare_reports(a,b),a,b) for a in source['reports'] for b in target['reports']]
   comparison,a,b=max(comparisons,key=lambda x:x[0]['score'])
   if comparison['outcome']=='independiente' or comparison['score']<.20:continue
   result.append({'candidate_case_id':target['id'],'codes':[r['code'] for r in target['reports']],'description':b['description'],'location':b['location'],'source_code':a['code'],'candidate_code':b['code'],'comparison':comparison})
  return sorted(result,key=lambda c:-c['comparison']['score'])
 def decide_link(self,source_id,target_id,decision,note=''):
  with self.db(True) as db:
   source,target=self._root(db,source_id),self._root(db,target_id)
   if not source or not target:raise LookupError('No se encontró uno de los casos.')
   if source['id']==target['id']:raise ValueError('Los reportes ya pertenecen al mismo caso.')
   a,b=sorted([source['id'],target['id']]);srows=[dict(r) for r in db.execute('SELECT * FROM reports WHERE case_id=?',(source['id'],))];trows=[dict(r) for r in db.execute('SELECT * FROM reports WHERE case_id=?',(target['id'],))]
   comparison=max((compare_reports(x,y) for x in srows for y in trows),key=lambda r:r['score'])
   if decision=='confirmar':
    if source['status']!='Recibido' or target['status']=='Resuelto':raise ValueError('Vincula el reporte recibido antes de asignarlo; un caso resuelto no admite esta operación.')
    if comparison['outcome']=='independiente':raise ValueError('Las señales son incompatibles. El caso debe conservarse independiente; revisa los datos antes de vincular.')
    if comparison['outcome']=='revision' and len(note.strip())<10:raise ValueError('La evidencia es insuficiente. Registra un motivo de revisión de al menos 10 caracteres antes de confirmar.')
    db.execute('UPDATE reports SET case_id=? WHERE case_id=?',(target['id'],source['id']))
    db.execute('UPDATE cases SET merged_into=?,updated_at=?,version=version+1 WHERE id=?',(target['id'],now(),source['id']))
    db.execute('UPDATE cases SET updated_at=?,version=version+1 WHERE id=?',(now(),target['id']))
    self.event(db,target['id'],'Vinculación confirmada por operador: '+', '.join(r['code'] for r in srows)+'. '+note.strip())
   db.execute('INSERT INTO decisions VALUES(?,?,?,?,?) ON CONFLICT(a,b) DO UPDATE SET decision=excluded.decision,note=excluded.note,at=excluded.at',(a,b,decision,note.strip(),now()))
   return {'decision':decision,'case_id':target['id'],'comparison':comparison,'affected_codes':[r['code'] for r in srows] if decision=='confirmar' else []}
 def update_case(self,case_id,status,area,closure_response,photo_id,version):
  with self.db(True) as db:
   case=self._root(db,case_id)
   if not case:raise LookupError('El caso no existe.')
   if version!=case['version']:raise ValueError('El caso cambió. Recarga su ficha antes de guardar.')
   current=STATUSES.index(case['status']);requested=STATUSES.index(status)
   if requested not in [current,current+1]:raise ValueError('El flujo es Recibido → Asignado → En atención → Resuelto. No se pueden saltar etapas.')
   if status!='Recibido' and not area:raise ValueError('Debes asignar un área responsable.')
   if status=='Resuelto':
    if len((closure_response or '').strip())<10:raise ValueError('La respuesta de cierre debe tener al menos 10 caracteres.')
    photo=db.execute("SELECT id FROM media WHERE id=? AND kind='closure'",(photo_id,)).fetchone()
    if not photo:raise ValueError('Adjunta una foto válida de evidencia de resolución.')
   else:closure_response=None;photo_id=None
   updated=now();db.execute('UPDATE cases SET status=?,area=?,closure_response=?,closure_photo=?,updated_at=?,version=version+1 WHERE id=?',(status,area,closure_response,photo_id,updated,case['id']))
   self.event(db,case['id'],f'Operador: estado {status}. Área responsable: {area or "sin asignar"}.')
   return {'case_id':case['id'],'status':status,'version':version+1,'updated_at':updated}
