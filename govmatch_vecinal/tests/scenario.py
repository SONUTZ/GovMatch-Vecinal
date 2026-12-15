import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def assert_ok(response):
 assert response.status_code<300,response.text
 return response.json()
def walkthrough(client):
 examples=json.loads((ROOT/'data/demo_reports.json').read_text(encoding='utf8'))
 first=assert_ok(client.post('/api/reports',json={k:examples[0][k] for k in ['description','location']}))
 simulated=assert_ok(client.post('/api/demo'))['reports']
 fourth=assert_ok(client.post('/api/reports',json={k:examples[3][k] for k in ['description','location']}))
 assert first['channel']=='web' and {r['channel'] for r in simulated}=={'whatsapp_simulado','telefono_simulado'}
 detail=assert_ok(client.get('/api/cases/'+first['case_id']))
 assert {c['candidate_case_id'] for c in detail['suggestions']}=={s['case_id'] for s in simulated}
 assert all(c['comparison']['outcome']=='sugerido' for c in detail['suggestions'])
 assert all(not c['comparison']['automatic_link'] for c in detail['suggestions'])
 for candidate in simulated:assert_ok(client.post('/api/links',json={'source_case_id':candidate['case_id'],'target_case_id':first['case_id'],'decision':'confirmar','note':'Mismo bache revisado con texto, dirección y horario.'}))
 detail=assert_ok(client.get('/api/cases/'+first['case_id']));assert detail['report_count']==3 and detail['status']=='Recibido'
 assert len(assert_ok(client.get('/api/cases'))['cases'])==2
 invalid=client.put('/api/cases/'+first['case_id'],json={'status':'Resuelto','area':'Obras públicas','version':detail['version']});assert invalid.status_code==409
 for status in ['Asignado','En atención']:
  assert_ok(client.put('/api/cases/'+first['case_id'],json={'status':status,'area':'Obras públicas','version':detail['version']}));detail=assert_ok(client.get('/api/cases/'+first['case_id']))
 invalid=client.put('/api/cases/'+first['case_id'],json={'status':'Resuelto','area':'Obras públicas','version':detail['version'],'closure_response':'Se reparó el bache ficticio y se verificó el paso.'});assert invalid.status_code==409
 photo=assert_ok(client.post('/api/media?kind=closure',files={'file':('evidencia.jpg',(ROOT/'data/evidencia_resolucion.jpg').read_bytes(),'image/jpeg')}))
 assert_ok(client.put('/api/cases/'+first['case_id'],json={'status':'Resuelto','area':'Obras públicas','version':detail['version'],'photo_id':photo['photo_id'],'closure_response':'Se reparó el bache ficticio y se verificó el paso. Evidencia de demostración.'}))
 codes=[first['code']]+[r['code'] for r in simulated]
 for code in codes:
  view=assert_ok(client.get('/api/tracking/'+code));assert view['status']=='Resuelto';assert view['closure_response'];assert view['last_updated'];assert client.get(view['evidence_photo_url']).status_code==200
 assert assert_ok(client.get('/api/tracking/'+fourth['code']))['status']=='Recibido'
 return {'resolved_codes':codes,'independent_code':fourth['code'],'canonical_case':first['case_id'],'evidence_url':photo['url']}
