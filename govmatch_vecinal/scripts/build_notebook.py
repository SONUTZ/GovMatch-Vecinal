from pathlib import Path
import json,hashlib
import nbformat as nbf
ROOT=Path(__file__).resolve().parents[1]
logic=(ROOT/'govmatch/logic.py').read_text(encoding='utf8')
demo=json.loads((ROOT/'data/demo_reports.json').read_text(encoding='utf8'));extra=json.loads((ROOT/'data/evaluation_reports.json').read_text(encoding='utf8'));pairs=json.loads((ROOT/'data/evaluation_pairs.json').read_text(encoding='utf8'))
nb=nbf.v4.new_notebook();cells=[]
def section(text,code):cells.extend([nbf.v4.new_markdown_cell(text),nbf.v4.new_code_cell(code)])
cells.append(nbf.v4.new_markdown_cell('''# GovMatch Vecinal · detección y clasificación explicables

Notebook autocontenido para Kaggle, sin interfaz, base de datos, internet, GPU ni claves API. Usa la **misma lógica Python** del servidor: similitud de texto, ubicación declarada o coordenadas y cercanía temporal. Las vinculaciones reales requieren confirmación humana en la web.

Todos los reportes y sus etiquetas son **ficticios**. Las etiquetas de evaluación se escribieron manualmente, no se generan con la regla evaluada. Es una muestra pequeña de regresión, no una estimación de desempeño en un municipio. Los pares enviados a revisión cuentan como no duplicado al calcular exhaustividad; no se excluyen para mejorar la métrica.

El reto de referencia es «El mismo reclamo ingresado por distintos canales». Si se adjunta `vw_Desafios_01.csv` en Data, se busca por descripción; si no, el experimento continúa con la referencia documentada.'''))
section('## 1. Cargar el módulo compartido\nEl código que sigue es una copia legible y verificable de `govmatch/logic.py`. No importa el servidor ni accede a SQLite.',"# SHA256 del módulo original: "+hashlib.sha256(logic.encode()).hexdigest()+"\n"+logic)
section('## 2. Cargar reportes ficticios y etiquetas manuales\nCuatro reportes forman el recorrido de demo; once ejemplos adicionales permiten comprobar clasificación, falsos positivos y evidencia incompleta. Se evalúan 21 pares etiquetados.', 'import json\nfrom pathlib import Path\nDEMO = json.loads('+repr(json.dumps(demo,ensure_ascii=False))+')\nEXTRA = json.loads('+repr(json.dumps(extra,ensure_ascii=False))+')\nPAIRS = json.loads('+repr(json.dumps(pairs))+')\nRECORDS = DEMO + EXTRA\nprint("Reportes ficticios:",len(RECORDS),"| pares manuales:",len(PAIRS))\nfor row in DEMO: print(row["id"], row["channel"], row["location"])')
section('## 3. Buscar la referencia del reto, si está adjunta\nNo se inventa un ID oficial. El número de registro es un localizador lógico dentro del CSV, contando encabezado.', '''import csv
roots=[Path('/kaggle/input')] if Path('/kaggle/input').exists() else [Path('data/reference')]
files=[p for root in roots if root.exists() for p in root.rglob('vw_Desafios_01.csv')]
references=[]
for file in files:
    with file.open(encoding='utf-8-sig',newline='') as stream:
        for record,row in enumerate(csv.DictReader(stream),2):
            matches=[v for v in row.values() if v and 'mismo reclamo' in v.lower() and 'canal' in v.lower()]
            if matches:
                official_id=next((v for k,v in row.items() if k.lower() in ['id','id_desafio','codigo','identificador'] and v),None)
                references.append({'file':file.name,'logical_record':record,'official_id':official_id,'description':matches[0]})
print(references if references else 'CSV no adjunto. Referencia documentada: reclamo multicanal; colocar el archivo en Data de Kaggle o data/reference local.')''')
section('## 4. Comprobar los tres reportes del mismo bache y el cuarto independiente\nNo se unen por similitud de texto solamente: el cuarto tiene el mismo texto pero una calle distinta. Se muestran todas las señales y se exige la revisión del operador.', '''for a,b in [(0,1),(0,2),(1,2),(0,3)]:
    result=compare_reports(DEMO[a],DEMO[b])
    print(DEMO[a]['id'],DEMO[b]['id'],result['outcome'],result['score'])
    for signal in result['signals']:print('  ',signal['name'],signal['reason'])
for a,b in [(0,1),(0,2),(1,2)]: assert compare_reports(DEMO[a],DEMO[b])['outcome']=='sugerido'
assert compare_reports(DEMO[0],DEMO[3])['outcome']=='independiente'
assert compare_reports(DEMO[0],EXTRA[-1])['outcome']=='revision'
print('Recorrido lógico correcto; no se ejecutó ninguna vinculación automática.')''')
section('## 5. Evaluar duplicados: precisión, exhaustividad y F1\nTP = sugerencia correcta; FP = sugerencia incorrecta; FN = duplicado verdadero que no se sugirió (incluye revisiones); TN = par no duplicado sin sugerencia. Umbral heurístico 0,62, no ajustado con una búsqueda sobre esta muestra.', '''metrics=evaluate(RECORDS,PAIRS)
for key in ['pairs','tp','fp','fn','tn','review_pairs','precision','recall','f1']: print(key,':',metrics[key])
print('Precisión = TP / (TP + FP)')
print('Exhaustividad = TP / (TP + FN)')
print('F1 = 2 * precisión * exhaustividad / (precisión + exhaustividad)')
print('Errores o revisiones:')
for row in metrics['details']:
    if row['predicted_duplicate']!=row['duplicate'] or row['outcome']=='revision':print(row)
assert metrics['tp']+metrics['fp']+metrics['fn']+metrics['tn']==len(PAIRS)
assert metrics['fn']>=1, 'La muestra incluye un duplicado real ficticio sin evidencia suficiente.' ''')
section('## 6. Evaluar sugerencias de área\nSe compara cada sugerencia con la etiqueta manual del reporte, incluyendo Revisión municipal. Las reglas son explicables por términos; no constituyen un modelo entrenado ni una precisión validada externamente.', '''for row in RECORDS:
    prediction=classify_area(row['description'])
    print(row['id'],'| esperado:',row['expected_area'],'| sugerido:',prediction['area'],'|',prediction['reason'])
print('Área correcta:',metrics['area_correct'],'/',metrics['area_total'])
print('Porcentaje de sugerencias de área correctas:',round(metrics['area_accuracy_pct'],2),'%')''')
section('## 7. Exportar resultados y probar otro par\nEste archivo se genera con funciones puras, sin UI ni DB. Cambia descripciones, ubicaciones o fechas para comprobar el comportamiento. La ausencia de evidencia no se rellena con datos supuestos.', '''OUTPUT=Path('/kaggle/working') if Path('/kaggle/working').exists() else Path('outputs')
OUTPUT.mkdir(exist_ok=True)
(OUTPUT/'metricas_govmatch.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')
print('Resultados escritos en metricas_govmatch.json')
A={'description':'Bache peligroso en la vía','location':'Calle Los Pinos 120','created_at':'2026-12-14T12:00:00Z'}
B={'description':'Un hueco en la pista necesita reparación','location':'Cerca del parque','created_at':None}
print(json.dumps(compare_reports(A,B),ensure_ascii=False,indent=2))
print(metrics['limitation'])''')
nb.cells=cells;nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}}
nbf.validate(nb);nbf.write(nb,ROOT/'govmatch_vecinal_kaggle.ipynb')
print('Notebook creado:',len(cells),'celdas; módulo SHA256',hashlib.sha256(logic.encode()).hexdigest())
