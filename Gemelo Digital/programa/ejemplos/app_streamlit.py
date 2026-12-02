"""Modulo 6 (final) - Dashboard Streamlit: streamlit run app_streamlit.py"""
import pandas as pd, streamlit as st
from m3_linea import construir_y_correr

st.title("Gemelo digital - linea de botellas")
demanda = st.slider("Tiempo entre pedidos (min)", 1.0, 3.0, 2.0, 0.1)
extra = st.checkbox("Segundo etiquetador")
p = pd.read_csv("datos/linea_botellas.csv")
if extra: p.loc[p.estacion == "Etiquetado", "recursos"] = 2
r = construir_y_correr(p, demanda_min=demanda)
c1, c2, c3 = st.columns(3)
c1.metric("Terminadas / turno", r["terminadas"])
c2.metric("Ciclo medio (min)", f"{sum(r['ciclo'])/max(1,len(r['ciclo'])):.1f}")
c3.metric("WIP maximo", r["wip_max"])
st.dataframe(p)
