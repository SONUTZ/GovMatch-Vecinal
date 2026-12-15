"""Public, bounded, cached source checks; a reachable website is not endorsement."""
from pathlib import Path
from urllib.parse import urlparse,urljoin,parse_qs,unquote
from urllib.robotparser import RobotFileParser
from datetime import datetime,timezone,timedelta
import hashlib,ipaddress,json,re,socket,time
import requests
from bs4 import BeautifulSoup

UA='GovMatchVecinal/1.0 (research prototype; public sources only)'
def public_url(url):
 parsed=urlparse(url)
 if parsed.scheme not in ['http','https'] or not parsed.hostname or parsed.username or parsed.password or parsed.port not in [None,80,443]:raise ValueError('URL no pública o no permitida.')
 for addr in socket.getaddrinfo(parsed.hostname,parsed.port or (443 if parsed.scheme=='https' else 80),type=socket.SOCK_STREAM):
  if not ipaddress.ip_address(addr[4][0]).is_global:raise ValueError('Se bloqueó una dirección no pública.')
 return url
def urls_from_catalog(raw):
 urls=[]
 for token in re.split(r'[\s,;]+',str(raw).strip()):
  token=token.strip('()[]<>"\'')
  if not token or token=='[LINK' or not re.search(r'\.[a-zA-Z]{2,}',token):continue
  if not re.match(r'https?://',token,re.I):token='https://'+token
  if urlparse(token).hostname and token not in urls:urls.append(token)
 return urls[:2]
def bounded_get(url,timeout=8,max_bytes=1_500_000):
 for _ in range(4):
  public_url(url)
  with requests.get(url,timeout=(4,timeout),allow_redirects=False,stream=True,headers={'User-Agent':UA}) as response:
   if response.status_code in [301,302,303,307,308]:url=urljoin(url,response.headers.get('Location',''));continue
   response.raise_for_status();content=bytearray()
   for chunk in response.iter_content(32768):
    content.extend(chunk)
    if len(content)>max_bytes:raise ValueError('La fuente excedió el tamaño permitido.')
   return bytes(content),response.url,response.headers.get('Content-Type','')
 raise ValueError('Demasiadas redirecciones.')
class WebVerifier:
 def __init__(self,cache_dir='.cache/web',allow_search=True):self.cache=Path(cache_dir);self.cache.mkdir(parents=True,exist_ok=True);self.allow_search=allow_search
 def search(self,name):
  query=f'{name} atención ciudadana reclamos'
  try:
   content,url,_=bounded_get('https://html.duckduckgo.com/html/?q='+requests.utils.quote(query),max_bytes=400000)
   soup=BeautifulSoup(content,'html.parser');links=[]
   for a in soup.select('a.result__a')[:4]:
    href=a.get('href','');candidate=parse_qs(urlparse(href).query).get('uddg',[href])[0]
    if candidate.startswith('http'):links.append({'title':a.get_text(' ',strip=True),'url':unquote(candidate)})
   return {'query':query,'url':url,'status':'resultados' if links else 'sin_resultados_o_bloqueada','results':links}
  except Exception as exc:return {'query':query,'status':'no_disponible','detail':str(exc)[:180],'results':[]}
 def page(self,url):
  host=urlparse(url);robots_url=f'{host.scheme}://{host.netloc}/robots.txt'
  try:
   robots,_,_=bounded_get(robots_url,timeout=5,max_bytes=150000);parser=RobotFileParser();parser.parse(robots.decode('utf8',errors='replace').splitlines())
   if not parser.can_fetch(UA,url):raise PermissionError('robots.txt no permite esta consulta.')
  except PermissionError:raise
  except requests.HTTPError as exc:
   if exc.response is not None and exc.response.status_code not in [404,410]:raise PermissionError('No fue posible confirmar permiso de consulta en robots.txt.')
  except (requests.RequestException,ValueError,OSError):raise PermissionError('No fue posible leer robots.txt; verificación pendiente.')
  content,final,mime=bounded_get(url)
  if 'html' not in mime:raise ValueError('La fuente no es una página HTML.')
  soup=BeautifulSoup(content,'html.parser')
  for element in soup(['script','style','nav','footer','noscript','svg']):element.decompose()
  text=re.sub(r'\s+',' ',soup.get_text(' ',strip=True))[:30000]
  title=soup.title.get_text(' ',strip=True) if soup.title else urlparse(final).hostname
  sentences=re.split(r'(?<=[.!?])\s+',text)
  relevant=[s[:650] for s in sentences if re.search(r'reclamo|ciudadan|ticket|omnicanal|canal|municip|citizen|complaint|integraci[oó]n',s,re.I)]
  return {'url':final,'title':title,'retrieved_at':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(content).hexdigest(),'quotes':relevant[:4],'status':'evidencia_textual' if relevant else 'pagina_accesible_sin_evidencia_relevante','kind':'fuente_publica_del_proveedor','warning':'Texto público del proveedor; no es verificación independiente de desempeño ni certificación.'}
 def verify(self,candidate):
  key=hashlib.sha256(candidate['web_raw'].encode()).hexdigest();file=self.cache/(key+'.json')
  if file.exists():
   try:
    old=json.loads(file.read_text(encoding='utf8'))
    if datetime.fromisoformat(old['checked_at'])>datetime.now(timezone.utc)-timedelta(hours=24):return {**old,'cached':True}
   except (OSError,ValueError,KeyError,TypeError):pass
  sources=[];errors=[]
  for url in urls_from_catalog(candidate['web_raw']):
   try:sources.append(self.page(url))
   except Exception as exc:errors.append({'url':url,'reason':str(exc)[:220]})
   if sources:break
  # Search results are discovery leads only; never promoted to verified claims.
  search=self.search(candidate['company']) if self.allow_search else {'status':'desactivada','results':[]}
  result={'checked_at':datetime.now(timezone.utc).isoformat(),'status':'con_extractos_publicos' if any(s['quotes'] for s in sources) else 'pendiente_de_validacion','sources':sources,'errors':errors,'search':search,'cached':False}
  file.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');return result
