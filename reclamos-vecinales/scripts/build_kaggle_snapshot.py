from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend.kaggle_data import kaggle_data
data=kaggle_data();target=ROOT/'web/public/kaggle-snapshot.json'
target.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
print(json.dumps({'files':[{k:d[k] for k in ['file','row_count','column_count','sha256']} for d in data['datasets']],'base_record':(data['base_challenge'] or {}).get('record_number'),'bytes':target.stat().st_size}))
