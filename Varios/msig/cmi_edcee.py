# ============================================================================
# CUADRO DE MANDO INTEGRAL - EDCEE
# Las cuatro perspectivas del CMI calculadas en vivo sobre edcee.db
#
# Se ejecuta como página del centro de control:
#     streamlit run centro_control.py
# o de forma independiente:
#     streamlit run cmi_edcee.py
# ============================================================================

import sqlite3
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# CONFIGURACIÓN
# ---------------------------------------------------------------------------

try:
    st.set_page_config(page_title="CMI · EDCEE", page_icon=":material/donut_large:",
                       layout="wide", initial_sidebar_state="expanded")
except Exception:
    pass  # ya configurado por centro_control.py

BD_FILE = "edcee.db"
HOY = date.today()

# paleta de perspectivas, validada para deficiencias de visión del color
PERSPECTIVAS = {
    "financiera":  {"nombre": "Económica y financiera", "nivel": 4, "color": "#2a78d6"},
    "clientes":    {"nombre": "Clientes",               "nivel": 3, "color": "#b3417a"},
    "procesos":    {"nombre": "Procesos internos",      "nivel": 2, "color": "#008300"},
    "aprendizaje": {"nombre": "Aprendizaje y crecimiento", "nivel": 1, "color": "#a36b00"},
}

VERDE, AMBAR, ROJO = "#0ca30c", "#c98500", "#d03b3b"
TINTA, TINTA_2, MUTE, GRID = "#15181c", "#4e555d", "#878d94", "#e1e0d9"

# Metas por defecto. Son valores de gestión editables, NO límites regulatorios:
# la Regulación ARCERNNR 002/20 fija los límites de FMIK y TTIK según el nivel de
# voltaje y el tipo de zona, y deben tomarse de ahí para un caso real.
# P1 (SAIDI) y P2 (SAIFI) se expresan como meta MENSUAL: se multiplican por los meses de la ventana
# evaluada. Equivalen a la meta anterior (4,0 h y 2,0 int. acumulados) repartida en ~6 meses de datos.
METAS_DEFECTO = {
    "F1": 95.0, "F2": 10.0,
    "C1": 90.0, "C2": 5.0,
    "P1": 0.75, "P2": 0.25, "P3": 20.0, "P4": 100.0,
    "A1": 60.0, "A2": 3.0,
}

MESES_CALIBRACION = 24   # ciclo de calibración considerado vigente
PRORRATEA = {"P1", "P2"}  # metas mensuales: se escalan por los meses de la ventana


# ---------------------------------------------------------------------------
# BASE DE DATOS
# ---------------------------------------------------------------------------

