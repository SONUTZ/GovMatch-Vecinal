from pathlib import Path
import csv,io,json,zipfile,argparse,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
def inspect(archive=None,csv_path=None):
 folder=ROOT/'data/reference';folder.mkdir(parents=True,exist_ok=True)
 candidates=[Path(archive)] if archive else [folder/'GovMatch_Vecinal_Entrega.zip',ROOT.parent/'GovMatch_Vecinal_Entrega.zip']
 archives=[p for p in candidates if p.is_file()];payload=None;archive_info={'found':False,'note':'No se encontró GovMatch_Vecinal_Entrega.zip en las ubicaciones del workspace inspeccionadas.'}
 for path in archives:
  with zipfile.ZipFile(path) as z:
   files=[name for name in z.namelist() if Path(name).name=='vw_Desafios_01.csv'];archive_info={'found':True,'filename':path.name,'contains_csv':bool(files),'members':len(z.namelist())}
   if len(files)==1:
    if z.getinfo(files[0]).file_size>5_000_000:raise ValueError('CSV de referencia demasiado grande.')
    payload=z.read(files[0]);break
 if payload is None:
  paths=[Path(csv_path)] if csv_path else [folder/'vw_Desafios_01.csv',ROOT.parent/'vw_Desafios_01.csv']
  existing=[p for p in paths if p.is_file()]
  if existing:payload=existing[0].read_bytes()
 result={'archive':archive_info,'is_demo_dependency':False,'instruction':'Coloca GovMatch_Vecinal_Entrega.zip o vw_Desafios_01.csv en data/reference/ y ejecuta python scripts/inspect_reference.py. La demo no depende de ellos.'}
 if payload:
  reader=csv.DictReader(io.StringIO(payload.decode('utf-8-sig')));found=[]
  for record,row in enumerate(reader,2):
   matching=[(key,value) for key,value in row.items() if value and 'mismo reclamo' in value.lower() and ('canal' in value.lower())]
   if matching:
    official_id=next((value for key,value in row.items() if key.lower() in ['id','id_desafio','identificador','codigo'] and value),None)
    found.append({'file':'vw_Desafios_01.csv','logical_record':record,'official_identifier':official_id,'locator':f'vw_Desafios_01.csv#registro={record}','description':matching[0][1],'field':matching[0][0]})
  result.update(status='identificado' if found else 'sin_coincidencia',matches=found,source_sha256=hashlib.sha256(payload).hexdigest(),identifier_note='El localizador es una referencia al CSV, no un identificador oficial inventado.')
  (folder/'vw_Desafios_01.csv').write_bytes(payload)
 else:result['status']='no_disponible'
 (ROOT/'data/challenge_reference.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
 return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--archive');parser.add_argument('--csv');args=parser.parse_args();print(json.dumps(inspect(args.archive,args.csv),ensure_ascii=True))
