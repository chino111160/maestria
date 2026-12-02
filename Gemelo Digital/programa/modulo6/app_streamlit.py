"""Dashboard del gemelo digital de la linea de embotellado.
Ejecutar desde la carpeta programa/ :   PYTHONPATH=. streamlit run modulo6/app_streamlit.py"""
import pandas as pd
import streamlit as st
from gd import Linea, cargar_costos, cargar_parametros, cargar_productos, economia, modificar

st.set_page_config(page_title="Gemelo digital - linea de embotellado", layout="wide")
st.title("Gemelo digital - linea de embotellado")

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
with st.sidebar:
    st.header("Escenario")
    demanda = st.slider("Demanda (unidades por turno)", 100, 300, 200, 10)
    etiq = st.selectbox("Etiquetadoras", [1, 2], index=0)
    llen = st.selectbox("Llenadoras", [1, 2], index=0)
    mttr = st.slider("MTTR (min) de todas las maquinas", 5, 40, 20, 5)
    pa, pb = st.slider("% de producto A", 0, 100, 50, 5), st.slider("% de producto B", 0, 100, 30, 5)
    n = st.slider("Replicas", 1, 10, 3)
if pa + pb > 100:
    st.error("A + B no puede superar 100 %"); st.stop()

q = modificar(p, {("Etiquetado", "recursos"): etiq, ("Llenado", "recursos"): llen})
q["mttr_min"] = float(mttr)
mix = pr.copy(); mix["prob"] = [pa / 100, pb / 100, (100 - pa - pb) / 100]

filas, ult = [], None
for k in range(n):
    l = Linea(q, mix, ia_min=480 / demanda, semilla=1000 + k, plazo_min=60)
    r = l.correr(); e = economia(l, r, c, mix)
    filas.append({"terminadas": r["terminadas"], "buenas": e["buenas"], "ciclo": r["ciclo_medio"], "wip": r["wip_prom"],
                  "utilidad": e["utilidad"], "costo_unit": e["costo_unitario"], "tardias": r["tardias"]})
    ult = (l, r)
d = pd.DataFrame(filas).mean()

a, b, c3, d4 = st.columns(4)
a.metric("Unidades buenas / turno", f"{d.buenas:.0f}")
b.metric("Ciclo medio (min)", f"{d.ciclo:.1f}")
c3.metric("Utilidad / turno (USD)", f"{d.utilidad:.0f}")
d4.metric("Costo por unidad (USD)", f"{d.costo_unit:.2f}")

l, r = ult
col1, col2 = st.columns(2)
col1.subheader("Utilizacion por estacion")
col1.bar_chart(r["estaciones"].set_index("estacion").util)
col2.subheader("Unidades en proceso (ultima replica)")
col2.line_chart(pd.DataFrame({"WIP": [s[1] for s in l.serie]}, index=[s[0] for s in l.serie]))
st.subheader("Indicadores por estacion")
st.dataframe(r["estaciones"].round(3), use_container_width=True)