@st.cache_resource
def conectar():
    conn = sqlite3.connect(BD_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@st.cache_data(ttl=30)
def q(sql, params=()):
    try:
        return pd.read_sql_query(sql, conectar(), params=params)
    except Exception as exc:
        st.error(f"Error en la consulta: {exc}", icon=":material/error:")
        return pd.DataFrame()


def escalar(sql, defecto=0.0, params=()):
    df = q(sql, params)
    if df.empty or pd.isna(df.iloc[0, 0]):
        return defecto
    return float(df.iloc[0, 0])


# ---------------------------------------------------------------------------
# INDICADORES — cada uno con su fórmula SQL a la vista
# ---------------------------------------------------------------------------

# Parámetros de cada consulta:
#   :desde, :hasta  ventana de evaluación [desde, hasta) sobre la fecha del evento de cada tabla
#   :ref            fecha de referencia (fin de la ventana, tope hoy) para los indicadores "a una fecha"
#   :dias_cal       ciclo de calibración en días
SQL = {
    "F1": """SELECT ROUND(100.0 * SUM(monto_pagado) / SUM(monto_facturado), 2)
             FROM facturas
             WHERE date(fecha) >= :desde AND date(fecha) < :hasta""",
    "F2": """SELECT ROUND(100.0 * SUM(CASE WHEN estado = 'Atrasada' THEN monto_facturado ELSE 0 END)
                          / SUM(monto_facturado), 2)
             FROM facturas
             WHERE date(fecha) >= :desde AND date(fecha) < :hasta""",
    "C1": """SELECT ROUND(100.0 * SUM(CASE WHEN estado = 'Cerrado' THEN 1 ELSE 0 END)
                          / COUNT(*), 2)
             FROM reclamos
             WHERE date(fecha_registro) >= :desde AND date(fecha_registro) < :hasta""",
    "C2": """SELECT ROUND(AVG(julianday(fecha_resolucion) - julianday(fecha_registro)), 2)
             FROM reclamos
             WHERE fecha_resolucion IS NOT NULL
               AND julianday(fecha_resolucion) >= julianday(fecha_registro)
               AND date(fecha_resolucion) >= :desde AND date(fecha_resolucion) < :hasta""",
    "P1": """SELECT ROUND(COALESCE(SUM(duracion_minutos * clientes_afectados), 0) / 60.0
                          / (SELECT SUM(usuarios_conectados) FROM empresas), 3)
             FROM incidentes
             WHERE date(fecha_inicio) >= :desde AND date(fecha_inicio) < :hasta""",
    "P2": """SELECT ROUND(COALESCE(SUM(clientes_afectados), 0) * 1.0
                          / (SELECT SUM(usuarios_conectados) FROM empresas), 3)
             FROM incidentes
             WHERE date(fecha_inicio) >= :desde AND date(fecha_inicio) < :hasta""",
    "P3": """SELECT ROUND(100.0 * SUM(CASE WHEN severidad = 'Crítica' THEN 1 ELSE 0 END)
                          / COUNT(*), 2)
             FROM incidentes
             WHERE date(fecha_inicio) >= :desde AND date(fecha_inicio) < :hasta""",
    "P4": """SELECT ROUND(100.0 * SUM(CASE WHEN julianday(:ref) - julianday(fecha_calibracion)
                                           <= :dias_cal THEN 1 ELSE 0 END) / COUNT(*), 2)
             FROM medidores
             WHERE date(fecha_instalacion) <= :ref""",
    "A1": """SELECT ROUND(1.0 * SUM(usuarios_conectados) / SUM(personal_total), 1)
             FROM empresas""",
    "A2": """SELECT ROUND(AVG(julianday(:ref) - julianday(fecha_ingreso)) / 365.25, 2)
             FROM empleados
             WHERE estado = 'Activo' AND date(fecha_ingreso) <= :ref""",
}

# id, perspectiva, objetivo estratégico, indicador, unidad, sentido, fuente
INDICADORES = [
    ("F1", "financiera", "Elevar la recaudación efectiva de la facturación emitida",
     "Tasa de recaudación", "%", "max", "facturas"),
    ("F2", "financiera", "Reducir la cartera vencida sobre el total facturado",
     "Morosidad de cartera", "%", "min", "facturas"),
    ("C1", "clientes", "Resolver los reclamos ingresados dentro del periodo",
     "Reclamos resueltos", "%", "max", "reclamos"),
    ("C2", "clientes", "Acortar el tiempo de atención de los reclamos",
     "Tiempo medio de resolución", "días", "min", "reclamos"),
    ("P1", "procesos", "Reducir la duración de las interrupciones del servicio",
     "SAIDI (duración media por usuario)", "h/usuario", "min", "incidentes · empresas"),
    ("P2", "procesos", "Reducir la frecuencia de las interrupciones del servicio",
     "SAIFI (frecuencia media por usuario)", "int/usuario", "min", "incidentes · empresas"),
    ("P3", "procesos", "Disminuir la proporción de incidentes de severidad crítica",
     "Incidentes críticos", "%", "min", "incidentes"),
    ("P4", "procesos", "Mantener el parque de medidores con calibración vigente",
     "Medidores con calibración vigente", "%", "max", "medidores"),
    ("A1", "aprendizaje", "Mejorar la productividad del personal frente a la base de usuarios",
     "Usuarios por empleado", "usuarios", "max", "empresas"),
    ("A2", "aprendizaje", "Retener el conocimiento técnico en la organización",
     "Antigüedad media del personal activo", "años", "max", "empleados"),
]

RELACIONES = [("A1", "P1"), ("A2", "P4"), ("A1", "P3"),
              ("P1", "C2"), ("P3", "C1"), ("P4", "F1"),
              ("C1", "F1"), ("C2", "F2"), ("P2", "C2")]


def evaluar(valor, meta, sentido):
    """Ratio de cumplimiento y semáforo."""
    if valor is None or pd.isna(valor):
        return 0.0, "sin_dato"
    if sentido == "max":
        ratio = (valor / meta) if meta else 0.0
    else:
        ratio = 1.0 if valor <= meta else (meta / valor if valor else 1.0)
    estado = "verde" if ratio >= 0.95 else ("ambar" if ratio >= 0.80 else "rojo")
    return round(ratio * 100, 1), estado


COLOR_ESTADO = {"verde": VERDE, "ambar": AMBAR, "rojo": ROJO, "sin_dato": MUTE}
TXT_ESTADO = {"verde": "● En meta", "ambar": "◐ En riesgo", "rojo": "○ Fuera de meta",
              "sin_dato": "· Sin datos en el periodo"}


def con_alpha(color_hex, alpha):
    """'#rrggbb' -> 'rgba(r,g,b,alpha)'. Plotly < 7 no acepta hex de 8 dígitos (#rrggbbaa)."""
    h = color_hex.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alpha})"


def meta_efectiva(iid, meta, meses):
    """SAIDI/SAIFI: la meta es mensual y se escala por los meses de la ventana."""
    return meta * meses if iid in PRORRATEA else meta


