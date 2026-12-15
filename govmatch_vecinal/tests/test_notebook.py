from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def test_notebook_embeds_exact_shared_logic():
 nb=json.loads((ROOT/'govmatch_vecinal_kaggle.ipynb').read_text(encoding='utf8'))
 code=(ROOT/'govmatch/logic.py').read_text(encoding='utf8')
 cell=''.join(next(c for c in nb['cells'] if c['cell_type']=='code')['source']);assert cell=='# SHA256 del módulo original: '+hashlib.sha256(code.encode()).hexdigest()+'\n'+code
 for i,c in enumerate(nb['cells']):
  if c['cell_type']=='code':assert nb['cells'][i-1]['cell_type']=='markdown'
