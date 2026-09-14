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
        color = r["color"]
        with st.container(border=True):
            enc, est = st.columns([4, 1])
            with enc:
                st.markdown(
                    f'{C.etiqueta_perspectiva(r["perspectiva"], color)} '
                    f'&nbsp;<b>{r["id"]} · {r["tema_critico"]}</b>',
                    unsafe_allow_html=True)
            with est:
                st.markdown(
                    f'<div style="text-align:right">{C.chip_estado(r["estado"])}</div>',
                    unsafe_allow_html=True)

            a, b = st.columns([1.25, 1])
            with a:
                st.markdown(f'<div class="cita" style="border-color:{color}">'
                            f'{r["objetivo"]}</div>', unsafe_allow_html=True)
                st.markdown(f"**Asunto crítico.** {r['asunto_critico']}")
                st.markdown(f"**Estrategia integral de valor.** {r['estrategia']}")
                st.markdown(
                    f"**Indicador clave de desempeño.** {r['kpi']} &nbsp;·&nbsp; "
                    f"**Presupuesto referencial.** {C.fmt_usd(float(r['presupuesto']))}")
                if r["nota"]:
                    st.markdown(f'<div class="nota">{r["nota"]}</div>',
                                unsafe_allow_html=True)
            with b:
                m1, m2, m3 = st.columns(3)
                m1.metric("Actual", C.fmt(float(r["valor_actual"]), r["unidad"]))
                m2.metric("Meta", f"{r['meta']:g} {r['unidad']}")
                m3.metric("Avance", f"{r['avance']:.0f} %",
                          f"{r['avance'] - r['avance_plan']:+.0f} pp vs. plan")
                st.plotly_chart(C.grafico_tendencia(r["id"], alto=210),
                                use_container_width=True, key=f"tab_{r['id']}")

# ---------------------------------------------------------------------------
with tab2:
    C.encabezado(
        "Cronograma trimestral de las estrategias integrales de valor",
        "Horizonte de 20 trimestres (5 años). La duración de cada barra corresponde al "
        "horizonte declarado del objetivo que la estrategia sostiene.")

    filas = []
    for _, r in df.iterrows():
        texto = r["estrategia"] if len(r["estrategia"]) <= 70 else r["estrategia"][:67] + "…"
        filas.append(dict(
            etiqueta=f"{r['id']} · {r['tema_critico']}",
            inicio=int(r["trimestre_inicio"]), fin=int(r["trimestre_fin"]),
            color=r["color"], detalle=texto))
    st.plotly_chart(C.gantt(filas, alto=330, titulo_x="Trimestre"),
                    use_container_width=True)

    C.encabezado("Matriz del plan estratégico")
    plan = pd.DataFrame([{
        "ID": r["id"],
        "Estrategia integral de valor": r["estrategia"],
        "Recursos de personal": r["recursos_personal"],
        "Recursos físicos": r["recursos_fisicos"],
        "Presupuesto": float(r["presupuesto"]),
        "Responsable primario": r["responsable_primario"],
        "De apoyo": r["responsable_apoyo"],
        "Objetivo estratégico": r["objetivo"],
        "Evidencia": r["evidencia"],
    } for _, r in df.iterrows()])
    st.dataframe(plan, use_container_width=True, hide_index=True,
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
        st.plotly_chart(C.dona_presupuesto(pres, alto=330), use_container_width=True)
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
        st.plotly_chart(C._layout(fig, 330), use_container_width=True)

    total = float(df["presupuesto"].sum())
    mayor = df.loc[df["presupuesto"].idxmax()]
    c1, c2, c3 = st.columns(3)
    c1.metric("Plan estratégico (5 años)", C.fmt_usd(total))
    c2.metric("Plan operativo anual (año 1)", C.fmt_usd(D.PRESUPUESTO_POA))
    c3.metric("Mayor asignación", f"{mayor['id']} · {mayor['tema_critico']}",
              C.fmt_usd(float(mayor["presupuesto"])), delta_color="off")
    if total:
        st.markdown(
            f'<div class="nota">El {float(mayor["presupuesto"])/total*100:.1f} % del presupuesto '
            f'del plan se concentra en {mayor["tema_critico"].lower()}, coherente con la calidad '
            f'como fuerza impulsora de la estrategia empresarial.</div>',
            unsafe_allow_html=True)

C.pie_pagina()
