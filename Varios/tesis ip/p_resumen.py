# ============================================================================
# TABLERO EJECUTIVO - estado global del CMI
# ============================================================================

import pandas as pd
import streamlit as st

import comun as C
import datos_cmi as D

C.aplicar_estilo()

df = C.cargar_objetivos()
if df.empty:
    st.error("No hay datos. Ejecuta `python crear_bd_cmi.py` en la carpeta del proyecto.")
    st.stop()

ultimo_periodo = df["periodo"].dropna().max()
mes_actual = int(df["mes"].dropna().max())

st.markdown("## Tablero ejecutivo")
st.caption(f"Corte: **{ultimo_periodo}** · mes {mes_actual} de la ejecución del plan · "
           f"{D.EMPRESA['horizonte']}")

# --- fila de indicadores globales -------------------------------------------
n_verde = int((df["estado"] == "verde").sum())
n_ambar = int((df["estado"] == "ambar").sum())
n_rojo = int((df["estado"] == "rojo").sum())
avance_global = float(df["avance"].mean())
plan_global = float(df["avance_plan"].mean())

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Avance global del CMI", f"{avance_global:.1f} %",
          f"{avance_global - plan_global:+.1f} pp vs. plan")
c2.metric("Objetivos en meta", n_verde, f"de {len(df)} objetivos", delta_color="off")
c3.metric("En riesgo", n_ambar, "requieren seguimiento", delta_color="off")
c4.metric("Fuera de meta", n_rojo, "requieren acción", delta_color="off")
presupuesto_total = float(df["presupuesto"].sum())
c5.metric("Presupuesto del plan", C.fmt_usd(presupuesto_total),
          f"POA año 1: {C.fmt_usd(D.PRESUPUESTO_POA)}", delta_color="off")

st.divider()

# --- filtro por perspectiva --------------------------------------------------
opciones = ["Todas"] + [p["nombre"] for p in D.PERSPECTIVAS]
sel = st.radio("Perspectiva", opciones, horizontal=True, label_visibility="collapsed")
vista = df if sel == "Todas" else df[df["perspectiva"] == sel]

# --- tarjetas de KPI ---------------------------------------------------------
filas = [vista.iloc[i:i + 4] for i in range(0, len(vista), 4)]
for fila in filas:
    cols = st.columns(len(fila), gap="small")
    for col, (_, r) in zip(cols, fila.iterrows()):
        color_estado = C.ESTADO[r["estado"]]
        ancho = min(float(r["avance"]), 100.0)
        with col:
            st.markdown(
                f'<div class="bloque-cmi">'
                f'{C.etiqueta_perspectiva(r["perspectiva"], r["color"])}'
                f'<div class="kpi-titulo" style="margin-top:.55rem">{r["kpi"]}</div>'
                f'<div class="kpi-valor" style="color:{color_estado}">'
                f'{C.fmt(float(r["valor_actual"]), r["unidad"])}</div>'
                f'<div class="kpi-sub">Meta {r["meta"]:g} {r["unidad"]} · '
                f'base {r["linea_base"]:g}</div>'
                f'<div class="barra-fondo"><div class="barra-valor" '
                f'style="width:{ancho}%;background:{color_estado}"></div></div>'
                f'<div class="kpi-sub"><b>{r["avance"]:.0f} %</b> de avance · '
                f'plan a la fecha {r["avance_plan"]:.0f} %</div>'
                f'<div style="margin-top:.6rem">{C.chip_estado(r["estado"])}</div>'
                f'</div>',
                unsafe_allow_html=True)
            st.plotly_chart(C.grafico_tendencia(r["id"], alto=190),
                            use_container_width=True,
                            key=f"tend_{r['id']}")

st.divider()

# --- avance comparado y presupuesto -----------------------------------------
izq, der = st.columns([1.45, 1])

with izq:
    C.encabezado("Avance por objetivo frente al plan",
                 "La marca vertical indica el avance que correspondería a la fecha de corte.")
    st.plotly_chart(C.grafico_avance(vista), use_container_width=True)

with der:
    C.encabezado("Presupuesto referencial por perspectiva",
                 f"Total del plan estratégico: {C.fmt_usd(presupuesto_total)}")
    pres = (df.groupby(["perspectiva", "color"], as_index=False)["presupuesto"].sum()
              .sort_values("presupuesto", ascending=False))
    st.plotly_chart(C.dona_presupuesto(pres), use_container_width=True)

# --- tabla resumen -----------------------------------------------------------
C.encabezado("Resumen de indicadores")
tabla = vista[["id", "perspectiva", "tema_critico", "kpi", "linea_base",
               "valor_actual", "meta", "unidad", "avance", "avance_plan",
               "estado_etiqueta", "presupuesto"]].copy()
tabla.columns = ["ID", "Perspectiva", "Tema crítico", "Indicador", "Línea base",
                 "Actual", "Meta", "Unidad", "Avance %", "Plan %", "Estado", "Presupuesto"]
st.dataframe(
    tabla, use_container_width=True, hide_index=True,
    column_config={
        "Avance %": st.column_config.ProgressColumn(
            "Avance %", format="%.0f %%", min_value=0, max_value=100),
        "Presupuesto": st.column_config.NumberColumn("Presupuesto", format="$ %.2f"),
        "Línea base": st.column_config.NumberColumn(format="%.2f"),
        "Actual": st.column_config.NumberColumn(format="%.2f"),
        "Meta": st.column_config.NumberColumn(format="%.2f"),
        "Plan %": st.column_config.NumberColumn(format="%.0f %%"),
    })

st.download_button(
    "Descargar resumen en CSV",
    tabla.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"cmi_tecnocyclo_{ultimo_periodo}.csv",
    mime="text/csv")

# --- alertas -----------------------------------------------------------------
riesgo = df[df["estado"] != "verde"].sort_values("ratio")
if not riesgo.empty:
    C.encabezado("Objetivos que requieren atención")
    for _, r in riesgo.iterrows():
        brecha = float(r["avance_plan"]) - float(r["avance"])
        with st.expander(f"{r['id']} · {r['kpi']} — {r['estado_etiqueta']} "
                         f"({brecha:.0f} pp por debajo del plan)"):
            st.markdown(f"**Objetivo estratégico.** {r['objetivo']}")
            st.markdown(f"**Estrategia integral de valor.** {r['estrategia']}")
            st.markdown(f"**Responsable primario.** {r['responsable_primario']}")
            st.markdown(f"**Acción del POA vinculada.** "
                        + next((a["accion"] for a in D.POA if a["objetivo"] == r["id"]), "—"))

C.pie_pagina()
