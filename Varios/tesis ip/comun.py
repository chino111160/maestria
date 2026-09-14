# ============================================================================
# UTILIDADES COMPARTIDAS - CMI TECNOCYCLO S.A.
# Conexión a la BD, carga de datos, paleta y componentes visuales reutilizables
# ============================================================================

from __future__ import annotations

import os
import sqlite3

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import datos_cmi as D

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BD_FILE = os.path.join(BASE_DIR, "cmi.db")

# --- paleta (validada para daltonismo) --------------------------------------
TINTA = "#0b0b0b"
TINTA_2 = "#52514e"
TINTA_MUTE = "#898781"
GRID = "#e1e0d9"
SUPERFICIE = "#fcfcfb"
ESTADO = {"verde": "#0ca30c", "ambar": "#fab219", "rojo": "#d03b3b"}


# ---------------------------------------------------------------------------
# DATOS
# ---------------------------------------------------------------------------

@st.cache_resource
def conectar():
    if not os.path.exists(BD_FILE):
        import crear_bd_cmi
        crear_bd_cmi.crear()
    conn = sqlite3.connect(BD_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@st.cache_data(ttl=10)
def q(sql: str, params: tuple = ()) -> pd.DataFrame:
    try:
        return pd.read_sql_query(sql, conectar(), params=params)
    except Exception as exc:                                  # pragma: no cover
        st.error(f"Error en la consulta: {exc}")
        return pd.DataFrame()


@st.cache_data(ttl=10)
def cargar_objetivos() -> pd.DataFrame:
    """Objetivos + última medición + evaluación (avance, ratio, semáforo).

    Todos los parámetros del cálculo — tipo, línea base, meta y horizonte — se
    leen de cmi.db, no del código: editarlos en la página de diagnóstico y
    parámetros recalcula el tablero completo.
    """
    df = q("""
        SELECT o.*, p.nombre AS perspectiva, p.nivel, p.color,
               u.valor AS valor_actual, u.periodo, u.mes
        FROM objetivos o
        JOIN perspectivas p        ON p.id = o.perspectiva_id
        LEFT JOIN vw_ultima_medicion u ON u.objetivo_id = o.id
        ORDER BY p.nivel DESC, o.id
    """)
    if df.empty:
        return df

    evals = []
    for _, r in df.iterrows():
        valor = r["valor_actual"] if pd.notna(r["valor_actual"]) else r["linea_base"]
        mes = int(r["mes"]) if pd.notna(r["mes"]) else 1
        evals.append(D.evaluar_v(r["tipo"], float(r["linea_base"]), float(r["meta"]),
                                 int(r["meses_horizonte"]), float(valor), mes))
    ev = pd.DataFrame(evals, index=df.index)
    cols = ["esperado", "avance", "avance_plan", "ratio", "estado", "estado_etiqueta"]
    return pd.concat([df, ev[cols]], axis=1)


@st.cache_data(ttl=10)
def parametros(objetivo_id: str) -> dict:
    """Parámetros vigentes de un objetivo, tal como están guardados en la base."""
    df = q("SELECT * FROM objetivos WHERE id = ?", (objetivo_id,))
    return {} if df.empty else df.iloc[0].to_dict()


@st.cache_data(ttl=10)
def cargar_mediciones(objetivo_id: str | None = None) -> pd.DataFrame:
    if objetivo_id:
        return q("SELECT * FROM mediciones WHERE objetivo_id = ? ORDER BY mes", (objetivo_id,))
    return q("SELECT * FROM mediciones ORDER BY objetivo_id, mes")


def limpiar_cache():
    q.clear()
    cargar_objetivos.clear()
    cargar_mediciones.clear()
    parametros.clear()


# ---------------------------------------------------------------------------
# ESTILO
# ---------------------------------------------------------------------------

CSS = """
<style>
  .bloque-cmi {border:1px solid rgba(11,11,11,.12); border-radius:12px;
               padding:16px 18px; background:rgba(255,255,255,.55); height:100%;}
  .chip {display:inline-flex; align-items:center; gap:6px; font-size:.74rem;
         font-weight:600; padding:3px 10px; border-radius:999px; letter-spacing:.01em;}
  .etq-persp {display:inline-block; font-size:.68rem; font-weight:700;
              text-transform:uppercase; letter-spacing:.06em; padding:2px 8px;
              border-radius:5px; color:#fff;}
  .kpi-valor {font-size:2.05rem; font-weight:650; line-height:1.05; margin:.35rem 0 .1rem;}
  .kpi-sub {font-size:.78rem; color:#52514e; line-height:1.35;}
  .kpi-titulo {font-size:.9rem; font-weight:600; line-height:1.3; min-height:2.6em;}
  .barra-fondo {height:7px; border-radius:4px; background:rgba(11,11,11,.09); margin:.55rem 0 .3rem;}
  .barra-valor {height:7px; border-radius:4px;}
  .nota {font-size:.76rem; color:#898781; border-left:3px solid #e1e0d9;
         padding-left:10px; margin-top:.5rem;}
  .cita {font-size:.86rem; color:#52514e; border-left:3px solid #2a78d6;
         padding:2px 0 2px 14px; margin:.4rem 0;}
  div[data-testid="stMetricValue"] {font-size:1.6rem;}
</style>
"""


def aplicar_estilo():
    st.markdown(CSS, unsafe_allow_html=True)


def encabezado(titulo: str, subtitulo: str = ""):
    st.markdown(f"### {titulo}")
    if subtitulo:
        st.caption(subtitulo)


def chip_estado(estado: str) -> str:
    color = ESTADO[estado]
    etiqueta = D.ESTADOS[estado]["etiqueta"]
    icono = D.ESTADOS[estado]["icono"]
    return (f'<span class="chip" style="background:{color}1f;color:{color};'
            f'border:1px solid {color}55;">{icono} {etiqueta}</span>')


def etiqueta_perspectiva(nombre: str, color: str) -> str:
    return f'<span class="etq-persp" style="background:{color}">{nombre}</span>'


def fmt(valor: float, unidad: str) -> str:
    if unidad.startswith("%") or unidad == "%":
        return f"{valor:,.2f} %".replace(",", " ")
    return f"{valor:,.2f}"


def fmt_usd(valor: float) -> str:
    return f"$ {valor:,.2f}"


# ---------------------------------------------------------------------------
# GRÁFICOS
# ---------------------------------------------------------------------------

def _layout(fig: go.Figure, alto: int = 300, leyenda: bool = False) -> go.Figure:
    fig.update_layout(
        height=alto,
        margin=dict(t=28, b=32, l=8, r=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif",
                  size=12, color=TINTA_2),
        hoverlabel=dict(font_size=12),
        showlegend=leyenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor="#c3c2b7", tickfont=dict(color=TINTA_MUTE))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="rgba(0,0,0,0)",
                     tickfont=dict(color=TINTA_MUTE))
    return fig


