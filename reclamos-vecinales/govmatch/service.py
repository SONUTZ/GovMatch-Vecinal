"""Mismo recorrido de recomendación para la API, el notebook y las evaluaciones."""
from datetime import datetime,timezone
import threading
from .engine import GovMatch
from .data import norm

MODEL_LOCK=threading.RLock()
class ResilientVerifier:
 def __init__(self,verifier):self.verifier=verifier
 def verify(self,candidate):
  try:return self.verifier.verify(candidate)
  except Exception as exc:
   return {'checked_at':datetime.now(timezone.utc).isoformat(),'status':'pendiente_de_validacion','sources':[],'errors':[{'reason':'No se pudo completar la verificación: '+str(exc)[:180]}],'search':{'status':'no_disponible','results':[]},'cached':False}

class RecommendationService:
 def __init__(self,data,verifier=None,model=None,engine=None):
  self.data=data;self.engine=engine or GovMatch(data);self.verifier=ResilientVerifier(verifier) if verifier else None;self.model=model
 def recommend(self,query,profile,challenge_source=None):
  if challenge_source is None:
   match=next((c for c in self.data['challenges'] if norm(c['text'])==norm(query)),None)
   if match:challenge_source={'file':match['source_file'],'record_number':match['record_number']}
  # Protege la instancia del modelo reutilizada por peticiones concurrentes.
  if self.model:
   with MODEL_LOCK:result=self.engine.recommend(query,profile,challenge_source,self.verifier,self.model)
  else:result=self.engine.recommend(query,profile,challenge_source,self.verifier,None)
  result['verification']={'enabled':self.verifier is not None,'checked_options':sum(bool(c['web'].get('checked_at')) for c in result['options']),'options_with_public_quotes':sum(c['web']['status']=='con_extractos_publicos' for c in result['options']),'pending_options':sum(c['web']['status']!='con_extractos_publicos' for c in result['options']),'note':'Una fuente accesible o una declaración del proveedor no certifica desempeño, costos ni compatibilidad.'}
  return result
