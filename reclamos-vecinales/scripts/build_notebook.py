from pathlib import Path
import json,sys
import nbformat as nbf
root=Path(__file__).resolve().parents[1]
nb=nbf.v4.new_notebook();cells=[]
def section(text,code):cells.extend([nbf.v4.new_markdown_cell(text),nbf.v4.new_code_cell(code)])
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.11'},'kaggle':{'isInternetEnabled':True,'language':'python','sourceType':'notebook'},'govmatch':{'preferred_accelerator':'GPU','kaggle_execution':'pending'}}
cells.append(nbf.v4.new_markdown_cell('''# GovMatch Vecinal · del reclamo a un piloto con evidencia

Agente de apoyo a funcionarios que recupera alternativas del directorio oficial, considera el perfil institucional y devuelve hasta tres opciones con fuentes, pendientes y siguiente paso.

**Ejecución:** en la pestaña Data de Kaggle adjunta `vw_Desafios_01.csv` y `vw_Directorio_Startups_GovTech.csv`, y habilita Internet. Son los dos archivos básicos de esta demo; diccionario, índices y otros desafíos son opcionales. El reto seleccionado es el registro lógico 7 del primer archivo. Selecciona una GPU disponible en Settings / Accelerator y verifica que Internet esté activado. En la última prueba local en CPU, el perfil B excedió 600 segundos; esta entrega exige GPU cuando se ejecuta dentro de Kaggle. Los metadatos del archivo no sustituyen la selección del acelerador en la interfaz. No requiere claves API ni modelos cerrados. El notebook incluye el módulo Python completo, por lo que no necesita clonar un repositorio. Si se usa sin internet, adjunta previamente los pesos del modelo y las dependencias.

**Alcance:** los puntajes son un orden heurístico, no probabilidades. Las declaraciones comerciales y fuentes web no garantizan resultados. Los perfiles A y B son escenarios editables; el problema y las soluciones se leen de CSV originales.

**Entrega:** [competencia oficial](https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton). Este archivo es el entregable técnico; publicar el notebook, adjuntarlo al Writeup y cargar el video son pasos posteriores en la cuenta del participante.'''))
section('## 1. Dependencias reproducibles\nSe comprueban las bibliotecas necesarias. Solo se instalan las faltantes; no se usa una API de inferencia remota.', '''import sys, subprocess, importlib.util, os, json, time
from pathlib import Path
packages = {'pandas':'pandas>=2.2,<3.1','sklearn':'scikit-learn>=1.6,<2','requests':'requests>=2.32,<3','bs4':'beautifulsoup4>=4.13,<5','torch':'torch>=2.6,<3','transformers':'transformers>=4.46,<5','accelerate':'accelerate>=1.2,<2','safetensors':'safetensors>=0.5,<1'}
if importlib.util.find_spec('packaging') is None:
    subprocess.check_call([sys.executable,'-m','pip','install','--quiet','packaging>=24'])
from packaging.requirements import Requirement
from importlib.metadata import version, PackageNotFoundError
missing=[]
for module,spec in packages.items():
    requirement=Requirement(spec)
    try: compatible=importlib.util.find_spec(module) is not None and requirement.specifier.contains(version(requirement.name),prereleases=True)
    except PackageNotFoundError: compatible=False
    if not compatible: missing.append(spec)
if missing: subprocess.check_call([sys.executable,'-m','pip','install','--quiet',*missing])
import pandas as pd
import torch, transformers
from IPython.display import display, Markdown
print('Python:', sys.version.split()[0], '| PyTorch:',torch.__version__,'| Transformers:',transformers.__version__)
ON_KAGGLE=Path('/kaggle/working').is_dir()
GPU_AVAILABLE=torch.cuda.is_available()
print('Dispositivo disponible:', 'GPU' if GPU_AVAILABLE else 'CPU')
if ON_KAGGLE and not GPU_AVAILABLE:
    raise RuntimeError('Activa una GPU en Settings / Accelerator de este notebook y reinicia la sesión antes de Run All. La ejecución anterior en CPU agotó el tiempo en el perfil B.')
if GPU_AVAILABLE: print('GPU:',torch.cuda.get_device_name(0))
print('En Kaggle: adjunta los CSV oficiales desde Add Input y activa Internet para el modelo y las fuentes públicas.')''')
sources={p.relative_to(root).as_posix():p.read_text(encoding='utf8') for p in sorted((root/'govmatch').glob('*.py'))}
section('## 2. Módulo del agente incluido\nCódigo fuente legible y autocontenido. La celda materializa exclusivamente los archivos Python incluidos; no ejecuta código recuperado de sitios web.', 'module_sources = '+repr(sources)+'''
PACKAGE_ROOT = Path('/kaggle/working/govmatch_app') if Path('/kaggle/working').is_dir() else Path.cwd()/'.notebook_runtime'
for relative,source in module_sources.items():
    destination=PACKAGE_ROOT/relative
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(source,encoding='utf8')
sys.path.insert(0,str(PACKAGE_ROOT))
from govmatch import load_data, default_challenge, GovMatch, MunicipalityProfile
from govmatch.web import WebVerifier
from govmatch.model import OpenModel
from govmatch.report import markdown
from govmatch.service import RecommendationService
print('Módulo preparado:',len(module_sources),'archivos')''')
section('## 3. Cargar y auditar los datos originales\nNo se unen las encuestas anónimas por posición. Los registros se citan por archivo y número lógico del CSV, incluyendo encabezado; no por línea física.', '''DATA_DIR = None  # En Kaggle se detecta /kaggle/input. Localmente puedes indicar la carpeta de los CSV.
data = load_data(DATA_DIR)
engine = GovMatch(data)
display(pd.DataFrame(data['audit']['inventory']))
display(pd.DataFrame([{'campo':k,'faltantes':v} for k,v in data['audit']['missing'].items()]))
print('Registros del directorio:',len(data['catalog']))
print('Nombres de empresa normalizados:',data['audit']['company_names_normalized'])
print('Desafíos de atención ciudadana:',len(data['challenges']))
display(data['dictionary'][data['dictionary']['view']=='vw_Directorio_Startups_GovTech'])
if data['dictionary'].empty: print('Diccionario opcional no adjuntado. La demo continúa con los dos CSV básicos.')''')
section('## 4. Seleccionar un reto municipal real\nEl caso inicial trata sobre el mismo reclamo ingresado por diferentes canales. La fuente se conserva y puede cambiarse por cualquier otro desafío del archivo.', '''challenge = default_challenge(data)
QUERY = challenge['text']
CHALLENGE_SOURCE = {'file':challenge['source_file'],'record_number':challenge['record_number']}
print('Reto:',challenge['challenge_id'])
print('Fuente:',CHALLENGE_SOURCE)
print(QUERY)
display(pd.DataFrame([{'campo':k,'valor':v} for k,v in challenge['fields'].items()]))''')
section('## 5. Consultar índices de madurez sin imputaciones indebidas\nSe muestran estadísticas agregadas de capacidades e infraestructura como contexto. No representan al municipio del caso ni prueban una relación entre encuestas anónimas.', '''maturity = data['maturity']
display(maturity[maturity['dimension'].isin(['Índice total','Capacidades internas','Infraestructura tecnológica'])])
if maturity.empty: print('Índices opcionales no adjuntados. No son necesarios para esta demo.')
print('El perfil institucional se declara explícitamente en las siguientes celdas; no se deduce de la media de un país.')''')
manifest=json.loads((root/'model_manifest.json').read_text()) if (root/'model_manifest.json').exists() else {'model_id':'Qwen/Qwen2.5-0.5B-Instruct','revision':None}
section('## 6. Cargar el modelo abierto y el verificador público\nQwen se ejecuta dentro de este kernel con pesos abiertos, no mediante API. Su decisión solo puede citar IDs y evidencia de los candidatos recuperados. Una salida que no pasa el validador se rechaza y se indica expresamente. El verificador consulta páginas públicas, respeta robots.txt, registra fecha y hash, y marca las fuentes inaccesibles como pendientes.', 'MODEL_ID = '+repr(manifest['model_id'])+'\nMODEL_REVISION = '+repr(manifest['revision'])+'''
MODEL_PATH = os.environ.get('GOVMATCH_MODEL')  # Opcional: carpeta local o adjunta con los pesos.
if MODEL_PATH is None:
    local=Path.cwd()/'models'/'Qwen2.5-0.5B-Instruct'
    if local.exists(): MODEL_PATH=str(local)
model = OpenModel(path=MODEL_PATH or MODEL_ID,revision=MODEL_REVISION)
model.load()
verifier = WebVerifier(PACKAGE_ROOT/'.cache/web',allow_search=True)
agent = RecommendationService(data,verifier=verifier,model=model,engine=engine)
print('Modelo cargado:',MODEL_ID,'| revisión:',MODEL_REVISION,'| dispositivo:',model.device)
print('La primera carga necesita descargar aproximadamente 1 GB si no se adjuntaron los pesos.')''')
section('## 7. Prueba A: equipo técnico limitado\nEl funcionario usa Excel, gestiona WhatsApp y no cuenta con equipo de integración. Los atributos no informados permanecen como desconocidos. Las alternativas deben justificar los ajustes con extractos del catálogo.', '''profile_A=MunicipalityProfile(channel='whatsapp',tools='Excel',technical_capacity='limitada',budget='limitado',country='Argentina')
started=time.perf_counter()
result_A=agent.recommend(QUERY,profile_A,CHALLENGE_SOURCE)
print('Tiempo total A:',round(time.perf_counter()-started,2),'s')
display(Markdown(markdown(result_A)))
display(pd.DataFrame([{'id':c['candidate_id'],'empresa':c['company'],'similitud':c['similarity'],'puntaje':c['score'],'fuente':c['source']['file'],'registro':c['source']['record_number'],'web':c['web']['status']} for c in result_A['options']]))
print('Validación del modelo:',result_A['model']['status'])''')
section('## 8. Prueba B: capacidad de integración\nSe conserva exactamente el mismo problema y se cambia el perfil. Se comparan el orden y los ajustes que dependen de la capacidad técnica. El modelo no debe inventar que una API está confirmada para el sistema concreto del municipio.', '''profile_B=MunicipalityProfile(channel='whatsapp',tools='CRM y API',technical_capacity='integracion',budget='disponible',country='Argentina')
result_B=agent.recommend(QUERY,profile_B,CHALLENGE_SOURCE)
display(Markdown(markdown(result_B)))
comparison=[]
for label,result in [('A',result_A),('B',result_B)]:
    for option in result['options']:
        comparison.append({'perfil':label,'orden':option['priority'],'id':option['candidate_id'],'empresa':option['company'],'puntaje':option['score'],'ajustes':'; '.join(a['reason'] for a in option['adjustments'])})
display(pd.DataFrame(comparison))
print('Misma consulta:',result_A['query']==result_B['query'])
print('IDs A:',[c['candidate_id'] for c in result_A['options']])
print('IDs B:',[c['candidate_id'] for c in result_B['options']])''')
section('## 9. Prueba C: requisito indispensable no respaldado\nSe exige operación offline certificada. No existe un campo de certificación verificable para ese requisito en este catálogo. La respuesta debe abstenerse; la ausencia de evidencia no demuestra incapacidad del proveedor.', '''profile_C=MunicipalityProfile(technical_capacity='limitada',budget='limitado',hard_requirements=('offline_certificado',))
result_C=agent.recommend(QUERY,profile_C,CHALLENGE_SOURCE)
assert result_C['status']=='abstencion' and not result_C['options']
display(Markdown(markdown(result_C)))
display(pd.DataFrame(result_C['diagnostic']['excluded']))''')
section('## 10. Validación, métricas y artefactos\nLas pruebas automáticas evalúan trazabilidad y comportamiento del prototipo, no equivalen a precisión estadística frente a una selección experta. No hay ground truth de compras exitosas. Se exportan las tres pruebas, el informe y un resumen reproducible.', '''OUTPUT_DIR=Path('/kaggle/working')/'govmatch_outputs' if Path('/kaggle/working').is_dir() else Path.cwd()/'outputs'
OUTPUT_DIR.mkdir(exist_ok=True)
valid_ids=set(data['catalog']['candidate_id'])
for label,result in [('A',result_A),('B',result_B),('C',result_C)]:
    assert len(result['options'])<=3
    for option in result['options']:
        assert option['candidate_id'] in valid_ids
        source=data['catalog'].loc[data['catalog']['candidate_id']==option['candidate_id']].iloc[0]
        for proof in option['evidence']: assert proof['quote'] in source[proof['field']]
    (OUTPUT_DIR/f'caso_{label}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    (OUTPUT_DIR/f'caso_{label}.md').write_text(markdown(result),encoding='utf8')
summary={'registros':len(data['catalog']),'reto':CHALLENGE_SOURCE,'modelo':MODEL_ID,'revision':MODEL_REVISION,'modelo_A':result_A['model']['status'],'modelo_B':result_B['model']['status'],'abstencion_C':not result_C['options'],'maximo_tres_opciones':all(len(r['options'])<=3 for r in [result_A,result_B,result_C]),'fuentes_web_A':sum(len(c['web']['sources']) for c in result_A['options']),'fuentes_web_B':sum(len(c['web']['sources']) for c in result_B['options'])}
(OUTPUT_DIR/'validacion.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
display(summary)
if result_A['model']['status']!='validado' or result_B['model']['status']!='validado':
    raise RuntimeError('La ejecución no valida la selección del modelo en A/B. Revisa su salida antes de presentar esta versión al jurado.')
print('Artefactos guardados en:',OUTPUT_DIR.name)''')
section('## 11. Costo, mantenimiento y límites\nEscenario ilustrativo de planificación, no cotización: hosting 20 USD/mes + 4 horas de mantenimiento × 15 USD/hora = 80 USD/mes. En Kaggle no hay llamadas facturadas a APIs de inferencia. El costo de las soluciones recomendadas queda pendiente de cotización. Antes de operar se deben revisar autorización de uso, protección de datos, accesibilidad y contratación aplicable.\n\nMantenimiento: actualizar catálogo, revisar fallos web y robots.txt, renovar evidencias y evaluar ejemplos revisados por expertos. Para medir impacto: piloto en un canal con mediana de primera respuesta y porcentaje resuelto dentro del plazo. Un antes/después no prueba causalidad.', '''print('Estimación ilustrativa mensual del prototipo: 20 + 4 * 15 =',20+4*15,'USD')
print('No incluye licencia del proveedor, impuestos, implementación ni integración; requieren cotización.')
print('Limitaciones: TF-IDF léxico, reglas heurísticas no calibradas, modelo pequeño, declaraciones comerciales y webs cambiantes.')''')
section('## 12. Prueba editable para el jurado\nModifica la consulta y los datos del perfil y vuelve a ejecutar esta celda. Se invoca el mismo motor, los mismos CSV, el verificador y el modelo cargado; no hay respuestas prefabricadas. Para probar abstención, agrega un requisito indispensable.', '''JUDGE_QUERY = QUERY
JUDGE_PROFILE = MunicipalityProfile(
    channel='whatsapp',
    tools='Excel',
    technical_capacity='limitada',  # limitada, integracion, desconocida
    budget='desconocido',          # limitado, disponible, desconocido
    country='desconocido',
    hard_requirements=(),          # ('offline_certificado',) fuerza abstención por falta de evidencia
)
judge_result=agent.recommend(JUDGE_QUERY,JUDGE_PROFILE,CHALLENGE_SOURCE if JUDGE_QUERY==QUERY else None)
display(Markdown(markdown(judge_result)))''')
nb.cells=cells;nbf.validate(nb)
nbf.write(nb,root/'reclamos_vecinales.ipynb')
print('Notebook autocontenido:',len(cells),'celdas')
