from pathlib import Path
from dataclasses import asdict
import sys,json,os,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));sys.stdout.reconfigure(encoding='utf8')
from govmatch import *
from govmatch.web import WebVerifier
from govmatch.model import OpenModel
from govmatch.report import markdown
from govmatch.service import RecommendationService
root=Path(__file__).resolve().parents[1];output=root/'outputs';output.mkdir(exist_ok=True)
data=load_data();engine=GovMatch(data);challenge=default_challenge(data)
(output/'data_audit.json').write_text(json.dumps(data['audit'],indent=2,ensure_ascii=False),encoding='utf8')
use_model='--model' in sys.argv;use_web='--web' in sys.argv
manifest=json.loads((root/'model_manifest.json').read_text()) if (root/'model_manifest.json').exists() else {}
model=OpenModel(root/manifest.get('local_folder','models/Qwen2.5-0.5B-Instruct'),revision=manifest.get('revision')) if use_model else None
web=WebVerifier(root/'.cache/web') if use_web else None
profiles={'A':MunicipalityProfile('whatsapp','Excel','limitada','limitado','Argentina'),'B':MunicipalityProfile('whatsapp','CRM y API','integracion','disponible','Argentina'),'C':MunicipalityProfile('multicanal','desconocido','desconocida','desconocido',hard_requirements=('offline_certificado',))}
agent=RecommendationService(data,verifier=web,model=model,engine=engine)
results={}
for label,profile in profiles.items():
 print('Evaluando perfil '+label,flush=True);start=time.perf_counter()
 results[label]=agent.recommend(challenge['text'],profile,{'file':challenge['source_file'],'record_number':challenge['record_number']})
 (output/f'caso_{label}.json').write_text(json.dumps(results[label],ensure_ascii=False,indent=2),encoding='utf8')
 (output/f'caso_{label}.md').write_text(markdown(results[label]),encoding='utf8')
 print(json.dumps({'case':label,'seconds':round(time.perf_counter()-start,2),'model_status':results[label]['model']['status'],'options':[{'id':o['candidate_id'],'company':o['company'],'score':o['score'],'web_status':o['web']['status']} for o in results[label]['options']]},ensure_ascii=False),flush=True)
assert not results['C']['options']
assert [c['candidate_id'] for c in results['A']['options']]!=[c['candidate_id'] for c in results['B']['options']] or [c['score'] for c in results['A']['options']]!=[c['score'] for c in results['B']['options']]
summary={'catalog':len(data['catalog']),'challenges':len(data['challenges']),'model_enabled':use_model,'web_enabled':use_web,'model_valid_A':results['A']['model']['status']=='validado','model_valid_B':results['B']['model']['status']=='validado','abstention_C':not results['C']['options'],'A_ids':[c['candidate_id'] for c in results['A']['options']],'B_ids':[c['candidate_id'] for c in results['B']['options']]}
(output/'evaluation_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary))
if use_model:assert summary['model_valid_A'] and summary['model_valid_B'],'La salida del modelo no superó la validación en A/B.'
