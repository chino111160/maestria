# ============================================================================
# EXPLORADOR DE BASE DE DATOS - EDCEE
# Interfaz interactiva para consultar las tablas creadas
# ============================================================================

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

try:
    st.set_page_config(page_title="Explorador BD EDCEE", page_icon=":material/database:", layout="wide")
except st.errors.StreamlitAPIException:
    pass  # ya configurado por el entrypoint de navegación (centro_control.py)

# ============================================================================
# CONECTAR A BD
# ============================================================================

@st.cache_resource
def conectar_bd():
    """Conecta a la base de datos SQLite"""
    conn = sqlite3.connect('edcee.db', check_same_thread=False)
    return conn

@st.cache_data(ttl=30)
def ejecutar_query(query):
    """Ejecuta una consulta SQL"""
    try:
        return pd.read_sql_query(query, conectar_bd())
    except Exception as e:
        st.error(f"Error en consulta: {e}", icon=":material/error:")
        return pd.DataFrame()

def obtener_estructura_tabla(tabla):
    """Obtiene la estructura de una tabla"""
    return ejecutar_query(f"PRAGMA table_info({tabla})")

# ============================================================================
# BARRA LATERAL
# ============================================================================

with st.sidebar:
    st.markdown("### :material/database: Explorador BD")
    st.caption("EDCEE · Sector eléctrico")

    seccion = st.radio("Seleccionar:", [
        "Dashboard",
        "Tablas",
        "Consultas SQL",
        "Reportes",
        "Información"
    ])

# ============================================================================
# SECCIÓN: DASHBOARD
# ============================================================================

if seccion == "Dashboard":
    st.title(":material/monitoring: Dashboard · base de datos EDCEE")

    # Estadísticas principales
    empresas = ejecutar_query("SELECT COUNT(*) as count FROM empresas")['count'].values[0]
    clientes = ejecutar_query("SELECT COUNT(*) as count FROM clientes")['count'].values[0]
    empleados = ejecutar_query("SELECT COUNT(*) as count FROM empleados")['count'].values[0]
    tarifas = ejecutar_query("SELECT COUNT(*) as count FROM tasas_tarifarias")['count'].values[0]

    with st.container(horizontal=True):
        st.metric("Empresas", empresas, border=True)
        st.metric("Clientes", clientes, border=True)
        st.metric("Empleados", empleados, border=True)
        st.metric("Tarifas", tarifas, border=True)

    # Información de tablas
    st.header(":material/table_chart: Información de tablas")

    tablas = ["empresas", "clientes", "facturas", "pagos", "consumos_energia",
              "incidentes", "reclamos", "empleados", "medidores", "tasas_tarifarias"]

    tabla_info = []
    for tabla in tablas:
        count = ejecutar_query(f"SELECT COUNT(*) as count FROM {tabla}")['count'].values[0]
        tabla_info.append({"Tabla": tabla, "Registros": count})

    df_info = pd.DataFrame(tabla_info)
    st.dataframe(df_info, width="stretch", hide_index=True)

    # Gráficos
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Clientes por empresa**")
        clientes_empresa = ejecutar_query("""
            SELECT e.nombre, COUNT(c.id) as cantidad
            FROM empresas e
            LEFT JOIN clientes c ON e.id = c.empresa_id
            GROUP BY e.id, e.nombre
        """)
        if not clientes_empresa.empty:
            st.bar_chart(clientes_empresa, x='nombre', y='cantidad')

    with col2:
        st.markdown("**Empleados por empresa**")
        empleados_empresa = ejecutar_query("""
            SELECT e.nombre, COUNT(em.id) as cantidad
            FROM empresas e
            LEFT JOIN empleados em ON e.id = em.empresa_id
            GROUP BY e.id, e.nombre
        """)
        if not empleados_empresa.empty:
            fig = px.pie(empleados_empresa, values='cantidad', names='nombre')
            fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
            st.plotly_chart(fig, width="stretch")

    # Estado de clientes
    st.markdown("**Estado de clientes**")
    estado_clientes = ejecutar_query("""
        SELECT estado, COUNT(*) as cantidad
        FROM clientes
        GROUP BY estado
    """)
    if not estado_clientes.empty:
        fig = px.pie(estado_clientes, values='cantidad', names='estado', color_discrete_map={
                        'Activo': '#1e8e5a',
                        'Suspendido': '#e74c3c',
                        'Prospección': '#f39c12'
                    })
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, width="stretch")

# ============================================================================
# SECCIÓN: TABLAS
# ============================================================================

