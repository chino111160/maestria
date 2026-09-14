# ============================================================================
# MAPA ESTRATÉGICO - relaciones causa-efecto entre las cuatro perspectivas
# ============================================================================

import plotly.graph_objects as go
import streamlit as st

import comun as C
import datos_cmi as D

C.aplicar_estilo()

st.markdown("## Mapa estratégico")
st.caption("Ilustración 6 de la tesis · las flechas leen de abajo hacia arriba: "
           "el aprendizaje habilita los procesos, los procesos sostienen al cliente "
           "y el cliente genera el resultado financiero.")

df = C.cargar_objetivos()
estados = dict(zip(df["id"], df["estado"]))
avances = dict(zip(df["id"], df["avance"]))
valores = dict(zip(df["id"], df["valor_actual"]))
filas = {r["id"]: r for _, r in df.iterrows()}

colorear = st.toggle("Colorear por estado de cumplimiento", value=True,
                     help="Apagado: cada objetivo toma el color de su perspectiva.")

# --- posiciones -------------------------------------------------------------
POS = {
    "OE1": (0.50, 3.5),
    "OE2": (0.27, 2.5), "OE3": (0.73, 2.5),
    "OE4": (0.18, 1.5), "OE5": (0.50, 1.5), "OE6": (0.82, 1.5),
    "OE7": (0.50, 0.5),
}
ANCHO, ALTO = 0.28, 0.46
NIVEL_Y = {4: 3.5, 3: 2.5, 2: 1.5, 1: 0.5}

fig = go.Figure()
shapes, anotaciones = [], []

# bandas de perspectiva
for p in D.PERSPECTIVAS:
    y = NIVEL_Y[p["nivel"]]
    shapes.append(dict(type="rect", xref="x", yref="y",
                       x0=-0.13, x1=1.0, y0=y - 0.5, y1=y + 0.5,
                       fillcolor=p["color"] + "12", line=dict(width=0), layer="below"))
    shapes.append(dict(type="line", xref="x", yref="y",
                       x0=-0.13, x1=1.0, y0=y - 0.5, y1=y - 0.5,
                       line=dict(color="#e1e0d9", width=1), layer="below"))
    anotaciones.append(dict(x=-0.125, y=y, xanchor="left", yanchor="middle",
                            text=f"<b>{p['nombre'].upper()}</b>", showarrow=False,
                            textangle=-90, font=dict(size=10.5, color=p["color"])))

# flechas causa-efecto
for origen, destino in D.RELACIONES:
    x0, y0 = POS[origen]
    x1, y1 = POS[destino]
    anotaciones.append(dict(
        x=x1, y=y1 - ALTO / 2 - 0.015, ax=x0, ay=y0 + ALTO / 2 + 0.015,
        xref="x", yref="y", axref="x", ayref="y",
        showarrow=True, arrowhead=2, arrowsize=1.1, arrowwidth=1.6,
        arrowcolor="#a9a7a0", text="", standoff=2))

# tarjetas de objetivo
for obj in D.TABLERO:
    x, y = POS[obj.id]
    persp = D.PERSP_POR_ID[obj.perspectiva]
    color = C.ESTADO[estados.get(obj.id, "ambar")] if colorear else persp["color"]
    shapes.append(dict(type="rect", xref="x", yref="y",
                       x0=x - ANCHO / 2, x1=x + ANCHO / 2,
                       y0=y - ALTO / 2, y1=y + ALTO / 2,
                       fillcolor="#ffffff", line=dict(color=color, width=2.2),
                       layer="above"))
    shapes.append(dict(type="rect", xref="x", yref="y",
                       x0=x - ANCHO / 2, x1=x - ANCHO / 2 + 0.011,
                       y0=y - ALTO / 2, y1=y + ALTO / 2,
                       fillcolor=color, line=dict(width=0), layer="above"))

    texto = filas[obj.id]["objetivo"] if obj.id in filas else obj.objetivo
    if len(texto) > 108:
        texto = texto[:105].rsplit(" ", 1)[0] + "…"
    # salto de línea cada ~34 caracteres
    palabras, lineas, actual = texto.split(), [], ""
    for w in palabras:
        if len(actual) + len(w) + 1 > 34:
            lineas.append(actual)
            actual = w
        else:
            actual = f"{actual} {w}".strip()
    lineas.append(actual)

    anotaciones.append(dict(
        x=x, y=y + 0.035, xanchor="center", yanchor="middle", showarrow=False,
        text=f"<b>{obj.id}</b> · " + "<br>".join(lineas),
        font=dict(size=10, color=C.TINTA), align="center"))
    anotaciones.append(dict(
        x=x, y=y - ALTO / 2 + 0.055, xanchor="center", yanchor="middle", showarrow=False,
        text=f"<span style='color:{color}'><b>{avances.get(obj.id, 0):.0f} %</b></span>"
             f" <span style='color:{C.TINTA_MUTE}'>de avance</span>",
        font=dict(size=10)))

# puntos invisibles para el hover
fig.add_trace(go.Scatter(
    x=[POS[o.id][0] for o in D.TABLERO], y=[POS[o.id][1] for o in D.TABLERO],
    mode="markers", marker=dict(size=1, opacity=0), showlegend=False,
    hovertext=[f"<b>{o.id} · {filas[o.id]['kpi']}</b><br>{filas[o.id]['objetivo']}<br>"
               f"Valor actual: {valores.get(o.id, 0):.2f} {filas[o.id]['unidad']}<br>"
               f"Meta: {filas[o.id]['meta']:g} {filas[o.id]['unidad']} · "
               f"Avance: {avances.get(o.id, 0):.0f} %"
               for o in D.TABLERO],
    hovertemplate="%{hovertext}<extra></extra>"))

fig.update_layout(
    shapes=shapes, annotations=anotaciones, height=690,
    margin=dict(t=10, b=10, l=10, r=10),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
    xaxis=dict(visible=False, range=[-0.15, 1.02], fixedrange=True),
    yaxis=dict(visible=False, range=[-0.05, 4.05], fixedrange=True),
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("#### Lectura de las perspectivas")
cols = st.columns(4)
for col, p in zip(cols, D.PERSPECTIVAS):
    objs = [o for o in D.TABLERO if o.perspectiva == p["id"]]
    with col:
        st.markdown(
            f'<div class="bloque-cmi">'
            f'{C.etiqueta_perspectiva(p["nombre"], p["color"])}'
            f'<div class="kpi-sub" style="margin-top:.6rem">{p["definicion"]}</div>'
            f'<div class="nota">{len(objs)} objetivo(s): '
            f'{", ".join(o.id for o in objs)}</div></div>',
            unsafe_allow_html=True)

C.pie_pagina()