@st.cache_data(ttl=30)
def calcular(metas: dict, desde: str, hasta: str, ref: str, meses: int) -> pd.DataFrame:
    """Evalúa los 10 indicadores sobre la ventana [desde, hasta) y a la fecha de referencia `ref`."""
    par = dict(desde=desde, hasta=hasta, ref=ref, dias_cal=30.44 * MESES_CALIBRACION)
    filas = []
    for iid, persp, objetivo, kpi, unidad, sentido, fuente in INDICADORES:
        valor = escalar(SQL[iid], defecto=float("nan"), params=par)
        meta = meta_efectiva(iid, metas[iid], meses)
        ratio, estado = evaluar(valor, meta, sentido)
        filas.append(dict(id=iid, perspectiva=PERSPECTIVAS[persp]["nombre"], persp=persp,
                          color=PERSPECTIVAS[persp]["color"], objetivo=objetivo, kpi=kpi,
                          unidad=unidad, sentido=sentido, valor=valor, meta=meta,
                          cumplimiento=ratio, estado=estado, fuente=fuente))
    return pd.DataFrame(filas)


def prom_cumpl(df):
    """Cumplimiento promedio (tope 100) de los indicadores con dato."""
    v = df[df["estado"] != "sin_dato"]["cumplimiento"].clip(upper=100)
    return "—" if v.empty else f"{v.mean():.0f} %"


def delta_html(r):
    """Variación frente al periodo anterior, verde si mejora y rojo si empeora."""
    if pd.isna(r["valor"]) or pd.isna(r.get("previo", float("nan"))):
        return ""
    d = r["valor"] - r["previo"]
    if abs(d) < 1e-9:
        return f'<div class="sub">= sin cambio vs periodo anterior</div>'
    mejora = (d > 0) == (r["sentido"] == "max")
    return (f'<div class="sub" style="color:{VERDE if mejora else ROJO};font-weight:600">'
            f'{"▲" if d > 0 else "▼"} {d:+.2f} vs periodo anterior</div>')


# ---------------------------------------------------------------------------
# PERIODO DE EVALUACIÓN
# ---------------------------------------------------------------------------

def primer_dia(ym):
    return date(int(ym[:4]), int(ym[5:7]), 1)


def sumar_meses(d, n):
    m = d.month - 1 + n
    return date(d.year + m // 12, m % 12 + 1, 1)


@st.cache_data(ttl=30)
def cobertura():
    """Primer mes, último mes y último mes común a todas las tablas de eventos."""
    tablas = {"facturas": "fecha", "reclamos": "fecha_registro", "incidentes": "fecha_inicio",
              "consumos_energia": "fecha_lectura"}
    a, b = [], []
    for t, col in tablas.items():
        df = q(f"SELECT substr(MIN({col}), 1, 7) AS a, substr(MAX({col}), 1, 7) AS b FROM {t}")
        if not df.empty and df.iloc[0]["a"]:
            a.append(df.iloc[0]["a"])
            b.append(df.iloc[0]["b"])
    return (min(a), max(b), min(b)) if a else None


# ---------------------------------------------------------------------------
# ESTILO
# ---------------------------------------------------------------------------

st.markdown("""
<style>
  .tarjeta {border:1px solid rgba(11,11,11,.13); border-top-width:3px; border-radius:10px;
            padding:15px 16px 13px; background:rgba(255,255,255,.55); height:100%;}
  .etq {display:inline-block; font-size:.66rem; font-weight:700; text-transform:uppercase;
        letter-spacing:.07em; padding:2px 8px; border-radius:4px; color:#fff;}
  .chip {display:inline-flex; font-size:.72rem; font-weight:600; padding:4px 9px;
         border-radius:999px;}
  .kpi {font-size:2.1rem; font-weight:650; line-height:1; margin:.5rem 0 .15rem;}
  .kpi small {font-size:.9rem; font-weight:400; color:#4e555d; margin-left:4px;}
  .sub {font-size:.78rem; color:#4e555d; line-height:1.4;}
  .obj {font-size:.86rem; font-weight:600; line-height:1.32; min-height:2.6em;}
  .rail {height:6px; border-radius:3px; background:rgba(11,11,11,.09); margin:.6rem 0 .35rem;
         position:relative; overflow:hidden;}
  .rail i {position:absolute; left:0; top:0; bottom:0; display:block; border-radius:3px;}
  .nota {font-size:.78rem; color:#878d94; border-left:3px solid #e1e0d9; padding-left:10px;}
</style>
""", unsafe_allow_html=True)


def _layout(fig, alto=300, leyenda=False):
    fig.update_layout(height=alto, margin=dict(t=26, b=30, l=6, r=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif",
                                size=12, color=TINTA_2),
                      showlegend=leyenda,
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0))
    fig.update_xaxes(showgrid=False, linecolor="#c3c2b7", tickfont=dict(color=MUTE))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="rgba(0,0,0,0)",
                     tickfont=dict(color=MUTE))
    return fig


# ---------------------------------------------------------------------------
# ENCABEZADO Y METAS
# ---------------------------------------------------------------------------

cob = cobertura()
if cob is None:
    st.warning("La base no tiene eventos con fecha: no hay periodo que evaluar.", icon=":material/warning:")
    st.stop()
