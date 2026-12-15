from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from govmatch.logic import evaluate
read=lambda name:json.loads((ROOT/'data'/name).read_text(encoding='utf8'))
metrics=evaluate(read('demo_reports.json')+read('evaluation_reports.json'),read('evaluation_pairs.json'))
(ROOT/'outputs').mkdir(exist_ok=True);(ROOT/'outputs/metricas_govmatch.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in metrics.items() if k!='details'},ensure_ascii=True))