elif seccion == "Tablas":
    st.title(":material/table_chart: Explorador de tablas")

    tablas = ["empresas", "clientes", "facturas", "pagos", "consumos_energia",
              "incidentes", "reclamos", "empleados", "medidores", "tasas_tarifarias"]

    tabla_seleccionada = st.selectbox("Seleccionar tabla:", tablas)

    # Información de estructura
    with st.expander("Estructura de la tabla", icon=":material/info:"):
        estructura = obtener_estructura_tabla(tabla_seleccionada)
        st.dataframe(estructura, width="stretch", hide_index=True)

    # Datos de la tabla
    st.markdown(f"**Datos · {tabla_seleccionada}**")

    col1, col2 = st.columns([3, 1])
    with col2:
        limite = st.number_input("Límite de registros:", min_value=5, max_value=500, value=50)

    datos = ejecutar_query(f"SELECT * FROM {tabla_seleccionada} LIMIT {limite}")

    if not datos.empty:
        st.dataframe(datos, width="stretch", hide_index=True)
        st.caption(f"{len(datos)} registros mostrados")
    else:
        st.warning(f"No hay datos en la tabla {tabla_seleccionada}", icon=":material/warning:")

# ============================================================================
# SECCIÓN: CONSULTAS SQL
# ============================================================================

elif seccion == "Consultas SQL":
    st.title(":material/terminal: Ejecutor de consultas SQL")

    # Consultas predefinidas
    st.header(":material/bookmark: Consultas predefinidas")

    consultas_predefinidas = {
        "Resumen de Facturación": """
            SELECT 
                e.nombre as empresa,
                COUNT(f.id) as total_facturas,
                SUM(f.monto_facturado) as total_facturado,
                SUM(f.monto_pagado) as total_pagado
            FROM empresas e
            LEFT JOIN facturas f ON e.id = f.empresa_id
            GROUP BY e.id, e.nombre
        """,
        
        "Clientes Activos": """
            SELECT 
                e.nombre as empresa,
                COUNT(CASE WHEN c.estado = 'Activo' THEN 1 END) as activos,
                COUNT(CASE WHEN c.estado = 'Suspendido' THEN 1 END) as suspendidos,
                COUNT(c.id) as total
            FROM empresas e
            LEFT JOIN clientes c ON e.id = c.empresa_id
            GROUP BY e.id, e.nombre
        """,
        
        "Personal por Departamento": """
            SELECT 
                departamento,
                COUNT(*) as cantidad,
                ROUND(AVG(salario), 2) as salario_promedio
            FROM empleados
            GROUP BY departamento
        """,
        
        "Tarifas por Tipo de Cliente": """
            SELECT 
                e.nombre as empresa,
                tipo_cliente,
                tarifa_basica,
                tarifa_punta,
                tarifa_fuera_punta
            FROM tasas_tarifarias t
            JOIN empresas e ON t.empresa_id = e.id
            ORDER BY e.nombre, tipo_cliente
        """
    }
    
    consulta_seleccionada = st.selectbox("Seleccionar consulta:", list(consultas_predefinidas.keys()))

    if st.button("Ejecutar consulta predefinida", icon=":material/play_arrow:"):
        resultado = ejecutar_query(consultas_predefinidas[consulta_seleccionada])
        if not resultado.empty:
            st.dataframe(resultado, width="stretch", hide_index=True)
        else:
            st.warning("No hay resultados", icon=":material/warning:")

    # Consulta personalizada
    st.header(":material/edit: Consulta personalizada")

    sql_personalizado = st.text_area("Escribir consulta SQL:", height=150,
        placeholder="SELECT * FROM empresas;")

    if st.button("Ejecutar consulta personalizada", icon=":material/rocket_launch:"):
        if sql_personalizado.strip():
            resultado = ejecutar_query(sql_personalizado)
            if not resultado.empty:
                st.dataframe(resultado, width="stretch", hide_index=True)
                st.success(f"{len(resultado)} registros retornados", icon=":material/check_circle:")
            else:
                st.warning("No hay resultados", icon=":material/warning:")
        else:
            st.error("Por favor escriba una consulta SQL", icon=":material/error:")

# ============================================================================
# SECCIÓN: REPORTES
# ============================================================================