primero, ultimo, comun = cob
meses_disp = []
_d = primer_dia(primero)
while _d <= primer_dia(ultimo):
    meses_disp.append(_d.strftime("%Y-%m"))
    _d = sumar_meses(_d, 1)

with st.sidebar:
    st.markdown("#### Periodo de evaluación")
    modo = st.radio("Ventana", ["Histórico completo", "Un mes", "3 meses móviles"], index=0,
                    help="Los indicadores se calculan solo con los eventos de la ventana. SAIDI y SAIFI "
                         "comparan contra su meta mensual × los meses de la ventana.")
    if modo == "Histórico completo":
        n_meses = len(meses_disp)
        desde, hasta = primer_dia(primero), sumar_meses(primer_dia(ultimo), 1)
        previo = None
    else:
        n_meses = 1 if modo == "Un mes" else 3
        opciones = meses_disp[::-1]
        corte = st.selectbox("Mes de corte", opciones,
                             index=opciones.index(comun) if comun in opciones else 0,
                             help="Por defecto, el último mes con datos en todas las fuentes "
                                  "(cada tabla termina en una fecha distinta).")
        hasta = sumar_meses(primer_dia(corte), 1)
        desde = sumar_meses(hasta, -n_meses)
        previo = (sumar_meses(desde, -n_meses), desde)
    # fecha de referencia de los indicadores "a una fecha" (P4, A2): fin de la ventana, nunca futura
    REF = min(hasta - timedelta(days=1), HOY)
    DESCRIPCION_PERIODO = (f"{desde.isoformat()} → {(hasta - timedelta(days=1)).isoformat()} "
                           f"({n_meses} {'mes' if n_meses == 1 else 'meses'})")
    st.caption(f"Ventana: {DESCRIPCION_PERIODO}. Fecha de referencia (P4, A2): {REF.isoformat()}.")

st.title(":material/donut_large: Cuadro de Mando Integral · EDCEE")
st.caption("Las cuatro perspectivas del CMI calculadas en vivo sobre la base relacional "
           "del sector eléctrico. Cada indicador declara su fórmula SQL y sus tablas de origen. "
           f"**Periodo: {DESCRIPCION_PERIODO}.**")

if "metas_cmi" not in st.session_state:
    st.session_state.metas_cmi = dict(METAS_DEFECTO)
if "metas_version" not in st.session_state:
    st.session_state.metas_version = 0

with st.sidebar:
    st.markdown("#### Metas del CMI")
    st.caption("Valores de gestión editables. Los límites regulatorios de FMIK y TTIK "
               "dependen del nivel de voltaje y del tipo de zona (ARCERNNR 002/20).")
    v = st.session_state.metas_version
    metas_actuales = {}
    for iid, _, _, kpi, unidad, sentido, _ in INDICADORES:
        metas_actuales[iid] = st.number_input(
            f"{iid} · {kpi} ({unidad}{'/mes' if iid in PRORRATEA else ''})",
            value=float(st.session_state.metas_cmi[iid]),
            min_value=0.0, step=0.05 if iid in PRORRATEA else 0.5, format="%.2f",
            help=("Meta mínima a alcanzar" if sentido == "max" else "Límite máximo admitido"),
            key=f"meta_{iid}_{v}")
    st.session_state.metas_cmi = metas_actuales
    if st.button("Restablecer metas", width="stretch"):
        st.session_state.metas_cmi = dict(METAS_DEFECTO)
        st.session_state.metas_version += 1
        st.rerun()

metas_vig = dict(st.session_state.metas_cmi)
datos = calcular(metas_vig, desde.isoformat(), hasta.isoformat(), REF.isoformat(), n_meses)
if previo:
    ant = calcular(metas_vig, previo[0].isoformat(), previo[1].isoformat(),
                   (previo[1] - timedelta(days=1)).isoformat(), n_meses)
    datos["previo"] = datos["id"].map(ant.set_index("id")["valor"])
else:
    datos["previo"] = float("nan")

# --- indicadores globales ---------------------------------------------------
verde = int((datos["estado"] == "verde").sum())
ambar = int((datos["estado"] == "ambar").sum())
rojo = int((datos["estado"] == "rojo").sum())
con_dato = datos[datos["estado"] != "sin_dato"]
global_cmi = float(con_dato["cumplimiento"].clip(upper=100).mean()) if not con_dato.empty else float("nan")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Cumplimiento global", "—" if pd.isna(global_cmi) else f"{global_cmi:.1f} %")
c2.metric("En meta", verde, f"de {len(con_dato)} con dato en el periodo", delta_color="off")
c3.metric("En riesgo", ambar, "seguimiento", delta_color="off")
c4.metric("Fuera de meta", rojo, "acción correctiva", delta_color="off")
c5.metric("Usuarios conectados", f"{escalar('SELECT SUM(usuarios_conectados) FROM empresas'):,.0f}",
          f"{escalar('SELECT COUNT(*) FROM empresas'):.0f} distribuidoras", delta_color="off")

