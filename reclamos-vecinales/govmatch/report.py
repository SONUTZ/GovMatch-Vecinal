import json
def markdown(result):
 lines=['# GovMatch Vecinal','## Necesidad municipal',result['query'],'','## Perfil informado',json.dumps(result['profile'],ensure_ascii=False),f"\nResultado: **{result['status']}**"]
 if result['challenge_source']:lines+=['\nFuente del reto: '+json.dumps(result['challenge_source'],ensure_ascii=False)]
 if not result['options']:lines+=['\n'+result['diagnostic']['reason'],'Requisitos sin verificar: '+', '.join(result['profile']['hard_requirements'])]
 for c in result['options']:
  lines += [f"\n## {c['priority']}. {c['company']} — {c['candidate_id']}",c['fit_reason'],f"Fuente: `{c['source']['file']}`, registro CSV {c['source']['record_number']}.",'### Evidencia declarada']
  for e in c['evidence']:lines.append(f"- [{e['evidence_id']}] `{e['field']}`: «{e['quote']}»")
  lines+=['### Verificación web',c['web']['status']]
  for s in c['web']['sources']:
   lines += [f"- [{s['title']}]({s['url']}) · consultada {s['retrieved_at']}"]
   lines += ['  - «'+q+'»' for q in s['quotes']]
  lines+=['### Pendientes']+['- '+p for p in c['pending']]+['### Siguiente paso',c['next_step']]
 lines+=['\n## Piloto medible',result['pilot']['scope']]+[f"- **{m['name']}**: {m['formula']}" for m in result['pilot']['metrics']]+[result['pilot']['baseline'],'\n## Modelo abierto',json.dumps({k:v for k,v in result['model'].items() if k!='raw_output'},ensure_ascii=False),'\nLas afirmaciones del catálogo y del proveedor son declaraciones, no garantías de resultados. La recomendación orienta una evaluación humana y no reemplaza una contratación pública.']
 return '\n'.join(lines)
