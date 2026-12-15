import csv,hashlib,shutil
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app import app
from backend.kaggle_data import kaggle_data,FILES

ROOT=Path(__file__).resolve().parents[1]
def test_two_original_csvs_have_exact_rows_hashes_and_multichannel_record():
 data=kaggle_data(ROOT/'data');assert data['kind']=='kaggle_reference' and not data['is_operational']
 assert [d['row_count'] for d in data['datasets']]==[12,352]
 assert data['base_challenge']['record_number']==7 and data['base_challenge']['official_identifier'] is None
 for dataset in data['datasets']:
  path=ROOT/'data'/dataset['file'];assert dataset['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
  with path.open(encoding='utf-8-sig',newline='') as stream:rows=list(csv.DictReader(stream))
  assert [r['values'] for r in dataset['rows']]==rows
  assert [r['record_number'] for r in dataset['rows']]==list(range(2,len(rows)+2))

def test_kaggle_api_does_not_write_the_operational_database(tmp_path,monkeypatch):
 monkeypatch.setenv('GOVMATCH_DATA',str(ROOT/'data'));db=tmp_path/'must_not_exist.sqlite3';monkeypatch.setenv('GOVMATCH_DB',str(db))
 with TestClient(app) as client:
  response=client.get('/api/kaggle-data');assert response.status_code==200
  assert response.json()['datasets'][0]['row_count']==12 and not db.exists()
  for file in FILES:
   downloaded=client.get('/api/kaggle-files/'+file);assert downloaded.status_code==200
   assert downloaded.content==(ROOT/'data'/file).read_bytes()
  assert client.get('/api/kaggle-files/otro.csv').status_code==422

def test_challenge_detected_by_description_after_rows_reordered(tmp_path):
 for file in FILES:shutil.copyfile(ROOT/'data'/file,tmp_path/file)
 path=tmp_path/FILES[0]
 with path.open(encoding='utf-8-sig',newline='') as stream:reader=csv.DictReader(stream);columns=reader.fieldnames;rows=list(reader)
 rows[0],rows[5]=rows[5],rows[0]
 with path.open('w',encoding='utf-8-sig',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(rows)
 assert kaggle_data(tmp_path)['base_challenge']['record_number']==2
