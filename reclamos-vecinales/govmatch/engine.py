from dataclasses import dataclass,asdict
from datetime import datetime,timezone
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .data import norm,TEXT_FIELDS

@dataclass(frozen=True)
class MunicipalityProfile:
 channel:str='desconocido'
 tools:str='desconocido'
 technical_capacity:str='desconocida'
 budget:str='desconocido'
 country:str='desconocido'
 hard_requirements:tuple=()
 def validate(self):
  if self.technical_capacity not in ['limitada','integracion','desconocida']:raise ValueError('Capacidad técnica no válida.')
  if self.budget not in ['limitado','disponible','desconocido']:raise ValueError('Presupuesto no válido.')
  if any(r not in ['offline_certificado','codigo_abierto','on_premise'] for r in self.hard_requirements):raise ValueError('Requisito indispensable no reconocido.')
  return self

RULES={
 'simple':r'sin c[oó]digo|no[ -]?code|sin necesidad de program|panel web|saas|nube|cloud',
 'integration':r'\bapi[s]?\b|webhook|interoperab|integraci[oó]n con|integraciones',
 'specialized':r'headless|exclusivamente en el backend|mapeo de endpoints|web services soap|infraestructuras legacy',
 'pilot_free':r'gratuit[oa]s?|sin costo|free (?:pilot|trial)',
 'export':r'\bcsv\b|\bexcel\b|exportaci[oó]n|exportar',
 'on_premise':r'on[ -]premis(?:e|es)|servidores (?:propios|municipales)|infraestructura (?:propia|municipal)',
 'codigo_abierto':r'c[oó]digo abierto|open[ -]source',
 'offline_certificado':r'(?:operaci[oó]n|funcionamiento) (?:totalmente )?(?:offline|sin conexi[oó]n).{0,60}certificad|certificad.{0,60}(?:operaci[oó]n|funcionamiento) (?:totalmente )?(?:offline|sin conexi[oó]n)',
}
DOMAIN=r'reclamo|reclama[cç]|queja|incidencia|atenci[oó]n ciudadana|solicitud(?:es)? ciudadan|servicio(?:s)? al ciudadano|citizen service|citizen complaint|atendimento ao cidad'
STOP=['de','la','el','los','las','en','y','o','a','para','por','con','un','una','que','del','al','se','su','sus','es','como','the','and','of','to','for','in','on','as','do','da','e','os','no','nos','um','uma']
def evidence(row,pattern,code):
 for field in TEXT_FIELDS:
  text=str(row[field]);match=re.search(pattern,text,re.I)
  if match:
   # Negative claims must never be treated as evidence of a capability.
   prefix=norm(text[max(0,match.start()-35):match.start()])
   if re.search(r'(?:no|sin|nao)\s+(?:es\s+|son\s+|ofrece\s+|ofrecemos\s+|incluye\s+|contamos con\s+)?$',prefix):continue
   quote=text[max(0,match.start()-110):min(len(text),match.end()+220)].strip()
   return {'evidence_id':row.candidate_id+':'+code,'field':field,'quote':quote,'source_file':row.source_file,'record_number':int(row.record_number),'kind':'declaracion_catalogo'}
 return None

