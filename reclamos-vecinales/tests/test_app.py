from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_app_starts_and_compares():
 root=Path(__file__).resolve().parents[1]
 app=AppTest.from_file(str(root/'app.py'),default_timeout=120).run()
 assert not app.exception
 assert app.metric[0].value=='352'
 assert app.metric[1].value=='35'
 buttons=[b for b in app.button if b.label=='Comparar perfiles A, B y C']
 assert len(buttons)==1
 buttons[0].click().run()
 assert not app.exception
