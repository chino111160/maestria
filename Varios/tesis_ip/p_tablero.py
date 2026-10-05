# ============================================================================
# TABLERO DE CONTROL Y PLAN ESTRATÉGICO (Tablas 10 y 11 de la tesis)
# ============================================================================

import pandas as pd
import streamlit as st

import comun as C
import datos_cmi as D

C.aplicar_estilo()

st.markdown("## Tablero de control y plan estratégico")
st.caption("Tabla 10 (tablero de control) y Tabla 11 (plan estratégico) de la tesis, "
           "con el estado de cumplimiento incorporado.")

df = C.cargar_objetivos()

tab1, tab2, tab3 = st.tabs(["Tablero de control", "Plan estratégico", "Presupuesto"])

# ---------------------------------------------------------------------------
with tab1:
    filtro = st.multiselect(
        "Filtrar por perspectiva", [p["nombre"] for p in D.PERSPECTIVAS],
        default=[p["nombre"] for p in D.PERSPECTIVAS])
    vista = df[df["perspectiva"].isin(filtro)]

    for _, r in vista.iterrows():
        obj = D.OBJ_POR_ID[r["id"]]
        color = r["color"]
        with st.container(border=True):
            enc, est = st.columns([4, 1])
            with enc:
                st.markdown(
                    f'{C.etiqueta_perspectiva(r["perspectiva"], color)} '
                    f'&nbsp;<b>{r["id"]} · {obj.tema_critico}</b>',
                    unsafe_allow_html=True)
            with est:
                st.markdown(
                    f'<div style="text-align:right">{C.chip_estado(r["estado"])}</div>',
                    unsafe_allow_html=True)

            a, b = st.columns([1.25, 1])
            with a:
                st.markdown(f'<div class="cita" style="border-color:{color}">'
                            f'{obj.objetivo}</div>', unsafe_allow_html=True)
                st.markdown(f"**Asunto crítico.** {obj.asunto_critico}")
                st.markdown(f"**Estrategia integral de valor.** {obj.estrategia}")
                st.markdown(
                    f"**Indicador clave de desempeño.** {obj.kpi} &nbsp;·&nbsp; "
                    f"**Presupuesto referencial.** {C.fmt_usd(obj.presupuesto)}")
                if obj.nota:
                    st.markdown(f'<div class="nota">{obj.nota}</div>',
                                unsafe_allow_html=True)
            with b:
                m1, m2, m3 = st.columns(3)
                m1.metric("Actual", C.fmt(float(r["valor_actual"]), obj.unidad))
                m2.metric("Meta", f"{obj.meta:g} {obj.unidad}")
                m3.metric("Avance", f"{r['avance']:.0f} %",
                          f"{r['avance'] - r['avance_plan']:+.0f} pp vs. plan")
                st.plotly_chart(C.grafico_tendencia(r["id"], alto=210),
                                width="stretch", key=f"tab_{r['id']}")

# ---------------------------------------------------------------------------
with tab2:
    C.encabezado(
        "Cronograma trimestral de las estrategias integrales de valor",
        "Horizonte de 20 trimestres (5 años). La duración de cada barra corresponde al "
        "horizonte declarado del objetivo que la estrategia sostiene.")

    filas = []
    for obj in D.TABLERO:
        persp = D.PERSP_POR_ID[obj.perspectiva]
        texto = obj.estrategia if len(obj.estrategia) <= 70 else obj.estrategia[:67] + "…"
        filas.append(dict(
            etiqueta=f"{obj.id} · {obj.tema_critico}",
            inicio=obj.trimestre_inicio, fin=obj.trimestre_fin,
            color=persp["color"], detalle=texto))
    st.plotly_chart(C.gantt(filas, alto=330, titulo_x="Trimestre"),
                    width="stretch")

    C.encabezado("Matriz del plan estratégico")
    plan = pd.DataFrame([{
        "ID": o.id,
        "Estrategia integral de valor": o.estrategia,
        "Recursos de personal": o.recursos_personal,
        "Recursos físicos": o.recursos_fisicos,
        "Presupuesto": o.presupuesto,
        "Responsable primario": o.responsable_primario,
        "De apoyo": o.responsable_apoyo,
        "Objetivo estratégico": o.objetivo,
        "Evidencia": o.evidencia,
    } for o in D.TABLERO])
    st.dataframe(plan, width="stretch", hide_index=True,
                 column_config={"Presupuesto": st.column_config.NumberColumn(format="$ %.2f")})
    st.download_button("Descargar el plan estratégico en CSV",
                       plan.to_csv(index=False).encode("utf-8-sig"),
                       file_name="plan_estrategico_tecnocyclo.csv", mime="text/csv")

# ---------------------------------------------------------------------------
with tab3:
    a, b = st.columns([1, 1.3])
    with a:
        C.encabezado("Distribución por perspectiva")
        pres = (df.groupby(["perspectiva", "color"], as_index=False)["presupuesto"].sum()
                  .sort_values("presupuesto", ascending=False))
        st.plotly_chart(C.dona_presupuesto(pres, alto=330), width="stretch")
    with b:
        C.encabezado("Presupuesto por objetivo estratégico")
        pb = df[["id", "tema_critico", "presupuesto", "color"]].sort_values("presupuesto")
        import plotly.graph_objects as go
        fig = go.Figure(go.Bar(
            y=pb["id"] + " · " + pb["tema_critico"], x=pb["presupuesto"], orientation="h",
            marker=dict(color=pb["color"], line=dict(color=C.SUPERFICIE, width=2)),
            text=[f"$ {v:,.0f}" for v in pb["presupuesto"]], textposition="outside",
            textfont=dict(size=11, color=C.TINTA),
            hovertemplate="<b>%{y}</b><br>$ %{x:,.2f}<extra></extra>"))
        fig.update_layout(xaxis_title="USD")
        fig.update_xaxes(range=[0, float(pb["presupuesto"].max()) * 1.22])
        st.plotly_chart(C._layout(fig, 330), width="stretch")

    c1, c2, c3 = st.columns(3)
    c1.metric("Plan estratégico (5 años)", C.fmt_usd(D.PRESUPUESTO_PLAN))
    c2.metric("Plan operativo anual (año 1)", C.fmt_usd(D.PRESUPUESTO_POA))
    c3.metric("Mayor asignación", "OE4 · Calidad", C.fmt_usd(15000), delta_color="off")
    st.markdown(
        '<div class="nota">El 34,7 % del presupuesto del plan se concentra en el objetivo '
        'de calidad (producto no conforme), coherente con la calidad como fuerza impulsora '
        'de la estrategia empresarial.</div>', unsafe_allow_html=True)

C.pie_pagina()
