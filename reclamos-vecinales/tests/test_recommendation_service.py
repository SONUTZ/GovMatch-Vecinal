from pathlib import Path
import ast,json
from datetime import datetime,timezone
from fastapi.testclient import TestClient
from govmatch import load_data,default_challenge,MunicipalityProfile
from govmatch.service import RecommendationService
import backend.app as module

ROOT=Path(__file__).resolve().parents[1]
class ControlledVerifier:
 def __init__(self):self.calls=[]
 def verify(self,candidate):
  self.calls.append(candidate['candidate_id'])
  return {'checked_at':datetime.now(timezone.utc).isoformat(),'status':'pendiente_de_validacion','sources':[],'errors':[{'reason':'Fuente de red simulada para la prueba; no se afirma verificación pública.'}],'search':{'results':[]},'cached':False}

def test_shared_service_profile_changes_abstention_and_web_failure():
 data=load_data(ROOT/'data');verifier=ControlledVerifier();agent=RecommendationService(data,verifier=verifier);query=default_challenge(data)['text']
 a=agent.recommend(query,MunicipalityProfile('whatsapp','Excel','limitada','limitado'))
 b=agent.recommend(query,MunicipalityProfile('web','CRM y API','integracion','disponible'))
 c=agent.recommend(query,MunicipalityProfile(hard_requirements=('offline_certificado',)))
 assert a['verification']['enabled'] and a['verification']['checked_options']==len(a['options'])
 assert a['verification']['pending_options']==len(a['options']) and verifier.calls
 assert [(r['candidate_id'],r['score']) for r in a['options']]!=[(r['candidate_id'],r['score']) for r in b['options']]
 assert c['status']=='abstencion' and not c['options']
 assert a['challenge_source']['record_number']==7
 class Broken:
  def verify(self,candidate):raise OSError('Fuente no disponible')
 fallback=RecommendationService(data,verifier=Broken()).recommend(query,MunicipalityProfile())
 assert fallback['options'] and fallback['verification']['pending_options']==len(fallback['options'])
 assert all(r['web']['sources']==[] for r in fallback['options'])

def test_api_passes_editable_profile_and_requirements_to_shared_service(monkeypatch):
 data=load_data(ROOT/'data');verifier=ControlledVerifier();agent=RecommendationService(data,verifier=verifier)
 monkeypatch.setattr(module,'recommendation_service',lambda use_model:agent);monkeypatch.delenv('GOVMATCH_WRITE_TOKEN',raising=False);monkeypatch.delenv('GOVMATCH_ENV',raising=False)
 with TestClient(module.app) as client:
  body={'query':default_challenge(data)['text'],'channel':'web','tools':'CRM y API','technical_capacity':'integracion','budget':'disponible','country':'Perú','use_model':False}
  r=client.post('/api/recommendations',json=body);assert r.status_code==200;result=r.json()
  assert result['profile']['channel']=='web' and result['profile']['tools']=='CRM y API' and result['profile']['country']=='Perú'
  assert result['verification']['enabled'] and verifier.calls
  c=client.post('/api/recommendations',json={**body,'hard_requirements':['offline_certificado']}).json()
  assert c['status']=='abstencion' and not c['options']
  assert client.post('/api/recommendations',json={**body,'hard_requirements':['inventado']}).status_code==422

def test_notebook_embeds_same_service_and_uses_it_for_all_examples():
 notebook=json.loads((ROOT/'reclamos_vecinales.ipynb').read_text(encoding='utf8'));codes=[''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code']
 code=next(c for c in codes if c.startswith('module_sources = '));assignment=ast.parse(code).body[0];sources=ast.literal_eval(assignment.value)
 assert sources['govmatch/service.py']==(ROOT/'govmatch/service.py').read_text(encoding='utf8')
 assert sources['govmatch/web.py']==(ROOT/'govmatch/web.py').read_text(encoding='utf8')
 for name in ['result_A','result_B','result_C','judge_result']:
  assert any(name+'=agent.recommend(' in c for c in codes)
