# ============================================================================
# PLANIFICACIÓN A CORTO PLAZO - objetivos anuales y Plan Operativo Anual
# (Tablas 12 y 13 de la tesis)
# ============================================================================

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as C
import datos_cmi as D

C.aplicar_estilo()

st.markdown("## Planificación a corto plazo")
st.caption("Objetivos anuales derivados de los objetivos estratégicos y Plan Operativo "
           "Anual con acciones, cronograma, recursos, responsables y presupuesto.")

df = C.cargar_objetivos()

c1, c2, c3 = st.columns(3)
c1.metric("Acciones del POA", len(D.POA))
c2.metric("Presupuesto del POA", C.fmt_usd(D.PRESUPUESTO_POA),
          f"{D.PRESUPUESTO_POA / D.PRESUPUESTO_PLAN * 100:.1f} % del plan a 5 años",
          delta_color="off")
c3.metric("Objetivos cubiertos", f"{len({a['objetivo'] for a in D.POA})} de {len(D.TABLERO)}")

st.divider()

C.encabezado("Del objetivo estratégico al objetivo anual",
             "Cada objetivo de largo plazo se traduce en una meta verificable dentro del año.")

puente = pd.DataFrame([{
    "ID": o.id,
    "Perspectiva": D.PERSP_POR_ID[o.perspectiva]["nombre"],
    "Objetivo estratégico (3-5 años)": o.objetivo,
    "Objetivo a corto plazo (1 año)": o.objetivo_corto_plazo,
} for o in D.TABLERO])
st.dataframe(puente, use_container_width=True, hide_index=True)

notas = [o for o in D.TABLERO if "Discrepancia" in o.nota]
if notas:
    st.warning(
        "**Inconsistencias detectadas en la tesis** (se conserva el valor del tablero de control):\n\n"
        + "\n".join(f"- **{o.id}** — {o.nota}" for o in notas))

st.divider()

C.encabezado("Cronograma mensual del Plan Operativo Anual",
             "Los meses de ejecución se derivan del alcance de cada acción y del "
             "objetivo anual que atiende.")

filas = []
for a in D.POA:
    obj = D.OBJ_POR_ID[a["objetivo"]]
    persp = D.PERSP_POR_ID[obj.perspectiva]
    corto = a["accion"] if len(a["accion"]) <= 62 else a["accion"][:59] + "…"
    filas.append(dict(
        etiqueta=f"{a['id']} · {obj.tema_critico}",
        inicio=a["mes_inicio"], fin=a["mes_fin"],
        color=persp["color"],
        detalle=f"{corto}<br>Presupuesto: $ {a['presupuesto']:,.2f}"))
st.plotly_chart(C.gantt(filas, alto=330, titulo_x="Mes"), use_container_width=True)

izq, der = st.columns([1.3, 1])

with izq:
    C.encabezado("Acciones del POA")
    poa = pd.DataFrame([{
        "ID": a["id"],
        "Objetivo": a["objetivo"],
        "Acción": a["accion"],
        "Meses": f"{a['mes_inicio']}–{a['mes_fin']}",
        "Recursos de personal": a["personal"],
        "Recursos físicos": a["fisicos"],
        "Presupuesto": a["presupuesto"],
        "Responsable primario": a["primario"],
        "De apoyo": a["apoyo"],
        "Evidencia": a["evidencia"],
    } for a in D.POA])
    st.dataframe(poa, use_container_width=True, hide_index=True,
                 column_config={"Presupuesto": st.column_config.NumberColumn(format="$ %.2f")})
    st.download_button("Descargar el POA en CSV",
                       poa.to_csv(index=False).encode("utf-8-sig"),
                       file_name="poa_tecnocyclo.csv", mime="text/csv")

with der:
    C.encabezado("Presupuesto del POA por acción")
    d = pd.DataFrame(D.POA).sort_values("presupuesto")
    colores = [D.PERSP_POR_ID[D.OBJ_POR_ID[o].perspectiva]["color"] for o in d["objetivo"]]
    fig = go.Figure(go.Bar(
        y=d["id"] + " · " + d["objetivo"], x=d["presupuesto"], orientation="h",
        marker=dict(color=colores, line=dict(color=C.SUPERFICIE, width=2)),
        text=[f"$ {v:,.0f}" for v in d["presupuesto"]], textposition="outside",
        textfont=dict(size=11, color=C.TINTA),
        customdata=d["accion"],
        hovertemplate="<b>%{y}</b><br>%{customdata}<br>$ %{x:,.2f}<extra></extra>"))
    fig.update_layout(xaxis_title="USD")
    fig.update_xaxes(range=[0, float(d["presupuesto"].max()) * 1.25])
    st.plotly_chart(C._layout(fig, 330), use_container_width=True)

C.pie_pagina()
