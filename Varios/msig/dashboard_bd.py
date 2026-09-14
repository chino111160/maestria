# ============================================================================
# DASHBOARD PRINCIPAL - EDCEE CON BD PERSISTENTE
# Sistema integrado con base de datos relacional SQLite
# ============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

try:
    st.set_page_config(
        page_title="Dashboard Principal EDCEE",
        page_icon=":material/bolt:",
        layout="wide",
        initial_sidebar_state="expanded"
    )
except st.errors.StreamlitAPIException:
    pass  # ya configurado por el entrypoint de navegación (centro_control.py)

BD_FILE = "edcee.db"

# ============================================================================
# CONEXIÓN A BD
# ============================================================================

@st.cache_resource
def conectar_bd():
    """Conecta a la base de datos persistente"""
    conn = sqlite3.connect(BD_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

@st.cache_data(ttl=30)
def ejecutar_query(query, params=()):
    """Ejecuta una consulta SQL"""
    try:
        conn = conectar_bd()
        df = pd.read_sql_query(query, conn, params=params)
        return df
    except Exception as e:
        st.error(f"Error en consulta: {e}", icon=":material/error:")
        return pd.DataFrame()

# ============================================================================
# HEADER
# ============================================================================

st.title(":material/bolt: Dashboard principal · EDCEE", text_alignment="center")
st.caption("Distribución y comercialización del sector eléctrico", text_alignment="center")

# ============================================================================
# SECCIÓN: INDICADORES PRINCIPALES
# ============================================================================

st.header(":material/dashboard: Indicadores principales")

empresas = ejecutar_query("SELECT COUNT(*) as count FROM empresas")['count'].values[0]
clientes = ejecutar_query("SELECT COUNT(*) as count FROM clientes")['count'].values[0]
facturas = ejecutar_query("SELECT COUNT(*) as count FROM facturas")['count'].values[0]
facturado = ejecutar_query("SELECT ROUND(SUM(monto_facturado), 2) as total FROM facturas")['total'].values[0]
consumos = ejecutar_query("SELECT COUNT(*) as count FROM consumos_energia")['count'].values[0]
total_kwh = ejecutar_query("SELECT ROUND(SUM(kwh_consumidos), 0) as total FROM consumos_energia")['total'].values[0]

with st.container(horizontal=True):
    st.metric("Empresas", empresas, border=True)
    st.metric("Clientes", clientes, border=True)
    st.metric("Facturas", facturas, f"${facturado:,.2f} facturado", delta_color="off", border=True)
    st.metric("Consumo total", f"{total_kwh:,.0f} kWh", f"{consumos} lecturas", delta_color="off", border=True)

# ============================================================================
# SECCIÓN: ANÁLISIS DE FACTURACIÓN
# ============================================================================

st.header(":material/payments: Análisis de facturación")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Por empresa**")
    facturacion_empresa = ejecutar_query("""
        SELECT 
            e.nombre,
            COUNT(f.id) as facturas,
            ROUND(SUM(f.monto_facturado), 2) as total_facturado,
            ROUND(SUM(f.monto_pagado), 2) as total_pagado,
            ROUND(100 * SUM(f.monto_pagado) / SUM(f.monto_facturado), 1) as tasa_cobro
        FROM empresas e
        LEFT JOIN facturas f ON e.id = f.empresa_id
        GROUP BY e.id
    """)
    
    if not facturacion_empresa.empty:
        fig = px.bar(facturacion_empresa, x='nombre', y='total_facturado', 
                     color='tasa_cobro', hover_data=['facturas', 'total_pagado'],
                     labels={'nombre': 'Empresa', 'total_facturado': 'Total Facturado ($)'},
                     color_continuous_scale='RdYlGn')
        st.plotly_chart(fig, width="stretch")
        
        st.dataframe(facturacion_empresa, width="stretch", hide_index=True)

with col2:
    st.markdown("**Estado de facturas**")
    estado_facturas = ejecutar_query("""
        SELECT estado, COUNT(*) as cantidad, ROUND(SUM(monto_facturado), 2) as total
        FROM facturas
        GROUP BY estado
    """)

    if not estado_facturas.empty:
        fig = px.pie(estado_facturas, values='cantidad', names='estado',
                    color_discrete_map={'Pagada': '#1e8e5a', 'Atrasada': '#e74c3c', 'Pendiente': '#f39c12'})
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, width="stretch")

# ============================================================================
# SECCIÓN: ANÁLISIS DE CONSUMO
# ============================================================================

st.header(":material/bolt: Análisis de consumo energético")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Consumo por empresa**")
    consumo_empresa = ejecutar_query("""
        SELECT 
            e.nombre,
            ROUND(SUM(ce.kwh_consumidos), 2) as kwh_total,
            COUNT(DISTINCT ce.cliente_id) as clientes
        FROM empresas e
        LEFT JOIN consumos_energia ce ON e.id = ce.empresa_id
        GROUP BY e.id
    """)
    
    if not consumo_empresa.empty:
        fig = px.bar(consumo_empresa, x='nombre', y='kwh_total', color='clientes',
                    labels={'nombre': 'Empresa', 'kwh_total': 'kWh Consumidos'},
                    color_continuous_scale='Blues')
        st.plotly_chart(fig, width="stretch")