class GovMatch:
 def __init__(self,data,min_similarity=.045):
  self.data=data;self.catalog=data['catalog'];self.min_similarity=min_similarity
  self.vectorizer=TfidfVectorizer(strip_accents='unicode',lowercase=True,ngram_range=(1,2),min_df=1,max_df=.98,sublinear_tf=True,stop_words=STOP)
  self.matrix=self.vectorizer.fit_transform(self.catalog.search_text)
 def retrieve(self,query,profile,limit=18):
  profile.validate()
  if not query or len(query.strip())<10:raise ValueError('Describe el problema con al menos 10 caracteres.')
  query=' '.join(query.split())[:6000]
  if not re.search(DOMAIN,query,re.I):return [],{'reason':'La consulta está fuera del alcance de atención ciudadana y reclamos vecinales.','excluded':[]}
  query_vector=self.vectorizer.transform([query]);similarities=cosine_similarity(query_vector,self.matrix)[0]
  indices=np.argsort(-similarities,kind='stable');candidates=[];excluded=[];seen=set()
  for index in indices:
   row=self.catalog.iloc[index];similarity=float(similarities[index])
   if similarity<self.min_similarity:break
   if row.company_key in seen:continue
   if not re.search(DOMAIN,' '.join(row.get(f,'') for f in ['descripcion_solucion','problema_publico_objetivo','propuesta_gobierno_local','sector_vertical']),re.I):continue
   proofs={key:proof for key,pattern in RULES.items() if (proof:=evidence(row,pattern,key))}
   missing=[r for r in profile.hard_requirements if r not in proofs]
   if missing:
    excluded.append({'candidate_id':row.candidate_id,'company':row.nombre_empresa,'unverified_requirements':missing});continue
   score=similarity;adjustments=[]
   def adjust(points,key,label):
    nonlocal score
    if key in proofs:score+=points;adjustments.append({'points':points,'reason':label,'evidence_id':proofs[key]['evidence_id']})
   if profile.technical_capacity=='limitada':
    adjust(.055,'simple','Declara una interfaz o modalidad que merece evaluar para un equipo pequeño; no prueba facilidad de adopción.')
    adjust(-.14,'specialized','La arquitectura declarada requiere revisar apoyo de integración especializado.')
   elif profile.technical_capacity=='integracion':adjust(.065,'integration','Declara capacidades de integración que el equipo técnico puede evaluar.')
   if profile.budget=='limitado':adjust(.025,'pilot_free','Declara un piloto sin costo; confirmar alcance y costos posteriores.')
   if 'excel' in norm(profile.tools):adjust(.025,'export','Declara exportación o formatos compatibles; verificar el flujo real con Excel.')
   channel=norm(profile.channel)
   if channel not in ['desconocido','', 'multicanal']:
    channel_proof=evidence(row,re.escape(channel),'channel')
    if channel_proof:proofs['channel']=channel_proof;adjust(.025,'channel','El canal actual aparece en la declaración del catálogo.')
   overlap=query_vector.multiply(self.matrix[index]).toarray()[0]
   terms=self.vectorizer.get_feature_names_out();top_terms=[terms[i] for i in np.argsort(-overlap)[:8] if overlap[i]>0]
   relevant=evidence(row,DOMAIN,'citizen_services')
   if relevant:proofs['citizen_services']=relevant
   issues=['Precio de licencia, puesta en marcha y costo mensual total: no confirmado.','Integración con los sistemas concretos del municipio: pendiente de demostración.','Seguridad, protección de datos, accesibilidad, soporte y condiciones de contratación: revisar antes del piloto.']
   if profile.technical_capacity=='desconocida':issues.append('La capacidad técnica municipal no fue informada.')
   if profile.budget=='desconocido':issues.append('El presupuesto municipal no fue informado.')
   candidates.append({'candidate_id':row.candidate_id,'company':row.nombre_empresa,'solution':row.nombre_solucion or 'Nombre de solución no informado','web_raw':row.pagina_web,'similarity':round(similarity,6),'score':round(score,6),'matched_terms':top_terms,'adjustments':adjustments,'evidence':list(proofs.values()),'description':row.descripcion_solucion[:2200],'pilot_declaration':row.poc_piloto_gratuito[:1600],'contract_declaration':row.modelo_contratacion or 'No informado','country_declaration':row.paises_operacion,'pending':issues,'source':{'file':row.source_file,'record_number':int(row.record_number)},'web':{'status':'no_verificada','sources':[]}})
   seen.add(row.company_key)
   if len(candidates)>=max(30,limit):break
  candidates.sort(key=lambda c:(-c['score'],c['candidate_id']))
  return candidates[:limit],{'reason':'' if candidates else 'No se encontró una alternativa con evidencia suficiente para los requisitos indispensables. Esto no demuestra que la capacidad sea inexistente; falta confirmarla.','excluded':excluded[:20]}
 def recommend(self,query,profile,challenge=None,verifier=None,model=None,max_options=3):
  shortlist,diagnostic=self.retrieve(query,profile)
  if verifier:
   for candidate in shortlist[:3]:candidate['web']=verifier.verify(candidate)
  # Web availability alone never adds a compatibility bonus.
  options=shortlist[:min(3,max(0,max_options))]
  model_report={'status':'no_ejecutado','selected_ids':[]}
  if model and shortlist:
   model_report=model.choose(query,profile,shortlist[:6])
   if model_report['status']=='validado':
    by_id={c['candidate_id']:c for c in shortlist};options=[by_id[c] for c in model_report['selected_ids'][:3]]
  for i,option in enumerate(options,1):
   if verifier and option['web']['status']=='no_verificada':option['web']=verifier.verify(option)
   option['priority']=i
   option['fit_reason']='Coincide con atención ciudadana y con estos términos del reto: '+', '.join(option['matched_terms'][:6])+'. Ver los extractos y ajustes; el puntaje no es una probabilidad de éxito.'
   option['next_step']='Solicitar una demostración con 20 reclamos ficticios de dos canales. Verificar detección de duplicados, derivación y trazabilidad; pedir propuesta económica y condiciones de datos antes de acordar un piloto de 30 días.'
  return {'generated_at':datetime.now(timezone.utc).isoformat(),'query':query,'challenge_source':challenge,'profile':asdict(profile),'options':options,'status':'alternativas_para_validar' if options else 'abstencion','diagnostic':diagnostic,'model':model_report,'shortlist_count':len(shortlist),'method':'TF-IDF (1–2 gramas) + ajustes explícitos + selección acotada por modelo abierto cuando está habilitado. Sin validación externa de efectividad.','pilot':{'duration_days':30,'scope':'Un canal oficial, un tipo de reclamo y responsables definidos. No automatizar decisiones sensibles.','metrics':[{'name':'Tiempo de primera respuesta','formula':'Mediana de fecha de primera respuesta menos fecha de ingreso; informar horario de atención y casos sin respuesta por separado.'},{'name':'Resolución dentro del plazo','formula':'100 × reclamos cuyo plazo ya venció y que se resolvieron a tiempo / total de reclamos cuyo plazo ya venció; excluir duplicados y publicar el denominador.'}],'baseline':'Medir los mismos indicadores durante dos semanas previas; la comparación antes/después no prueba causalidad.'}}
