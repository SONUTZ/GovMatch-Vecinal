from pathlib import Path
import sys,json,csv,io
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from backend.demo import demo_records,REFERENCE_DATE
from backend.store import summarize
from govmatch import load_data
data=load_data();records=demo_records()
snapshot={'version':'2.0.0','is_synthetic':True,'reference_date':REFERENCE_DATE,'note':'Los 480 reclamos de esta vista son ficticios. El directorio y los retos son datos oficiales independientes.','complaints':records,'official':{'catalog_records':len(data['catalog']),'challenge_records':len(data['challenges']),'challenges':data['challenges'],'catalog':data['catalog'][['candidate_id','nombre_empresa','sector_vertical','pagina_web','record_number','source_file']].to_dict('records'),'maturity':data['maturity'].to_dict('records'),'note':'Los retos son respuestas anónimas, no reclamos individuales.'},'summary':summarize(records)}
destination=root/'web/public/official-snapshot.json';destination.parent.mkdir(parents=True,exist_ok=True);destination.write_text(json.dumps(snapshot,ensure_ascii=False),encoding='utf8')
out=io.StringIO();writer=csv.writer(out);writer.writerow(['country','department','topic','title','description','status','priority','channel','created_at','due_at']);writer.writerow(['Perú','La Libertad','Limpieza urbana','Ejemplo de reclamo ficticio','Registro de ejemplo; reemplazar por la descripción del proceso.','Pendiente','Media','Web','2026-12-14T12:00:00+00:00','2026-12-21T23:59:59+00:00'])
(root/'web/public/plantilla_reclamos.csv').write_text(out.getvalue(),encoding='utf-8-sig')
print(json.dumps({'snapshot':str(destination),'demo_records':len(records),'official_challenges':len(data['challenges']),'bytes':destination.stat().st_size}))
