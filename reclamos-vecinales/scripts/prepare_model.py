from pathlib import Path
import sys,json,urllib.request,os
sys.stdout.reconfigure(encoding='utf8')
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from govmatch.model import MODEL_ID
from huggingface_hub import snapshot_download
os.environ['HF_HUB_DISABLE_XET']='1'
with urllib.request.urlopen('https://huggingface.co/api/models/'+MODEL_ID,timeout=30) as response:info=json.load(response)
revision=info['sha'];target=root/'models'/'Qwen2.5-0.5B-Instruct'
snapshot_download(MODEL_ID,revision=revision,local_dir=target,allow_patterns=['*.json','*.safetensors','*.txt','*.model','LICENSE','README.md','*.tiktoken'],max_workers=3)
record={'model_id':MODEL_ID,'revision':revision,'local_folder':'models/Qwen2.5-0.5B-Instruct','license':info.get('cardData',{}).get('license'),'bytes':sum(p.stat().st_size for p in target.glob('*') if p.is_file())}
(root/'model_manifest.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record))
