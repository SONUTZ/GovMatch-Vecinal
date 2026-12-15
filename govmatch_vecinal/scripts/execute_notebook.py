from pathlib import Path
import sys,json,os
import nbformat
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[1];folder=ROOT/'.runtime/jupyter/kernels/python3';folder.mkdir(parents=True,exist_ok=True)
(folder/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'GovMatch pruebas','language':'python'}),encoding='utf8')
os.environ['JUPYTER_PATH']=str(ROOT/'.runtime/jupyter')
nb=nbformat.read(ROOT/'govmatch_vecinal_kaggle.ipynb',as_version=4)
NotebookClient(nb,timeout=120,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}}).execute()
nbformat.write(nb,ROOT/'govmatch_vecinal_kaggle_ejecutado.ipynb')
print(json.dumps({'executed_code_cells':sum(c.cell_type=='code' for c in nb.cells),'errors':sum(o.output_type=='error' for c in nb.cells if c.cell_type=='code' for o in c.outputs)}))
