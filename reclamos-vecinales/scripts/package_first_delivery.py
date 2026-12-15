from pathlib import Path
import ast,hashlib,json,shutil,zipfile
import nbformat
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'reclamos_vecinales.ipynb';nb=nbformat.read(source,as_version=4);nbformat.validate(nb)
codes=[c for c in nb.cells if c.cell_type=='code']
for index,cell in enumerate(nb.cells):
 if cell.cell_type=='code':
  assert index>0 and nb.cells[index-1].cell_type=='markdown'
  ast.parse(cell.source)
module_cell=next(c.source for c in codes if c.source.startswith('module_sources = '))
included=ast.literal_eval(ast.parse(module_cell).body[0].value)
for file,content in included.items():assert content==(ROOT/file).read_text(encoding='utf8')
for label in ['result_A','result_B','result_C','judge_result']:assert any(label+'=agent.recommend(' in c.source for c in codes)
assert 'if ON_KAGGLE and not GPU_AVAILABLE:' in codes[0].source
assert all(c.execution_count is None and not c.outputs for c in codes)
assert 'accelerator' not in nb.metadata.kaggle
report={'status':'prepared_not_executed_on_kaggle','notebook':source.name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'code_cells':len(codes),'syntax_checked':True,'markdown_before_every_code_cell':True,'shared_modules_identical':len(included),'A_B_C_and_judge_cell':True,'gpu_preflight':True,'kaggle_run_all':'pending','public_notebook_url':None}
folder=ROOT/'entrega/PRIMER_ENTREGABLE';folder.mkdir(exist_ok=True)
shutil.copyfile(source,folder/source.name)
shutil.copyfile(ROOT/'entrega/LEEME_PRIMER_ENTREGABLE.md',folder/'LEEME_KAGGLE.md')
(folder/'validacion_previa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
archive=ROOT/'entrega/GovMatch_Primer_Entregable_Kaggle.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as package:
 for file in sorted(folder.iterdir()):package.write(file,file.name)
print(json.dumps({**report,'zip':str(archive),'zip_bytes':archive.stat().st_size},ensure_ascii=True))
