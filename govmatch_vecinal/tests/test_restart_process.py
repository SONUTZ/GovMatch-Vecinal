import os,sys,time,socket,subprocess,json
from pathlib import Path
import httpx
from .scenario import walkthrough
ROOT=Path(__file__).resolve().parents[1]
def test_real_process_restart_persists_all_four_codes(tmp_path):
 with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 env=dict(os.environ,GOVMATCH_DATA_DIR=str(tmp_path));env.pop('GOVMATCH_OPERATOR_TOKEN',None)
 def launch():
  process=subprocess.Popen([sys.executable,'-m','uvicorn','govmatch.api:app','--host','127.0.0.1','--port',str(port)],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  try:
   for _ in range(100):
    if process.poll() is not None:raise RuntimeError('El servidor de prueba terminó inesperadamente.')
    try:
     if httpx.get(f'http://127.0.0.1:{port}/api/health',timeout=.5).status_code==200:return process
    except httpx.HTTPError:pass
    time.sleep(.15)
   raise RuntimeError('El servidor de prueba no arrancó.')
  except:stop(process);raise
 def stop(process):
  if process.poll() is None:
   if os.name=='nt':subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
   else:process.terminate()
  process.wait(timeout=15)
 process=launch()
 try:
  with httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=20) as client:result=walkthrough(client)
 finally:stop(process)
 process=launch()
 try:
  with httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=20) as client:
   for code in result['resolved_codes']:
    view=client.get('/api/tracking/'+code).json();assert view['status']=='Resuelto';assert view['closure_response'];assert client.get(view['evidence_photo_url']).status_code==200
   assert client.get('/api/tracking/'+result['independent_code']).json()['status']=='Recibido'
   assert len(client.get('/api/cases').json()['cases'])==2
 finally:stop(process)