st.divider()

# ---------------------------------------------------------------------------
# TARJETAS POR PERSPECTIVA
# ---------------------------------------------------------------------------

for clave, p in sorted(PERSPECTIVAS.items(), key=lambda kv: -kv[1]["nivel"]):
    sub = datos[datos["persp"] == clave]
    st.markdown(
        f'<span class="etq" style="background:{p["color"]}">{p["nombre"]}</span>'
        f'&nbsp;&nbsp;<span class="sub">cumplimiento promedio '
        f'{prom_cumpl(sub)}</span>',
        unsafe_allow_html=True)
    cols = st.columns(len(sub))
    for col, (_, r) in zip(cols, sub.iterrows()):
        ce = COLOR_ESTADO[r["estado"]]
        ancho = min(100.0, max(2.0, r["cumplimiento"]))
        valor = "sin dato" if pd.isna(r["valor"]) else f'{r["valor"]:,.2f}'.replace(",", " ")
        comparador = "≥" if r["sentido"] == "max" else "≤"
        cumpl_txt = ("sin dato en el periodo" if r["estado"] == "sin_dato"
                     else f'{r["cumplimiento"]:.0f} % de cumplimiento')
        with col:
            st.markdown(
                f'<div class="tarjeta" style="border-top-color:{r["color"]}">'
                f'<span class="sub" style="font-weight:600;color:{r["color"]}">{r["id"]}</span>'
                f'<div class="obj" style="margin-top:.35rem">{r["kpi"]}</div>'
                f'<div class="kpi" style="color:{ce}">{valor}<small>{r["unidad"]}</small></div>'
                f'<div class="sub">meta {comparador} {r["meta"]:g} {r["unidad"]}</div>'
                f'<div class="rail"><i style="width:{ancho}%;background:{ce}"></i></div>'
                f'<div class="sub"><b>{cumpl_txt}</b></div>'
                f'{delta_html(r)}'
                f'<div style="margin-top:.5rem"><span class="chip" '
                f'style="color:{ce};background:{ce}1f">{TXT_ESTADO[r["estado"]]}</span></div>'
                f'</div>', unsafe_allow_html=True)
    st.markdown("")

st.divider()

# ---------------------------------------------------------------------------
# MAPA ESTRATÉGICO
# ---------------------------------------------------------------------------

st.header(":material/account_tree: Mapa estratégico")
st.caption("Relaciones causa-efecto de abajo hacia arriba: el personal habilita los procesos "
           "técnicos, los procesos sostienen la relación con el cliente y el cliente produce "
           "el resultado financiero.")

POS, NIVEL_Y = {}, {4: 3.5, 3: 2.5, 2: 1.5, 1: 0.5}
for clave, p in PERSPECTIVAS.items():
    sub = datos[datos["persp"] == clave]
    n = len(sub)
    for k, iid in enumerate(sub["id"]):
        POS[iid] = ((k + 0.5) / n, NIVEL_Y[p["nivel"]])

ANCHO_C = 0.20
ALTO_C = 0.46
shapes, anots = [], []

for clave, p in PERSPECTIVAS.items():
    y = NIVEL_Y[p["nivel"]]
    shapes.append(dict(type="rect", x0=-0.02, x1=1.02, y0=y - 0.5, y1=y + 0.5,
                       fillcolor=con_alpha(p["color"], 0.07), line=dict(width=0), layer="below"))
    anots.append(dict(x=-0.015, y=y + 0.40, xanchor="left", yanchor="middle", showarrow=False,
                      text=f"<b>{p['nombre'].upper()}</b>",
                      font=dict(size=10.5, color=p["color"])))

for origen, destino in RELACIONES:
    if origen in POS and destino in POS:
        x0, y0 = POS[origen]
        x1, y1 = POS[destino]
        anots.append(dict(x=x1, y=y1 - ALTO_C / 2 - 0.015, ax=x0, ay=y0 + ALTO_C / 2 + 0.015,
                          xref="x", yref="y", axref="x", ayref="y", text="",
                          showarrow=True, arrowhead=2, arrowsize=1.1, arrowwidth=1.4,
                          arrowcolor="#a9a7a0"))

