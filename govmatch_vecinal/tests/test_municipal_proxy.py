"""El ingreso y cierre atraviesan el mismo proxy que la web municipal."""
import os,re,socket,subprocess,sys,time,shutil
from pathlib import Path
import httpx
import pytest
from .scenario import walkthrough

ROOT=Path(__file__).resolve().parents[1]
BRIDGE=ROOT.parent/'reclamos-vecinales/scripts/serve_web.mjs'
def port():
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));return sock.getsockname()[1]

@pytest.mark.skipif(not BRIDGE.exists() or not shutil.which('node'),reason='La integración requiere el espacio municipal vecino y Node.js.')
def test_municipal_proxy_registers_links_closes_and_tracks_same_cases(tmp_path):
 service_port=port();web_port=port()
 env=dict(os.environ,GOVMATCH_DATA_DIR=str(tmp_path),GOVMATCH_VECINAL_PORT=str(service_port),GOVMATCH_WEB_PORT=str(web_port));env.pop('GOVMATCH_OPERATOR_TOKEN',None)
 children=[]
 try:
  children.append(subprocess.Popen([sys.executable,'-m','uvicorn','govmatch.api:app','--host','127.0.0.1','--port',str(service_port)],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
  children.append(subprocess.Popen([shutil.which('node'),str(BRIDGE)],cwd=BRIDGE.parent,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
  base=f'http://127.0.0.1:{web_port}'
  for _ in range(100):
   try:
    if httpx.get(base+'/vecinal/api/health',timeout=.5).status_code==200:break
   except httpx.HTTPError:pass
   time.sleep(.15)
  else:raise AssertionError('No respondió el proxy municipal.')
  with httpx.Client(base_url=base+'/vecinal/',timeout=20) as client:
   html=client.get('./');assert html.status_code==200
   assert '<title>GOVMATCH VECINAL - CIUDADANO</title>' in html.text
   municipal=client.get('municipal.html');assert municipal.status_code==200
   assert 'GOVMATCH VECINAL - ESPACIO MUNICIPAL' in municipal.text
   assets=re.findall(r'(?:src|href)="(\./assets/[^\"]+)"',html.text);assert assets
   for asset in assets:assert client.get(asset).status_code==200
   result=walkthrough(client)
   for code in result['resolved_codes']:
    data=client.get('api/tracking/'+code).json();assert data['status']=='Resuelto'
    assert client.get(data['evidence_photo_url']).headers['content-type']=='image/jpeg'
    assert httpx.get(f'http://127.0.0.1:{service_port}/api/tracking/'+code).json()==data
   assert client.get('api/tracking/'+result['independent_code']).json()['status']=='Recibido'
 finally:
  for child in reversed(children):
   if child.poll() is None:child.terminate()
   child.wait(timeout=15)
