from pathlib import Path
import os,sys,json
import time
import nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parents[1]
kernel_dir=root/'.runtime/jupyter/kernels/python3';kernel_dir.mkdir(parents=True,exist_ok=True)
(kernel_dir/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'GovMatch validación local','language':'python'}),encoding='utf8')
os.environ['JUPYTER_PATH']=str(root/'.runtime/jupyter')
os.environ['GOVMATCH_MODEL']=str(root/'models/Qwen2.5-0.5B-Instruct')
nb=nbformat.read(root/'reclamos_vecinales.ipynb',as_version=4)
client=NotebookClient(nb,timeout=int(os.environ.get('GOVMATCH_NOTEBOOK_TIMEOUT','600')),kernel_name='python3',resources={'metadata':{'path':str(root)}},allow_errors=False)
started=time.perf_counter()
try:
 client.execute()
except Exception as exc:
 nb.metadata['govmatch_execution']={'status':'incomplete','reason':str(exc)[:1600]}
 nbformat.write(nb,root/'reclamos_vecinales_ejecucion_parcial.ipynb')
 (root/'outputs/notebook_execution.json').write_text(json.dumps({'status':'incomplete','seconds':round(time.perf_counter()-started,2),'reason':str(exc)[:1600]},ensure_ascii=False,indent=2),encoding='utf8')
 raise
nb.metadata['govmatch_execution']={'status':'complete'}
nbformat.write(nb,root/'reclamos_vecinales_ejecutado.ipynb')
errors=[o for c in nb.cells if c.cell_type=='code' for o in c.get('outputs',[]) if o.output_type=='error']
if errors:raise RuntimeError('El notebook contiene errores.')
(root/'outputs/notebook_execution.json').write_text(json.dumps({'status':'complete','seconds':round(time.perf_counter()-started,2),'code_cells':len([c for c in nb.cells if c.cell_type=='code'])},indent=2),encoding='utf8')
print(json.dumps({'code_cells':len([c for c in nb.cells if c.cell_type=='code']),'errors':len(errors),'executed':'reclamos_vecinales_ejecutado.ipynb'}))
summary=json.loads((root/'outputs/validacion.json').read_text(encoding='utf8'))
(root/'outputs/evaluation_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(summary,ensure_ascii=False))
