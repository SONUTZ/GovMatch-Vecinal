from pathlib import Path
import json,sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from govmatch import *
from govmatch.model import validate_decision
from govmatch.web import urls_from_catalog,public_url

@pytest.fixture(scope='module')
def data():return load_data()
@pytest.fixture(scope='module')
def engine(data):return GovMatch(data)
def test_real_sources(data):
 assert len(data['catalog'])==352 and len(data['challenges'])>=12
 c=default_challenge(data);assert c['source_file']=='vw_Desafios_01.csv' and c['record_number']==7
 assert data['audit']['missing']['modelo_contratacion']==284
 if (data['root']/'vw_Indice_IA_Distribucion_Paises.csv').exists():assert not data['maturity'].empty
def test_traceable_options(engine,data):
 result=engine.recommend(default_challenge(data)['text'],MunicipalityProfile())
 assert 1<=len(result['options'])<=3
 for o in result['options']:
  source=data['catalog'].loc[data['catalog'].candidate_id==o['candidate_id']].iloc[0]
  assert o['source']['record_number']==source.record_number
  for e in o['evidence']:assert e['quote'] in source[e['field']]
  assert 'no confirmado' in o['pending'][0]
def test_profile_changes_score_or_order(engine,data):
 query=default_challenge(data)['text']
 a=engine.recommend(query,MunicipalityProfile('whatsapp','Excel','limitada','limitado'))
 b=engine.recommend(query,MunicipalityProfile('whatsapp','CRM','integracion','disponible'))
 assert [(c['candidate_id'],c['score']) for c in a['options']]!=[(c['candidate_id'],c['score']) for c in b['options']]
def test_abstains_on_unverified_indispensable(engine,data):
 result=engine.recommend(default_challenge(data)['text'],MunicipalityProfile(hard_requirements=('offline_certificado',)))
 assert result['status']=='abstencion' and not result['options'] and result['diagnostic']['excluded']
def test_out_of_domain_abstention(engine):assert not engine.recommend('Necesito predecir la estructura molecular de una proteína',MunicipalityProfile())['options']
def test_short_query_and_bad_profile(engine):
 with pytest.raises(ValueError):engine.recommend('hola',MunicipalityProfile())
 with pytest.raises(ValueError):engine.recommend('reclamos vecinales de basura',MunicipalityProfile(technical_capacity='inventada'))
def test_unique_companies_and_determinism(engine,data):
 q=default_challenge(data)['text'];a=engine.recommend(q,MunicipalityProfile());b=engine.recommend(q,MunicipalityProfile())
 assert [o['candidate_id'] for o in a['options']]==[o['candidate_id'] for o in b['options']]
 assert len({c['company'].casefold() for c in a['options']})==len(a['options'])
def test_model_cannot_invent_sources():
 candidates=[{'candidate_id':'GT-0002','evidence':[{'evidence_id':'GT-0002:canal'}]}]
 assert validate_decision('{"selected_ids":["GT-0002"],"evidence_ids":["GT-0002:canal"]}',candidates)
 for value in ['{"selected_ids":["FAKE"],"evidence_ids":[]}','{"selected_ids":["GT-0002"],"evidence_ids":["inventada"]}','{"selected_ids":["GT-0002"],"evidence_ids":[]}']:
  with pytest.raises(ValueError):validate_decision(value,candidates)
def test_web_urls_and_local_network_block():
 assert urls_from_catalog('a.com, https://b.org/path')==['https://a.com','https://b.org/path']
 for url in ['file:///etc/passwd','http://127.0.0.1','http://[::1]','http://10.0.0.1','http://user:pass@example.com']:
  with pytest.raises(ValueError):public_url(url)
