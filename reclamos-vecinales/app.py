from pathlib import Path
import json,os
import pandas as pd
import streamlit as st
from govmatch import load_data,default_challenge,GovMatch,MunicipalityProfile
from govmatch.web import WebVerifier
from govmatch.model import OpenModel
from govmatch.report import markdown

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='GovMatch Vecinal',page_icon='🏛️',layout='wide')
st.markdown('<style>.stApp{background:#f6f8fa}h1,h2,h3{color:#123a4b}.hero{background:linear-gradient(115deg,#123a4b,#19675e);padding:30px;border-radius:20px;color:white;margin-bottom:22px}.hero h1{color:white!important}.hero p{color:#c3e3dc}div[data-testid="stMetric"]{background:white;padding:18px;border-radius:12px;border:1px solid #dfebe9}div[data-testid="stSidebar"]{background:#eaf1f2}</style>',unsafe_allow_html=True)
@st.cache_resource
def resources(path):
 data=load_data(path or None);return data,GovMatch(data)
@st.cache_resource
def model_resource(path,revision):return OpenModel(path=path,revision=revision)
with st.sidebar:
 st.markdown('## 🏛️ GovMatch\n**Vecinal**')
 st.caption('Del reclamo a un piloto municipal con evidencia.')
 location=st.text_input('Carpeta de los CSV',value=os.environ.get('GOVMATCH_DATA',''))
 verify=st.toggle('Verificar fuentes públicas',value=True)
 use_model=st.toggle('Usar modelo abierto local',value=(ROOT/'model_manifest.json').exists())
 st.caption('Las consultas web no requieren claves API. La primera carga del modelo requiere sus pesos locales o internet.')
 st.markdown('---\n**Uso responsable**\n\nDescribe procesos y necesidades; evita incluir datos personales de vecinos.')
try:data,engine=resources(location)
except Exception as exc:st.error(str(exc));st.stop()
st.markdown('<div class="hero"><small>INTELIGENCIA PARA GOBIERNOS LOCALES</small><h1>Reclamos mejor gestionados.<br>Decisiones mejor sustentadas.</h1><p>Describe tu necesidad, configura el perfil municipal y explora hasta tres alternativas del directorio oficial.</p></div>',unsafe_allow_html=True)
for col,label,value in zip(st.columns(4),['Registros del directorio','Desafíos reales','Archivos CSV','Alternativas máximas'],[len(data['catalog']),len(data['challenges']),len(data['audit']['inventory']),3]):col.metric(label,value)
tabs=st.tabs(['1 · Necesidad y perfil','2 · Recomendaciones','3 · Pruebas del jurado','4 · Datos y método'])
with tabs[0]:
 st.subheader('Empieza por un reto real')
 choices={c['challenge_id']:c for c in data['challenges']};default=default_challenge(data)
 selected=st.selectbox('Reto municipal',list(choices),index=list(choices).index(default['challenge_id']),format_func=lambda k:choices[k]['text'][:115]+'…')
 challenge=choices[selected]
 st.caption(f"Origen: {challenge['source_file']} · registro CSV {challenge['record_number']} · municipio anonimizado")
 with st.form('recommend'):
  query=st.text_area('Describe el problema que quieres resolver',value=challenge['text'],height=170,key='query_'+selected)
  c1,c2=st.columns(2)
  with c1:
   channel=st.selectbox('Canal actual de reclamos',['multicanal','whatsapp','web','telefono','presencial','desconocido'])
   tools=st.text_input('Herramientas actuales','Excel')
   country=st.selectbox('País, para contexto agregado',['desconocido','Argentina','Chile','Uruguay','Otro'])
  with c2:
   capacity=st.selectbox('Capacidad del equipo técnico',['limitada','integracion','desconocida'],format_func=lambda v:{'limitada':'Sin equipo de integración','integracion':'Equipo con capacidad de integración','desconocida':'Desconocida'}[v])
   budget=st.selectbox('Presupuesto disponible',['limitado','disponible','desconocido'])
   hard=st.multiselect('Requisitos indispensables: deben tener evidencia',['offline_certificado','codigo_abierto','on_premise'])
  submitted=st.form_submit_button('Encontrar alternativas con evidencia →',type='primary')
 if submitted:
  with st.status('Consultando directorio, perfil y fuentes…',expanded=True) as status:
   try:
    st.write('Recuperando candidatos del catálogo oficial y aplicando criterios del perfil.')
    model=None
    if use_model:
     manifest=json.loads((ROOT/'model_manifest.json').read_text()) if (ROOT/'model_manifest.json').exists() else {}
     path=ROOT/manifest.get('local_folder','models/Qwen2.5-0.5B-Instruct')
     model=model_resource(str(path) if path.exists() else None,manifest.get('revision'))
     st.write('El modelo abierto seleccionará únicamente IDs con evidencia recuperada.')
    profile=MunicipalityProfile(channel,tools,capacity,budget,country,tuple(hard))
    result=engine.recommend(query,profile,{'file':challenge['source_file'],'record_number':challenge['record_number']},WebVerifier(ROOT/'.cache/web') if verify else None,model)
    st.session_state['result']=result;status.update(label='Análisis completo. Abre la pestaña 2 · Recomendaciones.',state='complete')
   except Exception as exc:status.update(label='No se pudo completar el análisis',state='error');st.error(str(exc))
