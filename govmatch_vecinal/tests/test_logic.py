import json
from pathlib import Path
from govmatch.logic import compare_reports,classify_area,evaluate
ROOT=Path(__file__).resolve().parents[1]
def records():return json.loads((ROOT/'data/demo_reports.json').read_text(encoding='utf8'))+json.loads((ROOT/'data/evaluation_reports.json').read_text(encoding='utf8'))
def test_three_same_pothole_suggested_and_fourth_independent():
 r=records()
 for a,b in [(0,1),(0,2),(1,2)]:
  c=compare_reports(r[a],r[b]);assert c['outcome']=='sugerido';assert len(c['signals'])==3;assert not c['automatic_link']
 for i in range(3):assert compare_reports(r[i],r[3])['outcome']=='independiente'
def test_missing_evidence_stays_in_review():
 r=records();value=compare_reports(r[0],r[-1]);assert value['outcome']=='revision';assert not value['signals'][1]['available'];assert not value['signals'][2]['available']
def test_coordinates_and_date_signals():
 a={'description':'Bache grande en la vía','location':'Referencia general','latitude':-8.1,'longitude':-79.0,'created_at':'2026-12-14T10:00:00Z'}
 b={**a,'latitude':-8.1001,'created_at':'2026-12-14T12:00:00Z'};r=compare_reports(a,b);assert r['outcome']=='sugerido';assert '2.0 horas' in r['signals'][2]['reason']
 assert compare_reports(a,{**b,'latitude':-8.2})['outcome']=='independiente'
def test_area_and_metrics_include_reviews():
 assert classify_area('Hueco peligroso en la pista')['area']=='Obras públicas'
 assert classify_area('Necesito orientación administrativa')['area']=='Revisión municipal'
 pairs=json.loads((ROOT/'data/evaluation_pairs.json').read_text(encoding='utf8'));m=evaluate(records(),pairs)
 assert m['tp']+m['fp']+m['fn']+m['tn']==len(pairs);assert m['fn']>=1;assert m['review_pairs']>=1
 assert m['recall']==m['tp']/(m['tp']+m['fn']);assert 0<=m['area_accuracy_pct']<=100
def test_explicit_different_territories_remain_independent():
 from govmatch.logic import compare_reports
 base={'description':'Hay un bache peligroso en la vía','location':'Calle Los Pinos 120','created_at':'2026-12-14T10:00:00+00:00','country':'Perú','department':'La Libertad'}
 for other in [{**base,'country':'Argentina'},{**base,'department':'Lima'}]:
  result=compare_reports(base,other)
  assert result['outcome']=='independiente' and 'distinto' in result['reason']

