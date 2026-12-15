"""Reglas explicables, sin dependencia de web, base de datos ni paquetes externos."""
from collections import Counter
from datetime import datetime,timezone
import math,re,unicodedata

VERSION='1.1.0'
THRESHOLD=.62
STOP={'el','la','los','las','un','una','de','del','en','al','y','que','se','es','con','por','para','hay','a','mi','su','esta','este','muy','desde','frente','numero','nro','cerca'}
ALIASES={'hoyo':'bache','hueco':'bache','pozo':'bache','baches':'bache','pista':'via','calzada':'via','pavimento':'via','asfalto':'via','luminaria':'alumbrado','luminarias':'alumbrado','farol':'alumbrado','foco':'alumbrado','basuras':'basura','residuos':'basura','desechos':'basura','ruidos':'ruido','fuga':'agua','fugas':'agua','veredas':'vereda','hundida':'hundimiento','hundido':'hundimiento'}
AREAS={
 'Obras públicas':{'bache','vereda','via','hundimiento'},
 'Alumbrado público':{'alumbrado','poste','apagado','iluminacion'},
 'Limpieza y residuos':{'basura','limpieza','contenedor','recoleccion'},
 'Agua y saneamiento':{'agua','desague','alcantarilla','tuberia','inundacion'},
 'Convivencia vecinal':{'ruido','musica','bulla','altavoz'},
}
def normalize(text):
 text=''.join(c for c in unicodedata.normalize('NFKD',str(text or '').lower()) if not unicodedata.combining(c))
 return ' '.join(re.findall(r'[a-z0-9]+',text))
def tokens(text):return [ALIASES.get(t,t) for t in normalize(text).split() if t not in STOP and not t.isdigit()]
def cosine(a,b):
 x,y=Counter(tokens(a)),Counter(tokens(b));den=math.sqrt(sum(n*n for n in x.values())*sum(n*n for n in y.values()))
 return sum(v*y[k] for k,v in x.items())/den if den else 0.0
def classify_area(description):
 words=set(tokens(description));scores={area:sorted(words&keys) for area,keys in AREAS.items()};best=max((len(v) for v in scores.values()),default=0)
 winners=[area for area,found in scores.items() if len(found)==best and best]
 if len(winners)!=1:return {'area':'Revisión municipal','confidence':0.0,'signals':[],'reason':'No hay una temática dominante; requiere clasificación humana.'}
 area=winners[0];return {'area':area,'confidence':round(min(.95,.45+.15*best),2),'signals':scores[area],'reason':'Términos reconocidos: '+', '.join(scores[area])+'. Sugerencia, no asignación automática.'}
def timestamp(value):
 if not value:return None
 try:
  d=datetime.fromisoformat(str(value).replace('Z','+00:00'));return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)
 except (ValueError,TypeError):return None
def haversine(a,b):
 r=6371000;lat1,lat2=math.radians(float(a['latitude'])),math.radians(float(b['latitude']));dl=lat2-lat1;dn=math.radians(float(b['longitude'])-float(a['longitude']))
 h=math.sin(dl/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dn/2)**2
 return 2*r*math.asin(min(1,math.sqrt(h)))
def location_signal(a,b):
 for field,label in [('country','país'),('department','departamento / región')]:
  if a.get(field) and b.get(field) and normalize(a[field])!=normalize(b[field]):
   return {'available':True,'score':0,'conflict':True,'reason':f'Los reportes declaran distinto {label}; no se propone unir los casos.'}
 if all(r.get(k) is not None for r in [a,b] for k in ['latitude','longitude']):
  try:
   distance=haversine(a,b)
   return {'available':True,'score':max(0,1-distance/160) if distance<=80 else .25 if distance<=250 else 0,'conflict':distance>250,'reason':f'Coordenadas aportadas: distancia aproximada {distance:.0f} m. No se usa geocodificación externa.'}
  except (ValueError,TypeError,OverflowError):pass
 x,y=normalize(a.get('location')),normalize(b.get('location'))
 if not x or not y:return {'available':False,'score':0,'conflict':False,'reason':'Falta ubicación en al menos un reporte.'}
 ignore={'calle','c','av','avenida','jr','jiron','altura','frente','al','a','del','de','numero','n','nro','en','la','el'}
 tx,ty=set(x.split())-ignore,set(y.split())-ignore
 nx,ny={t for t in tx if t.isdigit()},{t for t in ty if t.isdigit()};wx,wy=tx-nx,ty-ny
 shared=len(wx&wy)/len(wx|wy) if wx|wy else 0
 anchored_x=bool(nx and wx and (len(wx)>=2 or set(x.split())&{'calle','avenida','av','jiron','jr'}))
 anchored_y=bool(ny and wy and (len(wy)>=2 or set(y.split())&{'calle','avenida','av','jiron','jr'}))
 if anchored_x and anchored_y and shared<.25:return {'available':True,'score':0,'conflict':True,'reason':'Los nombres de calle aportados son diferentes; no se propone unir los casos.'}
 if anchored_x and anchored_y and not nx&ny:return {'available':True,'score':0,'conflict':True,'reason':'Las numeraciones aportadas son diferentes. Sin coordenadas, no se presume proximidad.'}
 if nx&ny and shared>=.65:return {'available':True,'score':round(.75+.25*shared,3),'conflict':False,'reason':'Coinciden el nombre de la calle y la numeración aportada. Dirección declarada, no verificada en terreno.'}
 return {'available':True,'score':round(min(.45,shared*.45),3),'conflict':False,'reason':'La referencia de ubicación es parcial o genérica; necesita revisión humana.'}