def grafico_tendencia(obj_id: str, alto: int = 300) -> go.Figure:
    """Serie mensual del KPI con la trayectoria planificada y la meta."""
    p = parametros(obj_id)
    if not p:
        return _layout(go.Figure(), alto)
    med = cargar_mediciones(obj_id)
    color = D.PERSP_POR_ID[p["perspectiva_id"]]["color"]
    meta, base = float(p["meta"]), float(p["linea_base"])
    horizonte, unidad = int(p["meses_horizonte"]), p["unidad"]

    fig = go.Figure()

    if p["tipo"] == "limite":
        fig.add_hline(y=meta, line=dict(color=ESTADO["rojo"], width=2, dash="dash"),
                      annotation_text=f"Límite {meta:g} {unidad}",
                      annotation_position="top left",
                      annotation_font=dict(color=ESTADO["rojo"], size=11))
    else:
        plan = [D.meta_esperada_v(p["tipo"], base, meta, horizonte, int(m)) for m in med["mes"]]
        fig.add_trace(go.Scatter(
            x=med["periodo"], y=plan, name="Trayectoria planificada",
            mode="lines", line=dict(color=TINTA_MUTE, width=2, dash="dot"),
            hovertemplate="Plan %{x}: %{y:.2f}<extra></extra>"))
        fig.add_hline(y=meta, line=dict(color=TINTA_MUTE, width=1),
                      annotation_text=f"Meta {meta:g} {unidad}",
                      annotation_position="top left",
                      annotation_font=dict(color=TINTA_2, size=11))

    fig.add_trace(go.Scatter(
        x=med["periodo"], y=med["valor"], name=p["kpi"],
        mode="lines", line=dict(color=color, width=2.5),
        hovertemplate="%{x}: <b>%{y:.2f}</b><extra></extra>"))

    if not med.empty:
        fig.add_trace(go.Scatter(
            x=[med["periodo"].iloc[-1]], y=[med["valor"].iloc[-1]],
            mode="markers+text", showlegend=False,
            marker=dict(color=color, size=9, line=dict(color=SUPERFICIE, width=2)),
            text=[f" {med['valor'].iloc[-1]:.2f}"], textposition="middle right",
            textfont=dict(color=TINTA, size=12),
            hovertemplate="Último %{x}: <b>%{y:.2f}</b><extra></extra>"))

    fig.update_layout(hovermode="x unified")
    return _layout(fig, alto, leyenda=(p["tipo"] != "limite"))