for _, r in datos.iterrows():
    x, y = POS[r["id"]]
    ce = COLOR_ESTADO[r["estado"]]
    shapes.append(dict(type="rect", x0=x - ANCHO_C / 2, x1=x + ANCHO_C / 2,
                       y0=y - ALTO_C / 2, y1=y + ALTO_C / 2,
                       fillcolor="#ffffff", line=dict(color=ce, width=2), layer="above"))
    shapes.append(dict(type="rect", x0=x - ANCHO_C / 2, x1=x - ANCHO_C / 2 + 0.008,
                       y0=y - ALTO_C / 2, y1=y + ALTO_C / 2,
                       fillcolor=ce, line=dict(width=0), layer="above"))
    palabras, lineas, act = r["kpi"].split(), [], ""
    for w in palabras:
        if len(act) + len(w) + 1 > 24:
            lineas.append(act)
            act = w
        else:
            act = f"{act} {w}".strip()
    lineas.append(act)
    anots.append(dict(x=x, y=y + 0.06, xanchor="center", yanchor="middle", showarrow=False,
                      text=f"<b>{r['id']}</b><br>" + "<br>".join(lineas[:3]),
                      font=dict(size=9.5, color=TINTA), align="center"))
    anots.append(dict(x=x, y=y - ALTO_C / 2 + 0.06, xanchor="center", yanchor="middle",
                      showarrow=False,
                      text=(f"<span style='color:{ce}'><b>"
                          + ("sin dato" if r["estado"] == "sin_dato" else f"{r['cumplimiento']:.0f} %")
                          + "</b></span>"),
                      font=dict(size=10)))

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=[POS[i][0] for i in datos["id"]], y=[POS[i][1] for i in datos["id"]],
    mode="markers", marker=dict(size=1, opacity=0), showlegend=False,
    hovertext=[f"<b>{r['id']} · {r['kpi']}</b><br>{r['objetivo']}<br>"
               f"Valor: {r['valor']:.2f} {r['unidad']} · meta {r['meta']:g}<br>"
               f"Cumplimiento {r['cumplimiento']:.0f} %" for _, r in datos.iterrows()],
    hovertemplate="%{hovertext}<extra></extra>"))
fig.update_layout(shapes=shapes, annotations=anots, height=640,
                  margin=dict(t=8, b=8, l=8, r=8),
                  paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                  xaxis=dict(visible=False, range=[-0.03, 1.03], fixedrange=True),
                  yaxis=dict(visible=False, range=[-0.05, 4.05], fixedrange=True))
st.plotly_chart(fig, width="stretch")

st.divider()

# ---------------------------------------------------------------------------
# TENDENCIAS
# ---------------------------------------------------------------------------

st.header(":material/timeline: Evolución mensual de los indicadores")
st.caption("Cada indicador recalculado para cada mes (ventana de 1 mes) frente a su meta mensual. "
           "Los meses sin eventos de la fuente quedan en blanco: no se confunden con un incumplimiento.")

serie = []
for ym in meses_disp:
    d0 = primer_dia(ym)
    h0 = sumar_meses(d0, 1)
    s = calcular(metas_vig, d0.isoformat(), h0.isoformat(),
                 min(h0 - timedelta(days=1), HOY).isoformat(), 1).copy()
    s["mes"] = ym
    serie.append(s)
serie = pd.concat(serie)

ev1, ev2 = st.columns([3, 2])
with ev1:
    kpi_ids = [x[0] for x in INDICADORES]
    kpi_sel = st.selectbox("Indicador", kpi_ids, key="kpi_evolucion",
                           format_func=lambda i: f"{i} · " + next(x[3] for x in INDICADORES if x[0] == i))
    sk = serie[serie["id"] == kpi_sel]
    unidad_k = sk["unidad"].iloc[0]
    f = go.Figure()
    f.add_trace(go.Scatter(x=sk["mes"], y=sk["valor"], name="Valor", mode="lines+markers",
                           line=dict(color="#2a78d6", width=2.5), marker=dict(size=8),
                           hovertemplate="%{x}<br>%{y:,.2f} " + unidad_k + "<extra></extra>"))
    f.add_trace(go.Scatter(x=sk["mes"], y=sk["meta"], name="Meta (mensual)", mode="lines",
                           line=dict(color=ROJO, width=1.5, dash="dash"),
                           hovertemplate="meta %{y:,.2f}<extra></extra>"))
    f.update_layout(yaxis_title=unidad_k)
    st.plotly_chart(_layout(f, 300, True), width="stretch")
with ev2:
    st.markdown("**Cumplimiento por mes (%, tope 100)**")
    z = serie.assign(cumpl=serie["cumplimiento"].clip(upper=100).where(serie["estado"] != "sin_dato"))
    piv = z.pivot(index="id", columns="mes", values="cumpl").reindex(kpi_ids)
    hm = go.Figure(go.Heatmap(z=piv.values, x=list(piv.columns), y=list(piv.index), zmin=0, zmax=100,
                              colorscale=[[0, ROJO], [0.8, AMBAR], [0.95, VERDE], [1, VERDE]],
                              hoverongaps=False, xgap=2, ygap=2, colorbar=dict(title="%"),
                              hovertemplate="%{y} · %{x}<br>%{z:.0f} %<extra></extra>"))
    hm.update_yaxes(autorange="reversed")
    st.plotly_chart(_layout(hm, 330), width="stretch")

st.divider()

st.header(":material/trending_up: Tendencias de los inductores")

t1, t2 = st.columns(2)

