"""Lectura trazable de los dos CSV del concurso; nunca crea reclamos operativos."""
import csv,hashlib
from govmatch.data import find_data_root,norm

FILES=('vw_Desafios_01.csv','vw_Directorio_Startups_GovTech.csv')
def kaggle_data(path=None):
 root=find_data_root(path);datasets=[]
 for filename in FILES:
  file=root/filename
  with file.open(encoding='utf-8-sig',newline='') as stream:
   reader=csv.DictReader(stream);columns=reader.fieldnames or []
   rows=[{'record_number':number,'values':dict(row)} for number,row in enumerate(reader,2)]
  datasets.append({'file':filename,'row_count':len(rows),'column_count':len(columns),'columns':columns,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'rows':rows})
 challenges=datasets[0];matches=[]
 for row in challenges['rows']:
  # Buscar por descripción, no asumir que la posición corresponde a un municipio.
  description='\n'.join(str(v or '') for k,v in row['values'].items() if 'Atencion_Ciudadana' in k or 'Dentro_de_esta_tematica' in k or 'Considerando_sus_respuestas_anteriores' in k)
  if 'mismo reclamo' in norm(description) and 'canal' in norm(description):
   identifiers={k:v for k,v in row['values'].items() if norm(k) in {'id','id desafio','identificador'} and v}
   matches.append({'record_number':row['record_number'],'source_file':challenges['file'],'text':description,'official_identifier':next(iter(identifiers.values()),None),'locator':challenges['file']+'#registro='+str(row['record_number'])})
 return {'kind':'kaggle_reference','is_operational':False,'datasets':datasets,'base_challenge':matches[0] if len(matches)==1 else None,'match_count':len(matches),'note':'Respuestas de encuestas y directorio de soluciones; no son reclamos ciudadanos ni estados de atención. No se enlazan las encuestas anónimas por posición. El número de registro es un localizador contando el encabezado, no un identificador oficial.'}
