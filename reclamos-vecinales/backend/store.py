from pathlib import Path
from datetime import datetime,timezone
import sqlite3,json,os,uuid,statistics,threading
from collections import Counter,defaultdict
from contextlib import contextmanager
from .demo import demo_records,REFERENCE_DATE

FIELDS=['id','source','country','department','topic','title','description','status','priority','channel','created_at','first_response_at','resolved_at','due_at','updated_at','revision']
_initialization_lock=threading.Lock()
_initialized_paths=set()
def utcnow():return datetime.now(timezone.utc).isoformat()
def database_path():return Path(os.environ.get('GOVMATCH_DB',str(Path(__file__).resolve().parents[1]/'.runtime/vecinal.sqlite3')))
@contextmanager
def connection():
 path=database_path();path.parent.mkdir(parents=True,exist_ok=True)
 db=sqlite3.connect(path,timeout=30);db.row_factory=sqlite3.Row;db.execute('PRAGMA foreign_keys=ON');db.execute('PRAGMA busy_timeout=30000')
 try:
  with _initialization_lock:
   key=str(path.resolve())
   if key not in _initialized_paths:
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY,value TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS complaints (id TEXT PRIMARY KEY,source TEXT NOT NULL CHECK(source IN (\'demo\',\'real\')),country TEXT NOT NULL,department TEXT NOT NULL,topic TEXT NOT NULL,title TEXT NOT NULL,description TEXT NOT NULL,status TEXT NOT NULL,priority TEXT NOT NULL,channel TEXT NOT NULL,created_at TEXT NOT NULL,first_response_at TEXT,resolved_at TEXT,due_at TEXT NOT NULL,updated_at TEXT NOT NULL,revision INTEGER NOT NULL)')
    db.execute('CREATE INDEX IF NOT EXISTS complaint_filters ON complaints(source,country,department,status,created_at)')
    db.execute('CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY,action TEXT NOT NULL,complaint_id TEXT,at TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS imports (source TEXT NOT NULL,file_hash TEXT NOT NULL,records INTEGER NOT NULL,at TEXT NOT NULL,PRIMARY KEY(source,file_hash))')
    if not db.execute("SELECT 1 FROM settings WHERE key='demo_seed_v1'").fetchone():
     rows=demo_records();db.executemany('INSERT OR IGNORE INTO complaints ('+','.join(FIELDS)+') VALUES ('+','.join('?' for _ in FIELDS)+')',[[r.get(k) for k in FIELDS] for r in rows]);db.execute("INSERT OR IGNORE INTO settings VALUES ('demo_seed_v1','480')")
    db.commit();_initialized_paths.add(key)
  yield db
 except Exception:db.rollback();raise
 finally:db.close()
def all_records(source='demo'):
 with connection() as db:return [dict(r) for r in db.execute('SELECT * FROM complaints WHERE source=? ORDER BY created_at DESC,id',(source,))]
def filtered(records,filters):
 return [r for r in records if all(not filters.get(k) or r[k]==filters[k] for k in ['country','department','topic','status','priority']) and (not filters.get('start') or r['created_at'][:10]>=filters['start']) and (not filters.get('end') or r['created_at'][:10]<=filters['end']) and (not filters.get('search') or filters['search'].casefold() in (' '.join(str(r[k]) for k in ['id','title','country','department','topic'])).casefold())]
def reference(source):return datetime.fromisoformat(REFERENCE_DATE+'T23:59:59+00:00') if source=='demo' else datetime.now(timezone.utc)
def summarize(records,source='demo'):
 now=reference(source)
 def date(s):return datetime.fromisoformat(s)
 def group(key):return [{'name':k,'value':n} for k,n in sorted(Counter(r[key] for r in records).items(),key=lambda x:(-x[1],x[0]))]
 resolved=[r for r in records if r['status'] in ['Resuelto','Cerrado']]
 overdue=[r for r in records if r['status'] not in ['Resuelto','Cerrado'] and date(r['due_at'])<now]
 matured=[r for r in records if date(r['due_at'])<=now]
 ontime=[r for r in matured if r['resolved_at'] and date(r['resolved_at'])<=date(r['due_at'])]
 hours=[(date(r['first_response_at'])-date(r['created_at'])).total_seconds()/3600 for r in records if r['first_response_at']]
 daily=defaultdict(lambda:{'received':0,'resolved':0})
 for r in records:
  daily[r['created_at'][:10]]['received']+=1
  if r['resolved_at']:daily[r['resolved_at'][:10]]['resolved']+=1
 dates=sorted(daily)
 alerts=[{**r,'alert_reason':'Plazo simulado vencido' if r['id'] in {x['id'] for x in overdue} and source=='demo' else 'Plazo vencido' if r['id'] in {x['id'] for x in overdue} else 'Prioridad alta'} for r in records if r in overdue or (r['priority']=='Alta' and r['status'] not in ['Resuelto','Cerrado'])]
 alerts.sort(key=lambda r:(r['due_at'],r['id']))
 return {'total':len(records),'resolved':len(resolved),'open':len(records)-len(resolved),'overdue':len(overdue),'high_priority':sum(r['priority']=='Alta' and r['status'] not in ['Resuelto','Cerrado'] for r in records),'resolved_pct':round(len(resolved)/len(records)*100,1) if records else 0,'median_response_hours':round(statistics.median(hours),1) if hours else None,'response_denominator':len(hours),'sla_pct':round(len(ontime)/len(matured)*100,1) if matured else None,'sla_denominator':len(matured),'sla_ontime':len(ontime),'by_country':group('country'),'by_department':group('department'),'by_topic':group('topic'),'by_status':group('status'),'by_channel':group('channel'),'timeline':[{'date':d,**daily[d]} for d in dates],'attention':alerts[:8],'reference_date':now.date().isoformat(),'source':source,'is_synthetic':source=='demo','note':'Datos ficticios. Plazo ilustrativo de siete días calendario.' if source=='demo' else 'Registros aportados por el usuario; revisar calidad y plazos configurados.'}
def create_record(data,source='real'):
 now=utcnow();row={'id':('DEMO-' if source=='demo' else 'REC-')+uuid.uuid4().hex[:10].upper(),'source':source,**data,'updated_at':now,'revision':1}
 with connection() as db:
  db.execute('INSERT INTO complaints ('+','.join(FIELDS)+') VALUES ('+','.join('?' for _ in FIELDS)+')',[row.get(k) for k in FIELDS]);db.execute('INSERT INTO audit(action,complaint_id,at) VALUES (?,?,?)',('create',row['id'],now));db.commit()
 return row
def update_record(record_id,data,expected_revision):
 with connection() as db:
  existing=db.execute('SELECT * FROM complaints WHERE id=?',(record_id,)).fetchone()
  if not existing:return None
  if existing['revision']!=expected_revision:raise ValueError('El registro cambió. Recarga antes de guardar para no sobrescribir otra edición.')
  row={**dict(existing),**data,'updated_at':utcnow(),'revision':expected_revision+1}
  db.execute('UPDATE complaints SET '+','.join(f'{k}=?' for k in FIELDS if k!='id')+' WHERE id=?',[row[k] for k in FIELDS if k!='id']+[record_id]);db.execute('INSERT INTO audit(action,complaint_id,at) VALUES (?,?,?)',('update',record_id,utcnow()));db.commit();return row
def delete_record(record_id):
 with connection() as db:
  count=db.execute('DELETE FROM complaints WHERE id=?',(record_id,)).rowcount
  if count:db.execute('INSERT INTO audit(action,complaint_id,at) VALUES (?,?,?)',('delete',record_id,utcnow()))
  db.commit();return count>0