def grafico_avance(df: pd.DataFrame, alto: int = 330) -> go.Figure:
    """Barras horizontales: avance real frente al avance planificado a la fecha."""
    d = df.sort_values("avance")
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=d["id"], x=[100] * len(d), orientation="h", name="Meta",
        marker=dict(color="rgba(11,11,11,.07)"), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Bar(
        y=d["id"], x=d["avance"], orientation="h", name="Avance real",
        marker=dict(color=[ESTADO[e] for e in d["estado"]],
                    line=dict(color=SUPERFICIE, width=2)),
        text=[f"{v:.0f} %" for v in d["avance"]], textposition="outside",
        textfont=dict(color=TINTA, size=11), showlegend=False,
        customdata=d[["kpi", "estado_etiqueta"]],
        hovertemplate="<b>%{y}</b> · %{customdata[0]}<br>Avance %{x:.1f} %"
                      "<br>%{customdata[1]}<extra></extra>"))
    fig.add_trace(go.Scatter(
        y=d["id"], x=d["avance_plan"],
        mode="markers", name="Avance planificado a la fecha",
        marker=dict(symbol="line-ns", size=16, line=dict(color=TINTA_2, width=2)),
        hovertemplate="Planificado a la fecha: %{x:.1f} %<extra></extra>"))
    fig.update_layout(barmode="overlay", xaxis_title="% de avance hacia la meta")
    fig.update_xaxes(range=[0, 118])
    return _layout(fig, alto, leyenda=True)


def gantt(filas: list[dict], alto: int, titulo_x: str) -> go.Figure:
    """Cronograma de barras (trimestral o mensual)."""
    fig = go.Figure()
    for f in filas:
        fig.add_trace(go.Bar(
            y=[f["etiqueta"]], x=[f["fin"] - f["inicio"] + 1], base=[f["inicio"] - 1],
            orientation="h", marker=dict(color=f["color"], line=dict(color=SUPERFICIE, width=2)),
            width=0.62, showlegend=False, hovertext=f.get("detalle", ""),
            hovertemplate=f"<b>{f['etiqueta']}</b><br>%{{hovertext}}"
                          f"<br>{titulo_x} {f['inicio']}–{f['fin']}<extra></extra>"))
    fig.update_layout(xaxis_title=titulo_x, bargap=0.35)
    fig.update_yaxes(autorange="reversed")
    return _layout(fig, alto)


def dona_presupuesto(df: pd.DataFrame, alto: int = 300) -> go.Figure:
    total = df["presupuesto"].sum()
    fig = go.Figure(go.Pie(
        labels=df["perspectiva"], values=df["presupuesto"], hole=0.62, sort=False,
        marker=dict(colors=df["color"], line=dict(color=SUPERFICIE, width=2)),
        texttemplate="%{percent:.0%}", textposition="outside",
        hovertemplate="<b>%{label}</b><br>$ %{value:,.2f}<br>%{percent}<extra></extra>"))
    fig.add_annotation(text=f"<b>$ {total:,.0f}</b><br><span style='font-size:11px'>total</span>",
                       showarrow=False, font=dict(size=17, color=TINTA))
    return _layout(fig, alto, leyenda=True)


def pie_pagina():
    st.divider()
    st.caption(
        "Cuadro de Mando Integral · Tecnocyclo S.A. — "
        f"Fuente del contenido estratégico: {D.FUENTE}"
    )