with t1:
    st.markdown("**Facturado frente a recaudado, por mes**")
    fac = q("""SELECT substr(fecha,1,7) AS mes,
                      ROUND(SUM(monto_facturado),2) AS facturado,
                      ROUND(SUM(monto_pagado),2)    AS recaudado
               FROM facturas GROUP BY mes ORDER BY mes""")
    if not fac.empty:
        f = go.Figure()
        f.add_trace(go.Bar(x=fac["mes"], y=fac["facturado"], name="Facturado",
                           marker=dict(color="#cde2fb", line=dict(color="#fcfcfb", width=2)),
                           hovertemplate="%{x}<br>Facturado $ %{y:,.2f}<extra></extra>"))
        f.add_trace(go.Bar(x=fac["mes"], y=fac["recaudado"], name="Recaudado",
                           marker=dict(color="#2a78d6", line=dict(color="#fcfcfb", width=2)),
                           hovertemplate="%{x}<br>Recaudado $ %{y:,.2f}<extra></extra>"))
        f.update_layout(barmode="overlay", bargap=0.35, yaxis_title="USD")
        st.plotly_chart(_layout(f, 300, True), width="stretch")

with t2:
    st.markdown("**Incidentes por mes y severidad**")
    inc = q("""SELECT substr(fecha_inicio,1,7) AS mes, severidad, COUNT(*) AS n
               FROM incidentes GROUP BY mes, severidad ORDER BY mes""")
    if not inc.empty:
        orden = ["Crítica", "Alta", "Media", "Baja"]
        cols_sev = {"Crítica": "#d03b3b", "Alta": "#eb6834", "Media": "#eda100", "Baja": "#1baf7a"}
        f = go.Figure()
        for sev in orden:
            d = inc[inc["severidad"] == sev]
            if d.empty:
                continue
            f.add_trace(go.Bar(x=d["mes"], y=d["n"], name=sev,
                               marker=dict(color=cols_sev[sev], line=dict(color="#fcfcfb", width=2)),
                               hovertemplate=f"%{{x}}<br>{sev}: %{{y}}<extra></extra>"))
        f.update_layout(barmode="stack", bargap=0.35, yaxis_title="Incidentes")
        st.plotly_chart(_layout(f, 300, True), width="stretch")

t3, t4 = st.columns(2)

with t3:
    st.markdown("**Energía facturada por mes**")
    ene = q("""SELECT substr(fecha_lectura,1,7) AS mes,
                      ROUND(SUM(kwh_consumidos),0) AS kwh
               FROM consumos_energia GROUP BY mes ORDER BY mes""")
    if not ene.empty:
        f = go.Figure(go.Scatter(x=ene["mes"], y=ene["kwh"], mode="lines+markers",
                                 line=dict(color="#2a78d6", width=2.5),
                                 marker=dict(size=8, color="#2a78d6",
                                             line=dict(color="#fcfcfb", width=2)),
                                 hovertemplate="%{x}<br>%{y:,.0f} kWh<extra></extra>"))
        f.update_layout(yaxis_title="kWh")
        st.plotly_chart(_layout(f, 290), width="stretch")

with t4:
    st.markdown("**Reclamos por tipo y estado**")
    rec = q("""SELECT tipo, estado, COUNT(*) AS n FROM reclamos GROUP BY tipo, estado""")
    if not rec.empty:
        cols_est = {"Cerrado": "#0ca30c", "En resolución": "#eda100", "Abierto": "#d03b3b"}
        f = go.Figure()
        for est in ["Cerrado", "En resolución", "Abierto"]:
            d = rec[rec["estado"] == est]
            if d.empty:
                continue
            f.add_trace(go.Bar(y=d["tipo"], x=d["n"], name=est, orientation="h",
                               marker=dict(color=cols_est[est], line=dict(color="#fcfcfb", width=2)),
                               hovertemplate=f"%{{y}}<br>{est}: %{{x}}<extra></extra>"))
        f.update_layout(barmode="stack", bargap=0.4, xaxis_title="Reclamos")
        st.plotly_chart(_layout(f, 290, True), width="stretch")

st.divider()

# ---------------------------------------------------------------------------
# TABLERO DE CONTROL
# ---------------------------------------------------------------------------

st.header(":material/table_chart: Tablero de control")

tabla = datos[["id", "perspectiva", "objetivo", "kpi", "valor", "meta", "unidad",
               "cumplimiento", "estado", "fuente"]].copy()
tabla["estado"] = tabla["estado"].map({"verde": "En meta", "ambar": "En riesgo",
                                       "rojo": "Fuera de meta", "sin_dato": "Sin dato"})
tabla.columns = ["ID", "Perspectiva", "Objetivo estratégico", "Indicador", "Valor", "Meta",
                 "Unidad", "Cumplimiento", "Estado", "Tablas de origen"]
tope = float(max(100.0, tabla["Cumplimiento"].max()))
st.dataframe(tabla, width="stretch", hide_index=True,
             column_config={
                 "Cumplimiento": st.column_config.ProgressColumn(
                     "Cumplimiento", format="%.0f %%", min_value=0, max_value=tope),
                 "Valor": st.column_config.NumberColumn(format="%.2f"),
                 "Meta": st.column_config.NumberColumn(format="%.2f"),
             })