def compare_reports(a,b):
 text=cosine(a.get('description',''),b.get('description',''));loc=location_signal(a,b);ta,tb=timestamp(a.get('created_at')),timestamp(b.get('created_at'))
 hours=abs((ta-tb).total_seconds())/3600 if ta and tb else None
 temporal=max(0,1-hours/144) if hours is not None and hours<=72 else .2 if hours is not None and hours<=168 else 0
 score=round(.40*text+.45*loc['score']+.15*temporal,4)
 area_a,area_b=classify_area(a.get('description','')),classify_area(b.get('description',''))
 area_conflict=area_a['area']!='Revisión municipal' and area_b['area']!='Revisión municipal' and area_a['area']!=area_b['area']
 signals=[{'name':'Texto','available':bool(tokens(a.get('description','')) and tokens(b.get('description',''))),'value':round(text,3),'reason':f'Similitud coseno de términos normalizados: {text:.2f}. Se homologan términos como hoyo, hueco y bache.'},{'name':'Ubicación',**loc},{'name':'Tiempo','available':hours is not None,'value':round(temporal,3),'reason':f'Diferencia entre fechas aportadas: {hours:.1f} horas.' if hours is not None else 'Falta una fecha válida; no se supone cercanía temporal.'}]
 if loc['conflict'] or area_conflict:outcome='independiente';reason=loc['reason'] if loc['conflict'] else 'Las temáticas dominantes son distintas; se conserva la independencia.'
 elif text>=.17 and loc['score']>=.70 and score>=THRESHOLD and (hours is None or hours<=168):outcome='sugerido';reason='Coincidencia suficiente de texto y ubicación; el operador debe confirmar o rechazar.'
 else:outcome='revision';reason='Evidencia insuficiente para sugerir una vinculación segura. Se mantiene separado para revisión.'
 return {'version':VERSION,'score':score,'threshold':THRESHOLD,'outcome':outcome,'reason':reason,'signals':signals,'automatic_link':False}
def evaluate(records,pairs):
 by_id={r['id']:r for r in records};tp=fp=fn=tn=review=0;details=[]
 for pair in pairs:
  result=compare_reports(by_id[pair['a']],by_id[pair['b']]);predicted=result['outcome']=='sugerido';actual=bool(pair['duplicate']);review+=result['outcome']=='revision'
  tp+=predicted and actual;fp+=predicted and not actual;fn+=not predicted and actual;tn+=not predicted and not actual
  details.append({**pair,'predicted_duplicate':predicted,'outcome':result['outcome'],'score':result['score']})
 precision=tp/(tp+fp) if tp+fp else 0;recall=tp/(tp+fn) if tp+fn else 0
 labeled=[r for r in records if r.get('expected_area')];correct=sum(classify_area(r['description'])['area']==r['expected_area'] for r in labeled)
 return {'pairs':len(pairs),'tp':int(tp),'fp':int(fp),'fn':int(fn),'tn':int(tn),'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0,'review_pairs':int(review),'area_correct':correct,'area_total':len(labeled),'area_accuracy_pct':100*correct/len(labeled) if labeled else 0,'details':details,'limitation':'Muestra ficticia etiquetada manualmente para regresión, no evaluación municipal externa. Las revisiones cuentan como no duplicado para estas métricas.'}
