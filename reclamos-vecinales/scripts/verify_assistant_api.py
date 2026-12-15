"""Prueba real A/B/C por HTTP sin escribir la base de reclamos."""
from pathlib import Path
import json,sys,time
import httpx
ROOT=Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding='utf8')
client=httpx.Client(base_url='http://127.0.0.1:8570',timeout=300)
before=client.get('/vecinal/api/cases').json()
data=client.get('/api/kaggle-data');data.raise_for_status();query=data.json()['base_challenge']['text']
model='--model' in sys.argv
common={'query':query,'channel':'whatsapp','country':'desconocido','use_model':model}
profiles={'A':{'tools':'Excel','technical_capacity':'limitada','budget':'limitado'},'B':{'tools':'CRM y API','technical_capacity':'integracion','budget':'disponible'},'C':{'tools':'desconocido','technical_capacity':'desconocida','budget':'desconocido','hard_requirements':['offline_certificado']}}
summary={};results={}
for label,profile in profiles.items():
 print('API real: perfil '+label,flush=True);start=time.perf_counter()
 response=client.post('/api/recommendations',json={**common,**profile});response.raise_for_status();result=response.json();results[label]=result
 assert result['verification']['enabled']
 if label!='C':
  assert result['options'] and result['verification']['checked_options']==len(result['options'])
  if model:assert result['model']['status']=='validado'
 else:assert result['status']=='abstencion' and not result['options']
 summary[label]={'seconds':round(time.perf_counter()-start,2),'status':result['status'],'model':result['model']['status'],'ids':[c['candidate_id'] for c in result['options']],'web_statuses':[c['web']['status'] for c in result['options']],'verification':result['verification']}
 print(json.dumps({label:summary[label]},ensure_ascii=False),flush=True)
assert [(c['candidate_id'],c['score']) for c in results['A']['options']]!=[(c['candidate_id'],c['score']) for c in results['B']['options']]
assert before==client.get('/vecinal/api/cases').json()
folder=ROOT/'outputs/assistant_api';folder.mkdir(exist_ok=True)
for label,result in results.items():(folder/(label+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
(folder/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print('A/B/C completados; reclamos operativos conservados.',flush=True)
client.close()
