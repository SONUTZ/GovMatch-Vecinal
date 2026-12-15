from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,io,shutil,json
import pytest
from fastapi.testclient import TestClient
from backend.app import app,Complaint
from backend.demo import demo_records,REFERENCE_DATE
from backend import store
from govmatch import load_data,default_challenge,GovMatch,MunicipalityProfile

@pytest.fixture
def client(tmp_path,monkeypatch):
 monkeypatch.setenv('GOVMATCH_DB',str(tmp_path/'test.sqlite3'));monkeypatch.delenv('GOVMATCH_WRITE_TOKEN',raising=False);monkeypatch.delenv('GOVMATCH_ENV',raising=False)
 with TestClient(app) as c:yield c
def payload():return {'country':'Perú','department':'La Libertad','topic':'Limpieza urbana','title':'Registro de prueba','description':'Descripción de prueba sin datos personales.','created_at':'2026-12-01T10:00:00Z','status':'Pendiente','priority':'Alta','channel':'Web'}
def test_demo_is_deterministic_and_labeled():
 a=demo_records();assert a==demo_records();assert len(a)==480;assert {r['source'] for r in a}=={'demo'};assert len({r['id'] for r in a})==480
def test_concurrent_initial_reads_do_not_lock_database(client):
 paths=['/api/dashboard','/api/complaints?limit=2']*4
 with ThreadPoolExecutor(max_workers=4) as pool:responses=list(pool.map(client.get,paths))
 assert all(r.status_code==200 for r in responses)
 assert client.get('/api/dashboard').json()['summary']['total']==480
def test_dashboard_numbers_and_geography(client):
 response=client.get('/api/dashboard');assert response.status_code==200;r=response.json();s=r['summary'];assert s['total']==480 and s['is_synthetic'];assert sum(x['value'] for x in s['by_country'])==480;assert sum(x['value'] for x in s['by_topic'])==480;assert s['open']+s['resolved']==480
 country=s['by_country'][0]['name'];selected=client.get('/api/dashboard',params={'country':country}).json();assert selected['summary']['total']==s['by_country'][0]['value'];assert len(selected['summary']['by_country'])==1
 assert client.get('/api/dashboard?source=real').json()['summary']['total']==0
def test_demo_seeds_once_and_persists_edits(client):
 row=client.get('/api/complaints').json()['items'][0];assert client.delete('/api/complaints/'+row['id']).status_code==200
 assert client.get('/api/dashboard').json()['summary']['total']==479
 assert client.get('/api/dashboard').json()['summary']['total']==479
def test_create_update_revision_delete(client):
 result=client.post('/api/complaints?source=real',json=payload());assert result.status_code==201;row=result.json();assert row['source']=='real'
 body={**payload(),'title':'Registro actualizado','revision':1}
 updated=client.put('/api/complaints/'+row['id'],json=body);assert updated.status_code==200 and updated.json()['revision']==2
 assert client.put('/api/complaints/'+row['id'],json=body).status_code==409
 assert client.get('/api/dashboard?source=real').json()['summary']['total']==1
 assert client.get('/api/dashboard?source=demo').json()['summary']['total']==480
 assert client.delete('/api/complaints/'+row['id']).status_code==200
 assert client.delete('/api/complaints/'+row['id']).status_code==404
def test_dates_and_resolution_validation(client):
 p=payload();p['due_at']='2026-11-01T12:00:00Z';assert client.post('/api/complaints',json=p).status_code==422
 p=payload();p['status']='Resuelto';assert client.post('/api/complaints',json=p).status_code==422
 p=payload();p['created_at']='2026-12-01T10:00:00-05:00';r=client.post('/api/complaints',json=p);assert r.status_code==201 and '15:00:00' in r.json()['created_at']
def make_csv(rows):
 out=io.StringIO();writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows);return out.getvalue().encode('utf8')
def test_import_atomic_preview_and_duplicates(client):
 data=make_csv([payload(),{**payload(),'created_at':'no-es-fecha'}]);files={'file':('reclamos.csv',data,'text/csv')}
 preview=client.post('/api/import/preview',files=files);assert preview.status_code==200 and preview.json()['error_count']==1
 assert client.post('/api/import',files=files).status_code==422
 assert client.get('/api/dashboard?source=real').json()['summary']['total']==0
 files={'file':('reclamos.csv',make_csv([payload()]),'text/csv')}
 assert client.post('/api/import',files=files).json()['imported']==1
 assert client.post('/api/import',files=files).status_code==409
 assert not client.post('/api/import/preview',files=files).json()['can_import']
def test_cannot_relabel_demo_csv_as_real(client):
 files={'file':('demo.csv',make_csv([{**payload(),'source':'demo'}]),'text/csv')}
 assert not client.post('/api/import/preview?source=real',files=files).json()['can_import']
 assert client.post('/api/import?source=real',files=files).status_code==422
 assert client.post('/api/import?source=demo',files=files).status_code==200
def test_production_reads_and_writes_require_auth(client,monkeypatch):
 monkeypatch.setenv('GOVMATCH_ENV','production')
 assert client.post('/api/complaints',json=payload()).status_code==503
 assert client.get('/api/dashboard?source=real').status_code==503
 assert client.get('/api/dashboard?source=demo').status_code==200
 monkeypatch.setenv('GOVMATCH_WRITE_TOKEN','test-only-secret')
 assert client.get('/api/dashboard?source=real').status_code==401
 headers={'Authorization':'Bearer test-only-secret'}
 assert client.post('/api/complaints',json=payload(),headers=headers).status_code==201
 assert client.get('/api/dashboard?source=real',headers=headers).status_code==200
def test_pagination_and_filter_export(client):
 r=client.get('/api/complaints?country=Per%C3%BA&limit=5&page=2').json();assert len(r['items'])==5 and all(x['country']=='Perú' for x in r['items'])
 assert client.get('/api/complaints?limit=6000').status_code==422
 exported=client.get('/api/complaints-export?source=demo');assert exported.status_code==200;assert 'demo' in exported.text
def test_two_csv_files_suffice(tmp_path):
 full=load_data()
 for name in ['vw_Desafios_01.csv','vw_Directorio_Startups_GovTech.csv']:shutil.copy2(full['root']/name,tmp_path/name)
 minimal=load_data(tmp_path);assert len(minimal['catalog'])==352;assert len(minimal['challenges'])==12;assert minimal['dictionary'].empty and minimal['maturity'].empty
 challenge=default_challenge(minimal);assert challenge['source_file']=='vw_Desafios_01.csv' and challenge['record_number']==7
 assert GovMatch(minimal).recommend(challenge['text'],MunicipalityProfile())['options']
