# ============================================================================
# CUADRO DE MANDO INTEGRAL - TECNOCYCLO S.A.
# Entrypoint de navegación
#
#   streamlit run cmi_tecnocyclo.py
# ============================================================================

import streamlit as st

import comun as C
import datos_cmi as D

st.set_page_config(
    page_title="CMI · Tecnocyclo S.A.",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def pagina_inicio():
    C.aplicar_estilo()

    st.markdown("# Cuadro de Mando Integral")
    st.markdown(f"#### {D.EMPRESA['nombre']} — {D.EMPRESA['sector']}")
    st.caption(f"{D.EMPRESA['ciudad']} · fundada en {D.EMPRESA['fundacion']} · "
               f"giro metalmecánico desde {D.EMPRESA['giro_actual_desde']} · "
               f"horizonte de planificación {D.EMPRESA['horizonte']}")

    df = C.cargar_objetivos()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Perspectivas", len(D.PERSPECTIVAS))
    c2.metric("Objetivos estratégicos", len(D.TABLERO))
    c3.metric("Presupuesto del plan", C.fmt_usd(D.PRESUPUESTO_PLAN))
    c4.metric("Participación de mercado", f"{D.EMPRESA['participacion_mercado']:.0f} %",
              "sector automotriz de Ecuador", delta_color="off")

    st.divider()

    st.markdown("### Direccionamiento estratégico")
    a, b = st.columns(2)
    with a:
        st.markdown(f'<div class="bloque-cmi"><b>Visión</b>'
                    f'<div class="kpi-sub" style="margin-top:.5rem">{D.VISION}</div></div>',
                    unsafe_allow_html=True)
    with b:
        st.markdown(f'<div class="bloque-cmi"><b>Misión</b>'
                    f'<div class="kpi-sub" style="margin-top:.5rem">{D.MISION}</div></div>',
                    unsafe_allow_html=True)

    st.markdown("")
    st.markdown(f'<div class="bloque-cmi"><b>Estrategia empresarial</b>'
                f'<div class="kpi-sub" style="margin-top:.5rem">{D.ESTRATEGIA}</div></div>',
                unsafe_allow_html=True)

    st.markdown("")
    izq, der = st.columns([1, 1])
    with izq:
        st.markdown("#### Fuerza impulsora y factores clave de éxito")
        for f in D.FACTORES_CLAVE[:4]:
            destacado = f["tipo"] == "Fuerza impulsora"
            color = "#2a78d6" if destacado else "#898781"
            st.markdown(
                f'<div style="display:flex;gap:10px;align-items:baseline;margin:.3rem 0">'
                f'<span style="font-weight:700;color:{color};width:1.6rem">{f["orden"]}</span>'
                f'<span style="font-weight:{650 if destacado else 400}">{f["nombre"]}</span>'
                f'<span class="kpi-sub">&nbsp;· {f["tipo"]}</span></div>',
                unsafe_allow_html=True)
    with der:
        st.markdown("#### Valores estratégicos")
        for nombre, _ in D.VALORES:
            st.markdown(f"- {nombre}")

    st.divider()

    st.markdown("### Las cuatro perspectivas")
    cols = st.columns(4)
    for col, p in zip(cols, D.PERSPECTIVAS):
        sub = df[df["perspectiva"] == p["nombre"]]
        with col:
            st.markdown(
                f'<div class="bloque-cmi">'
                f'{C.etiqueta_perspectiva(p["nombre"], p["color"])}'
                f'<div class="kpi-valor" style="color:{p["color"]}">'
                f'{sub["avance"].mean():.0f} %</div>'
                f'<div class="kpi-sub">avance promedio · {len(sub)} objetivo(s)</div>'
                f'<div class="kpi-sub" style="margin-top:.6rem">{p["definicion"]}</div>'
                f'</div>', unsafe_allow_html=True)

    st.divider()
    with st.expander("Cómo usar este tablero", icon="📘"):
        st.markdown("""
**Páginas**

1. **Tablero ejecutivo** — estado global del CMI, semáforos por indicador,
   avance frente al plan y alertas de los objetivos rezagados.
2. **Mapa estratégico** — las relaciones causa-efecto entre las cuatro perspectivas,
   coloreadas por estado de cumplimiento.
3. **Tablero de control** — la matriz completa de la tesis (tema crítico, asunto crítico,
   objetivo, KPI, estrategia y presupuesto) más el plan estratégico y su cronograma.
4. **Corto plazo y POA** — objetivos anuales y el Plan Operativo Anual con su cronograma mensual.
5. **Gestión de mediciones** — registrar, editar, importar o vaciar las series de datos.
6. **Diagnóstico y parámetros** — editar metas, líneas base y horizontes (todo el tablero
   se recalcula), revisar las verificaciones de calidad de la base y auditar las fórmulas
   y consultas SQL con las que se obtiene cada número.

**Semáforo.** Cada indicador se compara con el avance que debería tener a la fecha de corte:
:green[**En meta**] ≥ 95 % de lo planificado · :orange[**En riesgo**] entre 80 % y 95 % ·
:red[**Fuera de meta**] < 80 %.

**Datos.** El contenido estratégico proviene íntegramente de la tesis. Las mediciones
mensuales cargadas por defecto son de demostración y están marcadas como tales:
reemplázalas en la página de gestión antes de usar el tablero con datos reales.
        """)

    st.caption(f"Fuente del contenido estratégico: {D.FUENTE}")


inicio = st.Page(pagina_inicio, title="Inicio", icon=":material/home:", default=True)
resumen = st.Page("p_resumen.py", title="Tablero ejecutivo", icon=":material/speed:")
mapa = st.Page("p_mapa.py", title="Mapa estratégico", icon=":material/account_tree:")
tablero = st.Page("p_tablero.py", title="Tablero de control", icon=":material/table_chart:")
poa = st.Page("p_poa.py", title="Corto plazo y POA", icon=":material/event_note:")
datos = st.Page("p_datos.py", title="Gestión de mediciones", icon=":material/edit_note:")
diag = st.Page("p_diagnostico.py", title="Diagnóstico y parámetros", icon=":material/rule:")

pg = st.navigation([inicio, resumen, mapa, tablero, poa, datos, diag])

with st.sidebar:
    st.markdown("### CMI · Tecnocyclo S.A.")
    st.caption(
        "Direccionamiento estratégico y Cuadro de Mando Integral\\\n"
        "Universidad del Azuay · Facultad de Ciencia y Tecnología\\\n"
        "Escuela de Ingeniería de la Producción"
    )

pg.run()