with col2:
    st.markdown("**Tendencia de consumo**")
    consumo_tiempo = ejecutar_query("""
        SELECT
            fecha_lectura,
            ROUND(SUM(kwh_consumidos), 2) as total_kwh
        FROM consumos_energia
        GROUP BY fecha_lectura
        ORDER BY fecha_lectura
    """)

    if not consumo_tiempo.empty:
        st.line_chart(consumo_tiempo, x='fecha_lectura', y='total_kwh')

# ============================================================================
# SECCIÓN: INCIDENTES Y RECLAMOS
# ============================================================================

st.header(":material/warning: Incidentes y reclamos")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Incidentes por severidad**")
    incidentes_sev = ejecutar_query("""
        SELECT severidad, COUNT(*) as cantidad
        FROM incidentes
        GROUP BY severidad
    """)

    if not incidentes_sev.empty:
        fig = px.pie(incidentes_sev, values='cantidad', names='severidad',
                    color_discrete_map={'Crítica': '#e74c3c', 'Alta': '#e67e22', 'Media': '#f39c12', 'Baja': '#1e8e5a'})
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, width="stretch")

with col2:
    st.markdown("**Reclamos por tipo**")
    reclamos_tipo = ejecutar_query("""
        SELECT tipo, COUNT(*) as cantidad, COUNT(CASE WHEN estado = 'Cerrado' THEN 1 END) as resueltos
        FROM reclamos
        GROUP BY tipo
    """)

    if not reclamos_tipo.empty:
        st.bar_chart(reclamos_tipo, x='tipo', y='cantidad')

with col3:
    st.markdown("**Estadísticas**")
    total_incidentes = ejecutar_query("SELECT COUNT(*) as count FROM incidentes")['count'].values[0]
    total_reclamos = ejecutar_query("SELECT COUNT(*) as count FROM reclamos")['count'].values[0]
    reclamos_abiertos = ejecutar_query("SELECT COUNT(*) as count FROM reclamos WHERE estado = 'Abierto'")['count'].values[0]
    st.metric("Total incidentes", total_incidentes, border=True)
    st.metric("Reclamos abiertos", reclamos_abiertos, f"de {total_reclamos} totales", delta_color="off", border=True)

# ============================================================================
# SECCIÓN: CLIENTE TOP
# ============================================================================

st.header(":material/group: Clientes destacados")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Top clientes por facturación**")
    top_clientes = ejecutar_query("""
        SELECT 
            c.nombre,
            e.nombre as empresa,
            COUNT(f.id) as facturas,
            ROUND(SUM(f.monto_facturado), 2) as total_facturado
        FROM clientes c
        LEFT JOIN empresas e ON c.empresa_id = e.id
        LEFT JOIN facturas f ON c.id = f.cliente_id
        GROUP BY c.id
        ORDER BY total_facturado DESC
        LIMIT 10
    """)
    
    if not top_clientes.empty:
        st.dataframe(top_clientes, width="stretch", hide_index=True)

with col2:
    st.markdown("**Top clientes por consumo**")
    top_consumo = ejecutar_query("""
        SELECT 
            c.nombre,
            e.nombre as empresa,
            ROUND(SUM(ce.kwh_consumidos), 2) as total_kwh
        FROM clientes c
        LEFT JOIN empresas e ON c.empresa_id = e.id
        LEFT JOIN consumos_energia ce ON c.id = ce.cliente_id
        GROUP BY c.id
        ORDER BY total_kwh DESC
        LIMIT 10
    """)
    
    if not top_consumo.empty:
        st.dataframe(top_consumo, width="stretch", hide_index=True)

# ============================================================================
# SECCIÓN: INFORMACIÓN
# ============================================================================

with st.expander("Información de la base de datos", icon=":material/info:"):
    bd_info = ejecutar_query("""
        SELECT COUNT(*) as registros FROM (
            SELECT 1 FROM empresas UNION ALL
            SELECT 2 FROM clientes UNION ALL
            SELECT 3 FROM facturas UNION ALL
            SELECT 4 FROM consumos_energia UNION ALL
            SELECT 5 FROM incidentes UNION ALL
            SELECT 6 FROM reclamos
        )
    """)
    with st.container(horizontal=True):
        st.metric("Total de registros", bd_info['registros'].values[0], border=True)
        st.metric("Archivo", "edcee.db", border=True)
        st.metric("Tipo", "SQLite", border=True)

st.caption("Sistema integral EDCEE · Sector eléctrico ecuatoriano · Dashboard principal")
