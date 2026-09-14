# ============================================================================
# CENTRO DE CONTROL - ENTRYPOINT DE NAVEGACIÓN
# Enruta a todos los dashboards del sistema EDCEE mediante st.navigation
# ============================================================================

import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Centro de Control EDCEE",
    page_icon=":material/bolt:",
    layout="wide",
    initial_sidebar_state="expanded"
)

BD_FILE = "edcee.db"


@st.cache_data(ttl=30)
def contar_registros():
    conn = sqlite3.connect(BD_FILE)
    tablas = ["empresas", "clientes", "facturas", "consumos_energia", "reclamos"]
    conteos = {}
    for tabla in tablas:
        conteos[tabla] = pd.read_sql_query(f"SELECT COUNT(*) as n FROM {tabla}", conn)['n'].values[0]
    conn.close()
    return conteos


def pagina_inicio():
    st.title(":material/bolt: Centro de control · EDCEE", text_alignment="center")
    st.markdown(
        "#### Distribución y comercialización del sector eléctrico",
        text_alignment="center"
    )
    st.markdown(
        "## Bienvenido al sistema integral del sector eléctrico ecuatoriano\n\n"
        "Usa el menú de navegación en la barra lateral para acceder a cada dashboard."
    )

    st.header(":material/database: Base de datos")
    with st.container(horizontal=True):
        st.metric("Archivo", "edcee.db", border=True)
        st.metric("Tipo", "SQLite", border=True)
        st.metric("Conexión", "Persistente", border=True)

    st.header(":material/query_stats: Estadísticas rápidas")
    try:
        conteos = contar_registros()
        with st.container(horizontal=True):
            st.metric("Empresas", conteos["empresas"], border=True)
            st.metric("Clientes", conteos["clientes"], border=True)
            st.metric("Facturas", conteos["facturas"], border=True)
            st.metric("Consumos", conteos["consumos_energia"], border=True)
            st.metric("Reclamos", conteos["reclamos"], border=True)
    except Exception as e:
        st.error(f"Error al conectar a BD: {e}", icon=":material/error:")

    with st.expander("Instrucciones de uso", icon=":material/menu_book:"):
        st.markdown("""
            ### Cómo usar este sistema:

            1. **Dashboard principal**: visualiza métricas globales, facturación, consumo e incidentes
            2. **Cuadro de mando integral**: las cuatro perspectivas del CMI con semáforo, mapa
               estratégico y diagnóstico de calidad de datos
            3. **Explorador de BD**: consulta datos de cualquier tabla directamente desde SQL
            4. **Sistema de gestión**: registra nuevos datos (clientes, facturas, pagos, etc.)
            5. **Modelo relacional**: entiende la estructura y relaciones de la base de datos

            ### Características principales:

            :green-badge[BD persistente] Todos los datos se guardan en edcee.db\\
            :blue-badge[Relaciones integradas] 10 tablas con relaciones 1:N\\
            :orange-badge[21 índices] Optimización de consultas\\
            :violet-badge[4 vistas SQL] Para reportes comunes\\
            :green-badge[Formularios CRUD] Agregar, ver, editar datos

            ### Tablas principales:

            - **empresas**: distribuidoras de energía
            - **clientes**: usuarios del servicio
            - **facturas**: registros de facturación
            - **pagos**: pagos recibidos
            - **consumos_energia**: lecturas de medidores
            - **incidentes**: problemas técnicos
            - **reclamos**: quejas de clientes
            - **empleados**: personal de la empresa
            - **medidores**: equipos de medición
            - **tasas_tarifarias**: estructura de precios
        """)

    st.caption("Sistema integral EDCEE · Sector eléctrico ecuatoriano · Base de datos relacional")


inicio = st.Page(pagina_inicio, title="Inicio", icon=":material/home:", default=True)
dashboard_principal = st.Page("dashboard_bd.py", title="Dashboard principal", icon=":material/monitoring:")
cmi = st.Page("cmi_edcee.py", title="Cuadro de mando integral", icon=":material/donut_large:")
gestion = st.Page("gestion_bd.py", title="Sistema de gestión", icon=":material/edit_note:")
explorador = st.Page("explorador_bd.py", title="Explorador de BD", icon=":material/database:")
modelo_rel = st.Page("modelo_relacional.py", title="Modelo relacional", icon=":material/schema:")

pg = st.navigation([inicio, dashboard_principal, cmi, gestion, explorador, modelo_rel])

with st.sidebar:
    st.caption(
        "Distribución y comercialización del sector eléctrico\\\n"
        "Efraín Alvarado · Universidad de Cuenca\\\n"
        "Facultad de Ciencias de la Ingeniería Eléctrica"
    )

pg.run()
