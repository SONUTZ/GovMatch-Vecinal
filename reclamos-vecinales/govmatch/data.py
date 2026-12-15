from pathlib import Path
import csv,hashlib,json,re,unicodedata,os
import pandas as pd

CATALOG='vw_Directorio_Startups_GovTech.csv'
TEXT_FIELDS=['nombre_empresa','nombre_solucion','sector_vertical','descripcion_solucion','problema_publico_objetivo','propuesta_gobierno_local','tecnologias_utilizadas','modelo_contratacion','poc_piloto_gratuito','disposicion_piloto']
def norm(value):
 return re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFKD',str(value).lower()) if not unicodedata.combining(c))).strip()
def find_data_root(path=None):
 path=path or os.environ.get('GOVMATCH_DATA')
 if path:
  root=Path(path)
  if (root/CATALOG).is_file():return root
  matches=list(root.rglob(CATALOG))
 else:
  candidates=[Path('/kaggle/input'),Path('data'),Path.cwd().parent/'GovTech_Match_AI_dataset_v3',Path.cwd()/'GovTech_Match_AI_dataset_v3']
  matches=[]
  for root in candidates:
   if root.is_dir():matches+=list(root.rglob(CATALOG))
 matches=list({p.resolve() for p in matches})
 if len(matches)!=1:raise ValueError(f'Se esperaba una sola copia de {CATALOG}; se encontraron {len(matches)}. Indica explícitamente DATA_DIR.')
 return matches[0].parent
def read_csv(path):
 return pd.read_csv(path,dtype=str,keep_default_na=False,encoding='utf-8-sig').fillna('')
def load_data(path=None):
 root=find_data_root(path);catalog=read_csv(root/CATALOG)
 if not (root/'vw_Desafios_01.csv').is_file():raise ValueError('Adjunta vw_Desafios_01.csv junto con vw_Directorio_Startups_GovTech.csv para ejecutar esta demo.')
 required=set(TEXT_FIELDS+['pagina_web','implementacion_gobiernos'])
 if missing:=required-set(catalog.columns):raise ValueError(f'Faltan columnas del directorio: {sorted(missing)}')
 catalog=catalog.copy();catalog['record_number']=range(2,len(catalog)+2)
 catalog['source_file']=CATALOG
 catalog['candidate_id']=[f'GT-{n:04d}' for n in catalog.record_number]
 catalog['company_key']=catalog.nombre_empresa.map(norm)
 catalog['search_text']=catalog[TEXT_FIELDS].apply(lambda row:'\n'.join(str(v) for v in row if str(v).strip()),axis=1)
 challenges=[]
 for path in sorted(root.glob('vw_Desafios_0[123].csv')):
  frame=read_csv(path)
  for ix,row in frame.iterrows():
   fields=[c for c in frame.columns if 'Atencion_Ciudadana' in c or 'Considerando_sus_respuestas_anteriores' in c]
   # The first detail field belongs to citizen services; later ones are other domains.
   primary=next((c for c in fields if 'Atencion_Ciudadana' in c),None)
   detail=next((c for c in fields if 'Considerando_sus_respuestas_anteriores' in c),None)
   scope=next((c for c in frame.columns if 'Dentro_de_esta_tematica' in c),None)
   if path.name=='vw_Desafios_02.csv':
    primary=next((c for c in frame.columns if 'principais_desafios' in c and 'atendimento_ao_cidadao' in c),None)
    scope=next((c for c in frame.columns if c.startswith('col_2_2_')),None)
    detail=next((c for c in frame.columns if c.startswith('col_2_3_')),None)
   selected=[c for c in [primary,scope,detail] if c and row[c].strip()]
   if selected:challenges.append({'challenge_id':f'{path.stem}-{ix+2}','source_file':path.name,'record_number':ix+2,'text':'\n'.join(row[c] for c in selected),'fields':{c:row[c] for c in selected}})
 inventory=[]
 for path in sorted(root.glob('*.csv')):
  frame=read_csv(path);inventory.append({'archivo':path.name,'registros':len(frame),'columnas':len(frame.columns),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
 dictionary=read_csv(root/'data_dictionary.csv') if (root/'data_dictionary.csv').is_file() else pd.DataFrame(columns=['view','column','description'])
 audit={'catalog_records':len(catalog),'company_names_normalized':catalog.company_key.nunique(),'exact_duplicate_records':int(read_csv(root/CATALOG).duplicated().sum()),'challenges':len(challenges),'missing':{c:int((catalog[c].str.strip()=='').sum()) for c in required},'inventory':inventory,'note':'Registro CSV es la posición lógica contando encabezado; no es la línea física de un archivo con textos multilínea. No existen claves para unir las encuestas anónimas por municipio.'}
 maturity=read_csv(root/'vw_Indice_IA_Distribucion_Paises.csv') if (root/'vw_Indice_IA_Distribucion_Paises.csv').is_file() else pd.DataFrame(columns=['pais','dimension','n_municipios','promedio_porcentaje'])
 return {'root':root,'catalog':catalog,'challenges':challenges,'dictionary':dictionary,'audit':audit,'maturity':maturity}
def default_challenge(data):
 selected=next((c for c in data['challenges'] if c['source_file']=='vw_Desafios_01.csv' and c['record_number']==7),None)
 if not selected or 'mismo reclamo' not in norm(selected['text']):raise ValueError('El registro lógico 7 de vw_Desafios_01.csv no coincide con el reto del reclamo multicanal. Revisa la versión del archivo.')
 return selected
