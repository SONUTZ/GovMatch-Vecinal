"""Synthetic operational records. Never derived from anonymous survey geography."""
from datetime import datetime,timedelta,timezone
import random

REFERENCE_DATE='2026-12-14'
COUNTRIES={
 'Perú':['La Libertad','Lima','Arequipa','Cusco','Piura'],
 'Argentina':['Buenos Aires','Córdoba','Santa Fe','Mendoza','Tucumán'],
 'Chile':['Metropolitana de Santiago','Valparaíso','Biobío','La Araucanía','Los Lagos'],
 'Uruguay':['Montevideo','Canelones','Maldonado','Colonia','Salto'],
}
TOPICS=['Limpieza urbana','Alumbrado público','Vías y veredas','Ruidos molestos','Agua y saneamiento','Atención ciudadana']
STATUSES=['Pendiente','En proceso','Resuelto','Cerrado']
PRIORITIES=['Alta','Media','Baja']
def demo_records(count=480):
 rng=random.Random(14062026);reference=datetime.fromisoformat(REFERENCE_DATE+'T23:59:59+00:00');records=[]
 titles={
  'Limpieza urbana':'Acumulación de residuos en un espacio público',
  'Alumbrado público':'Luminaria apagada en una vía vecinal',
  'Vías y veredas':'Deterioro de vereda que dificulta el paso',
  'Ruidos molestos':'Ruido recurrente fuera del horario habitual',
  'Agua y saneamiento':'Incidencia en drenaje de una vía',
  'Atención ciudadana':'Solicitud repetida recibida por distintos canales',
 }
 for i in range(count):
  country=rng.choices(list(COUNTRIES),weights=[40,25,20,15])[0]
  department=rng.choice(COUNTRIES[country]);topic=rng.choices(TOPICS,weights=[26,22,18,12,14,8])[0]
  created=(reference-timedelta(days=rng.randrange(90),hours=rng.randrange(22))).replace(minute=0,second=0)
  status=rng.choices(STATUSES,weights=[22,27,39,12])[0]
  resolved=created+timedelta(hours=rng.randint(12,300)) if status in ['Resuelto','Cerrado'] else None
  if resolved and resolved>reference:status='En proceso';resolved=None
  responded=created+timedelta(hours=rng.randint(1,76)) if status!='Pendiente' else None
  if responded and responded>reference:responded=None
  if resolved and responded and responded>resolved:responded=resolved
  records.append({'id':f'DEMO-{i+1:04d}','source':'demo','country':country,'department':department,'topic':topic,'title':titles[topic],'description':f'Registro ficticio para demostrar el seguimiento de {topic.lower()}. No representa un caso real ni una persona.','status':status,'priority':rng.choices(PRIORITIES,weights=[26,48,26])[0],'channel':rng.choice(['WhatsApp','Web','Teléfono','Presencial']),'created_at':created.isoformat(),'first_response_at':responded.isoformat() if responded else None,'resolved_at':resolved.isoformat() if resolved else None,'due_at':(created+timedelta(days=7)).isoformat(),'updated_at':created.isoformat(),'revision':1})
 return records