with tabs[1]:
 result=st.session_state.get('result')
 if not result:st.info('Completa la necesidad y el perfil en la primera pestaña.')
 else:
  st.subheader('Alternativas para evaluar, no decisiones automáticas')
  st.caption('Resultado del perfil mostrado. Los cambios del formulario se aplican al volver a analizar.')
  st.json(result['profile'],expanded=False)
  if not result['options']:st.warning(result['diagnostic']['reason'])
  for option in result['options']:
   with st.container(border=True):
    a,b=st.columns([4,1]);a.subheader(f"{option['priority']}. {option['company']}");b.metric('Puntaje de orden',f"{option['score']:.3f}")
    st.write(option['fit_reason']);st.caption(f"{option['candidate_id']} · {option['source']['file']} · registro CSV {option['source']['record_number']}")
    with st.expander('Evidencia del catálogo y ajustes del perfil',expanded=True):
     for proof in option['evidence']:st.markdown(f"**{proof['field']}** · `{proof['evidence_id']}`\n\n> {proof['quote']}")
     st.dataframe(pd.DataFrame(option['adjustments']),hide_index=True)
    st.markdown('**Fuentes públicas** · '+option['web']['status'])
    for source in option['web']['sources']:
     st.link_button(source['title'][:90],source['url']);st.caption('Consulta: '+source['retrieved_at'])
     for quote in source['quotes']:st.info(quote)
    for pending in option['pending']:st.write('• '+pending)
    st.success('Siguiente paso: '+option['next_step'])
  if result['model']['status']!='validado':st.warning('Estado del modelo: '+result['model']['status']+'. El resultado conserva el ranking determinista; no se presenta como una selección válida del modelo.')
  st.markdown('### Un piloto que se pueda medir')
  for metric in result['pilot']['metrics']:st.markdown('**'+metric['name']+'**: '+metric['formula'])
  st.caption(result['pilot']['baseline'])
  a,b=st.columns(2);a.download_button('Descargar informe Markdown',markdown(result),'informe_govmatch.md','text/markdown');b.download_button('Descargar evidencia JSON',json.dumps(result,ensure_ascii=False,indent=2),'evidencia_govmatch.json','application/json')
  with st.expander('Trazabilidad del modelo'):st.json(result['model'])
with tabs[2]:
 st.subheader('Mismo problema, dos municipios; y una abstención')
 st.write('Comparación rápida del ranking, sin repetir web ni inferencia. El notebook prueba el flujo completo.')
 if st.button('Comparar perfiles A, B y C'):
  q=default_challenge(data)['text'];a=MunicipalityProfile('whatsapp','Excel','limitada','limitado');b=MunicipalityProfile('whatsapp','CRM y API','integracion','disponible');c=MunicipalityProfile(hard_requirements=('offline_certificado',))
  rows=[]
  for label,p in [('A · equipo limitado',a),('B · integración',b),('C · sin evidencia indispensable',c)]:
   r=engine.recommend(q,p)
   for x in r['options']:rows.append({'perfil':label,'prioridad':x['priority'],'empresa':x['company'],'puntaje':x['score'],'ajustes':'; '.join(y['reason'] for y in x['adjustments'])})
   if not r['options']:rows.append({'perfil':label,'prioridad':None,'empresa':'Abstención','puntaje':None,'ajustes':r['diagnostic']['reason']})
  st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
with tabs[3]:
 st.subheader('Datos originales y decisiones explicables')
 st.dataframe(pd.DataFrame(data['audit']['inventory']),hide_index=True,use_container_width=True)
 st.write(data['audit']['note']);st.markdown('**Campos faltantes en el catálogo**');st.bar_chart(pd.Series(data['audit']['missing']))
 st.markdown('**Índices de madurez agregados: contexto, no identificación municipal**');st.dataframe(data['maturity'],hide_index=True)
 st.caption('Los índices no se enlazan a respuestas anónimas ni se asignan a un municipio por posición. El perfil lo proporciona el funcionario.')
 st.markdown('**Método:** TF-IDF → requisitos indispensables → ajustes del perfil → verificación pública → selección acotada por Qwen → validación de IDs y evidencia → piloto medible.')
