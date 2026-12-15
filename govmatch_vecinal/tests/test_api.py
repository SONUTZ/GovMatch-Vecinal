from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from govmatch.api import app,store
from govmatch.storage import Store
from .scenario import walkthrough,assert_ok

@pytest.fixture
def client(tmp_path,monkeypatch):
 monkeypatch.setenv('GOVMATCH_DATA_DIR',str(tmp_path));monkeypatch.delenv('GOVMATCH_OPERATOR_TOKEN',raising=False);store.cache_clear()
 with TestClient(app) as client:yield client
 store.cache_clear()
def test_complete_four_report_walkthrough_and_store_reopen(client):
 result=walkthrough(client);reopened=Store(store().root)
 assert all(reopened.tracking(c)['status']=='Resuelto' for c in result['resolved_codes'])
 assert reopened.tracking(result['independent_code'])['status']=='Recibido'
def test_reject_is_persistent_and_does_not_merge(client):
 rows=assert_ok(client.post('/api/demo'))['reports'];a,b=rows
 assert len(assert_ok(client.get('/api/cases/'+a['case_id']))['suggestions'])==1
 assert_ok(client.post('/api/links',json={'source_case_id':a['case_id'],'target_case_id':b['case_id'],'decision':'rechazar','note':'Revisión humana: se conserva separado.'}))
 assert not assert_ok(client.get('/api/cases/'+a['case_id']))['suggestions']
 assert len(assert_ok(client.get('/api/cases'))['cases'])==2
 assert not Store(store().root).suggestions(a['case_id'])
def test_review_missing_location_precision_and_no_automatic_merge(client):
 a=assert_ok(client.post('/api/reports',json={'description':'Hay un bache peligroso en la vía','location':'Calle Los Pinos 120'}));b=assert_ok(client.post('/api/reports',json={'description':'Hay un bache peligroso en la vía','location':'Cerca del parque'}))
 suggestions=assert_ok(client.get('/api/cases/'+a['case_id']))['suggestions'];assert suggestions[0]['comparison']['outcome']=='revision'
 assert client.post('/api/links',json={'source_case_id':b['case_id'],'target_case_id':a['case_id'],'decision':'confirmar'}).status_code==409
 assert len(assert_ok(client.get('/api/cases'))['cases'])==2
def test_synthetic_channels_and_idempotent_demo(client):
 assert client.post('/api/reports',json={'description':'Reporte ficticio de bache en vía','location':'Calle Los Pinos 120','channel':'whatsapp'}).status_code==422
 a=assert_ok(client.post('/api/demo'));b=assert_ok(client.post('/api/demo'));assert a==b
 assert client.post('/api/simulated-reports',json={'description':'Reporte ficticio de bache en vía','location':'Calle Los Pinos 120','channel':'telefono_simulado'}).status_code==201
def test_bad_photos_missing_code_and_coordinates(client):
 assert client.post('/api/media',files={'file':('fake.jpg',b'not an image','image/jpeg')}).status_code==422
 assert client.post('/api/media',files={'file':('large.jpg',b'a'*4_000_001,'image/jpeg')}).status_code==413
 assert client.get('/api/tracking/GV-0000-0000').status_code==404
 assert client.get('/api/media/not-a-file').status_code==404
 assert client.post('/api/reports',json={'description':'Un bache ficticio para revisar','location':'Calle Los Pinos 120','latitude':-8.1}).status_code==422
def test_operator_protection(client,monkeypatch):
 monkeypatch.setenv('GOVMATCH_OPERATOR_TOKEN','demo-test-secret')
 assert client.get('/api/cases').status_code==401
 assert client.post('/api/demo').status_code==401
 assert client.get('/api/cases',headers={'Authorization':'Bearer demo-test-secret'}).status_code==200
 assert client.post('/api/reports',json={'description':'Un bache ficticio para revisar','location':'Calle Los Pinos 120'}).status_code==201

def test_report_metadata_validation_tracking_and_reopen(client):
 payload={'country':'Perú','department':'La Libertad','topic':'Limpieza urbana','title':'Basura acumulada en la vía','description':'Hay basura acumulada que requiere recolección.','location':'Calle Los Pinos 120'}
 created=assert_ok(client.post('/api/reports',json=payload));code=created['code']
 for field in ['country','department','topic','title']:
  assert client.get('/api/tracking/'+code).json()[field]==payload[field]
  assert Store(store().root).tracking(code)[field]==payload[field]
  assert client.get('/api/cases/'+created['case_id']).json()['reports'][0][field]==payload[field]
 for country in ['Perú','Argentina','México','Uruguay','Bolivia']:
  assert client.post('/api/reports',json={**payload,'country':country}).status_code==201
 for invalid in [{'country':'Chile'},{'title':''},{'department':''},{'topic':'No existe'},{'channel':'Teléfono'}]:
  assert client.post('/api/reports',json={**payload,**invalid}).status_code==422
 assert client.post('/api/reports',json={k:v for k,v in payload.items() if k!='title'}).status_code==422

def test_existing_schema_migrates_without_inventing_metadata(tmp_path):
 original=Store(tmp_path);receipt=original.create({'description':'Bache ficticio de un registro anterior','location':'Calle Los Pinos 120'})
 with original.db(True) as db:
  for field in ['country','department','topic','title']:db.execute(f'ALTER TABLE reports DROP COLUMN {field}')
 migrated=Store(tmp_path);tracking=migrated.tracking(receipt['code'])
 assert tracking['status']=='Recibido' and tracking['description']=='Bache ficticio de un registro anterior'
 assert all(tracking[k] is None for k in ['country','department','topic','title'])

def test_municipal_reads_allow_authorization_only_for_configured_origins(client):
 headers={'Origin':'http://localhost:8570','Access-Control-Request-Method':'GET','Access-Control-Request-Headers':'Authorization'}
 response=client.options('/api/cases',headers=headers)
 assert response.status_code==200 and response.headers['access-control-allow-origin']=='http://localhost:8570'
 denied=client.options('/api/cases',headers={**headers,'Origin':'https://untrusted.example'})
 assert denied.status_code==400 and 'access-control-allow-origin' not in denied.headers