st.download_button("Descargar el tablero en CSV",
                   tabla.to_csv(index=False).encode("utf-8-sig"),
                   file_name=f"cmi_edcee_{HOY.isoformat()}.csv", mime="text/csv")

with st.expander("Definición y fórmula de cada indicador", icon=":material/function:"):
    st.caption("Parámetros: :desde y :hasta son la ventana [desde, hasta) sobre la fecha del evento; "
               ":ref es la fecha de referencia (fin de la ventana, nunca futura); :dias_cal es el ciclo de "
               "calibración en días.")
    for iid, persp, objetivo, kpi, unidad, sentido, fuente in INDICADORES:
        st.markdown(f"**{iid} · {kpi}** ({unidad}) — {objetivo}. "
                    f"Sentido: {'mayor es mejor' if sentido == 'max' else 'menor es mejor'}. "
                    f"Origen: `{fuente}`.")
        st.code(" ".join(SQL[iid].split()), language="sql")

st.divider()

# ---------------------------------------------------------------------------
# DIAGNÓSTICO DE CALIDAD DE DATOS
# ---------------------------------------------------------------------------

st.header(":material/rule: Diagnóstico de la base")
st.caption("Un CMI sólo vale lo que valen sus datos. Estas verificaciones corren cada vez "
           "que se abre la página.")

hallazgos = []

sin_d = [r["id"] for _, r in datos.iterrows() if r["estado"] == "sin_dato"]
if sin_d:
    hallazgos.append(("info", f"Sin eventos en la ventana elegida para: {', '.join(sin_d)}. Se muestran como "
                              "«sin dato» y no cuentan en el cumplimiento global."))

n_inv = escalar("""SELECT COUNT(*) FROM reclamos
                   WHERE fecha_resolucion IS NOT NULL
                     AND julianday(fecha_resolucion) < julianday(fecha_registro)""")
if n_inv:
    hallazgos.append(("error", f"{n_inv:.0f} reclamo(s) con fecha de resolución anterior a la de "
                               "registro. El indicador C2 los excluye para no arrojar días negativos."))

personal = escalar("SELECT SUM(personal_total) FROM empresas")
empleados = escalar("SELECT COUNT(*) FROM empleados")
if personal and abs(personal - empleados) > max(10, 0.2 * personal):
    hallazgos.append(("warning", f"`empresas.personal_total` suma {personal:,.0f} personas, "
                                 f"pero la tabla `empleados` tiene {empleados:.0f} registros. "
                                 "A1 usa el agregado y A2 la tabla nominal: no son la misma población."))

rango_c = q("SELECT MIN(fecha_lectura) a, MAX(fecha_lectura) b FROM consumos_energia")
rango_f = q("SELECT MIN(fecha) a, MAX(fecha) b FROM facturas")
if not rango_c.empty and not rango_f.empty:
    hallazgos.append(("info", f"Cobertura temporal: consumos {rango_c.iloc[0]['a']} → "
                              f"{rango_c.iloc[0]['b']}; facturas {rango_f.iloc[0]['a']} → "
                              f"{rango_f.iloc[0]['b']}. Cada tabla termina en una fecha distinta; el mes de corte por defecto es el último con datos de todas las fuentes. "
                              "Ventana activa: " + DESCRIPCION_PERIODO + "."))

venc = escalar(f"""SELECT COUNT(*) FROM medidores
                   WHERE julianday('{REF.isoformat()}') - julianday(fecha_calibracion) > 30.44 * {MESES_CALIBRACION}""")
if venc:
    hallazgos.append(("warning", f"{venc:.0f} medidor(es) superan el ciclo de calibración de "
                                 f"{MESES_CALIBRACION} meses al {REF.isoformat()}. Es la causa del estado de P4."))

sin_pago = escalar("""SELECT COUNT(*) FROM facturas f
                      WHERE f.estado = 'Pagada'
                        AND NOT EXISTS (SELECT 1 FROM pagos p WHERE p.factura_id = f.id)""")
if sin_pago:
    hallazgos.append(("warning", f"{sin_pago:.0f} factura(s) marcadas como pagadas sin registro "
                                 "correspondiente en `pagos`."))

if not hallazgos:
    st.success("No se detectaron inconsistencias en las verificaciones aplicadas.",
               icon=":material/check_circle:")
for tipo, texto in hallazgos:
    {"error": st.error, "warning": st.warning, "info": st.info}[tipo](
        texto, icon={"error": ":material/error:", "warning": ":material/warning:",
                     "info": ":material/info:"}[tipo])

st.caption("Cuadro de Mando Integral · EDCEE · indicadores calculados en vivo sobre edcee.db. "
           "Las metas son valores de gestión editables desde la barra lateral; los límites de "
           "calidad de servicio aplicables a una distribuidora real se toman de la Regulación "
           "ARCERNNR 002/20.")
