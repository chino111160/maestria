# Dashboard interactivo (Streamlit): se prueba en modo 'headless' cambiando controles y leyendo las metricas
import warnings; warnings.filterwarnings("ignore")
import logging; logging.disable(logging.CRITICAL)
from streamlit.testing.v1 import AppTest

at = AppTest.from_file("app_streamlit.py", default_timeout=120).run()
def metricas(at): return {m.label: m.value for m in at.metric}
print("Excepciones al cargar:", len(at.exception))
print("Controles:", [s.label for s in at.slider], "+", [s.label for s in at.selectbox])
print("\nEscenario inicial (200 u/turno, 1 etiquetadora, 1 llenadora):")
for k, v in metricas(at).items(): print(f"  {k:<28}{v}")

at.selectbox[0].set_value(2).run()                       # segunda etiquetadora
print("\nCon 2 etiquetadoras:")
for k, v in metricas(at).items(): print(f"  {k:<28}{v}")
at.selectbox[1].set_value(2).run()                       # segunda llenadora
print("\nCon 2 etiquetadoras y 2 llenadoras:")
for k, v in metricas(at).items(): print(f"  {k:<28}{v}")
print("\nTablas en pantalla:", len(at.dataframe), "| graficos:", len(at.get('arrow_bar_chart')) + len(at.get('arrow_line_chart')))