elif seccion == "Reportes":
    st.title(":material/analytics: Reportes analíticos")

    tab1, tab2, tab3 = st.tabs(["Clientes", "Empleados", "Tarifas"])

    with tab1:
        st.subheader("Análisis de clientes")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Clientes por tipo**")
            clientes_tipo = ejecutar_query("""
                SELECT tipo, COUNT(*) as cantidad,
                       ROUND(AVG(consumo_mensual), 2) as consumo_promedio
                FROM clientes
                GROUP BY tipo
            """)
            if not clientes_tipo.empty:
                st.bar_chart(clientes_tipo, x='tipo', y='cantidad')
                st.dataframe(clientes_tipo, width="stretch", hide_index=True)

        with col2:
            st.markdown("**Consumo por empresa**")
            consumo_empresa = ejecutar_query("""
                SELECT e.nombre, COUNT(c.id) as clientes,
                       ROUND(AVG(c.consumo_mensual), 2) as consumo_promedio
                FROM empresas e
                LEFT JOIN clientes c ON e.id = c.empresa_id
                GROUP BY e.id, e.nombre
            """)
            if not consumo_empresa.empty:
                st.bar_chart(consumo_empresa, x='nombre', y='consumo_promedio')

    with tab2:
        st.subheader("Análisis de empleados")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Empleados por departamento**")
            empleados_depto = ejecutar_query("""
                SELECT departamento, COUNT(*) as cantidad,
                       ROUND(AVG(salario), 2) as salario_promedio
                FROM empleados
                GROUP BY departamento
            """)
            if not empleados_depto.empty:
                fig = px.pie(empleados_depto, values='cantidad', names='departamento')
                fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(fig, width="stretch")

        with col2:
            st.markdown("**Salarios por puesto**")
            salarios_puesto = ejecutar_query("""
                SELECT puesto, COUNT(*) as cantidad,
                       ROUND(AVG(salario), 2) as salario_promedio
                FROM empleados
                GROUP BY puesto
            """)
            if not salarios_puesto.empty:
                st.dataframe(salarios_puesto, width="stretch", hide_index=True)

    with tab3:
        st.subheader("Análisis de tarifas")

        tarifas_resumen = ejecutar_query("""
            SELECT e.nombre, tipo_cliente,
                   tarifa_basica, tarifa_punta, tarifa_fuera_punta
            FROM tasas_tarifarias t
            JOIN empresas e ON t.empresa_id = e.id
            ORDER BY e.nombre, tipo_cliente
        """)

        if not tarifas_resumen.empty:
            st.dataframe(tarifas_resumen, width="stretch", hide_index=True)

# ============================================================================
# SECCIÓN: INFORMACIÓN
# ============================================================================

else:  # Información
    st.title(":material/info: Información de la base de datos")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ##### Estructura general

        **10 tablas principales:**
        - **empresas** — distribuidoras
        - **clientes** — usuarios del servicio
        - **facturas** — registros de facturación
        - **pagos** — pagos recibidos
        - **consumos_energia** — lecturas de medidores
        - **incidentes** — problemas técnicos
        - **reclamos** — quejas de clientes
        - **empleados** — personal de la empresa
        - **medidores** — equipos de medición
        - **tasas_tarifarias** — estructura de precios
        """)

    with col2:
        st.markdown("##### Características")
        st.markdown("""
:green-badge[21 índices] para optimizar consultas\\
:blue-badge[4 vistas] para reportes\\
:violet-badge[Foreign keys] integridad referencial\\
:orange-badge[24 registros] de datos de ejemplo\\
:green-badge[SQLite] base de datos integrada\\
:blue-badge[Relaciones 1\\:N] entre tablas
        """)

    st.header(":material/hub: Relaciones entre tablas")

    st.code("""
empresas (1) ──── (N) clientes
empresas (1) ──── (N) facturas
empresas (1) ──── (N) consumos_energia
empresas (1) ──── (N) incidentes
empresas (1) ──── (N) empleados
empresas (1) ──── (N) reclamos
empresas (1) ──── (N) tasas_tarifarias

clientes (1) ──── (N) facturas
clientes (1) ──── (N) consumos_energia
clientes (1) ──── (N) reclamos
clientes (1) ──── (N) medidores
clientes (1) ──── (N) pagos

facturas (1) ──── (N) pagos
    """, language=None)

    st.header(":material/visibility: Vistas disponibles")
    st.markdown("""
    - **vw_facturacion_resumen** — resumen de facturación por empresa
    - **vw_clientes_activos** — estado de clientes por empresa
    - **vw_consumo_energetico** — consumo de energía por cliente
    - **vw_incidentes_por_severidad** — incidentes agrupados por severidad
    """)

# ============================================================================
# FOOTER
# ============================================================================

st.caption("Base de datos relacional · Sector eléctrico ecuatoriano · Sistema integral EDCEE · 10 tablas · 13 relaciones · SQLite")
