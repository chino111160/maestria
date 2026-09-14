# ============================================================================
# DASHBOARD DE GESTIÓN - AGREGAR DATOS A LA BD PERSISTENTE
# ============================================================================

import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

try:
    st.set_page_config(
        page_title="Gestión EDCEE",
        page_icon=":material/edit_note:",
        layout="wide"
    )
except st.errors.StreamlitAPIException:
    pass  # ya configurado por el entrypoint de navegación (centro_control.py)

BD_FILE = "edcee.db"

@st.cache_resource
def conectar_bd():
    """Conecta a la base de datos"""
    return sqlite3.connect(BD_FILE, check_same_thread=False)

@st.cache_data(ttl=30)
def _leer(query, params=()):
    conn = conectar_bd()
    return pd.read_sql_query(query, conn, params=params)

def ejecutar_query(query, params=(), commit=False):
    """Ejecuta una consulta SQL"""
    conn = conectar_bd()
    try:
        if commit:
            conn.execute(query, params)
            conn.commit()
            _leer.clear()
            return True
        else:
            return _leer(query, params)
    except Exception as e:
        st.error(f"Error: {e}", icon=":material/error:")
        return None if not commit else False

st.title(":material/edit_note: Sistema de gestión · EDCEE", text_alignment="center")
st.caption("Distribución y comercialización del sector eléctrico", text_alignment="center")

# ============================================================================
# MENÚ LATERAL
# ============================================================================

with st.sidebar:
    st.markdown("### Opciones")
    opcion = st.radio("Seleccionar operación:", [
        "Consultar datos",
        "Agregar cliente",
        "Agregar factura",
        "Registrar consumo",
        "Registrar medidor",
        "Reportar incidente",
        "Registrar reclamo",
        "Registrar pago"
    ])

# ============================================================================
# 1. CONSULTAR DATOS
# ============================================================================

if opcion == "Consultar datos":
    st.header(":material/search: Consultar base de datos")

    consulta_tipo = st.selectbox("Seleccionar tabla:", [
        "Empresas",
        "Clientes",
        "Facturas",
        "Consumos de Energía",
        "Incidentes",
        "Reclamos",
        "Pagos",
        "Medidores"
    ])
    
    limites = st.slider("Cantidad de registros a mostrar:", 5, 100, 20)
    
    if consulta_tipo == "Empresas":
        datos = ejecutar_query("SELECT * FROM empresas LIMIT ?", (limites,))
    elif consulta_tipo == "Clientes":
        datos = ejecutar_query("""
            SELECT c.id, c.nombre, e.nombre as empresa, c.tipo, c.estado, c.consumo_mensual 
            FROM clientes c
            JOIN empresas e ON c.empresa_id = e.id
            LIMIT ?
        """, (limites,))
    elif consulta_tipo == "Facturas":
        datos = ejecutar_query("""
            SELECT f.id, c.nombre as cliente, f.fecha, f.monto_facturado, f.monto_pagado, f.estado
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            LIMIT ?
        """, (limites,))
    elif consulta_tipo == "Consumos de Energía":
        datos = ejecutar_query("""
            SELECT ce.id, c.nombre as cliente, ce.fecha_lectura, ce.kwh_consumidos
            FROM consumos_energia ce
            JOIN clientes c ON ce.cliente_id = c.id
            LIMIT ?
        """, (limites,))
    elif consulta_tipo == "Incidentes":
        datos = ejecutar_query("SELECT * FROM incidentes LIMIT ?", (limites,))
    elif consulta_tipo == "Reclamos":
        datos = ejecutar_query("""
            SELECT r.id, c.nombre as cliente, r.tipo, r.estado, r.fecha_registro
            FROM reclamos r
            JOIN clientes c ON r.cliente_id = c.id
            LIMIT ?
        """, (limites,))
    elif consulta_tipo == "Pagos":
        datos = ejecutar_query("""
            SELECT p.id, c.nombre as cliente, f.fecha, p.monto_pagado, p.forma_pago
            FROM pagos p
            JOIN clientes c ON p.cliente_id = c.id
            JOIN facturas f ON p.factura_id = f.id
            LIMIT ?
        """, (limites,))
    elif consulta_tipo == "Medidores":
        datos = ejecutar_query("""
            SELECT m.id, c.nombre as cliente, m.numero_serie, m.tipo_medidor, m.estado
            FROM medidores m
            JOIN clientes c ON m.cliente_id = c.id
            LIMIT ?
        """, (limites,))
    
    if datos is not None and not datos.empty:
        st.dataframe(datos, width="stretch", hide_index=True)
        st.caption(f"{len(datos)} registros mostrados")
    else:
        st.warning("No hay datos disponibles", icon=":material/warning:")

# ============================================================================
# 2. AGREGAR CLIENTE
# ============================================================================

elif opcion == "Agregar cliente":
    st.header(":material/person_add: Registrar nuevo cliente")

    with st.form("form_cliente"):
        col1, col2 = st.columns(2)
        
        with col1:
            empresas_df = ejecutar_query("SELECT id, nombre FROM empresas ORDER BY nombre")
            empresa_id = st.selectbox(
                "Empresa:",
                empresas_df['id'].values if empresas_df is not None else [],
                format_func=lambda x: empresas_df[empresas_df['id']==x]['nombre'].values[0] if empresas_df is not None else ""
            )
            
            nombre = st.text_input("Nombre del Cliente:")
            
            tipo = st.selectbox("Tipo:", ["Residencial", "Comercial", "Industrial"])
        
        with col2:
            ubicacion = st.text_input("Ubicación:")
            
            consumo_mensual = st.number_input("Consumo Mensual (kWh):", min_value=0.0, step=10.0)
            
            estado = st.selectbox("Estado:", ["Activo", "Suspendido", "Prospección"])
        
        fecha_registro = datetime.now().strftime("%Y-%m-%d")
        
        if st.form_submit_button("Registrar cliente", icon=":material/save:"):
            resultado = ejecutar_query(
                """INSERT INTO clientes (empresa_id, nombre, tipo, ubicacion, consumo_mensual, estado, fecha_registro)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (empresa_id, nombre, tipo, ubicacion, consumo_mensual, estado, fecha_registro),
                commit=True
            )

            if resultado:
                st.toast("Cliente registrado correctamente", icon=":material/check_circle:")
                st.rerun()

# ============================================================================
# 3. AGREGAR FACTURA
# ============================================================================

elif opcion == "Agregar factura":
    st.header(":material/receipt_long: Registrar nueva factura")

    with st.form("form_factura"):
        clientes_df = ejecutar_query("""
            SELECT c.id, c.nombre, e.nombre as empresa
            FROM clientes c
            JOIN empresas e ON c.empresa_id = e.id
            ORDER BY c.nombre
        """)
        
        if clientes_df is not None and not clientes_df.empty:
            cliente_id = st.selectbox(
                "Cliente:",
                clientes_df['id'].values,
                format_func=lambda x: f"{clientes_df[clientes_df['id']==x]['nombre'].values[0]} - {clientes_df[clientes_df['id']==x]['empresa'].values[0]}"
            )
            
            # Obtener empresa_id del cliente
            cursor = conectar_bd().cursor()
            cursor.execute("SELECT empresa_id FROM clientes WHERE id = ?", (cliente_id,))
            empresa_id = cursor.fetchone()[0]
            
            col1, col2 = st.columns(2)
            
            with col1:
                fecha = st.date_input("Fecha de Factura:")
                monto_facturado = st.number_input("Monto Facturado ($):", min_value=0.0, step=0.01)
            
            with col2:
                monto_pagado = st.number_input("Monto Pagado ($):", min_value=0.0, max_value=monto_facturado, step=0.01)
                estado = st.selectbox("Estado:", ["Pagada", "Pendiente", "Atrasada"])
            
            concepto = st.text_input("Concepto de Pago:", value="Consumo de energía")
            
            if st.form_submit_button("Registrar factura", icon=":material/save:"):
                resultado = ejecutar_query(
                    """INSERT INTO facturas (cliente_id, empresa_id, fecha, monto_facturado, monto_pagado, estado, concepto_pago)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (cliente_id, empresa_id, fecha.isoformat(), monto_facturado, monto_pagado, estado, concepto),
                    commit=True
                )

                if resultado:
                    st.toast("Factura registrada correctamente", icon=":material/check_circle:")
                    st.rerun()

# ============================================================================
# 4. REGISTRAR CONSUMO
# ============================================================================

elif opcion == "Registrar consumo":
    st.header(":material/bolt: Registrar consumo de energía")

    with st.form("form_consumo"):
        clientes_df = ejecutar_query("""
            SELECT c.id, c.nombre, e.id as empresa_id
            FROM clientes c
            JOIN empresas e ON c.empresa_id = e.id
            ORDER BY c.nombre
        """)
        
        if clientes_df is not None and not clientes_df.empty:
            cliente_id = st.selectbox(
                "Cliente:",
                clientes_df['id'].values,
                format_func=lambda x: clientes_df[clientes_df['id']==x]['nombre'].values[0]
            )
            
            empresa_id = clientes_df[clientes_df['id']==cliente_id]['empresa_id'].values[0]
            
            col1, col2 = st.columns(2)
            
            with col1:
                fecha_lectura = st.date_input("Fecha de Lectura:")
                kwh_consumidos = st.number_input("kWh Consumidos:", min_value=0.0, step=0.1)
            
            with col2:
                demanda_maxima = st.number_input("Demanda Máxima (kW):", min_value=0.0, step=0.1)
                tarifa_unitaria = st.number_input("Tarifa Unitaria ($/kWh):", min_value=0.0, step=0.001, value=0.12)
            
            energia_reactiva = st.number_input("Energía Reactiva (kVAR):", min_value=0.0, step=0.1)
            
            if st.form_submit_button("Registrar consumo", icon=":material/save:"):
                resultado = ejecutar_query(
                    """INSERT INTO consumos_energia (cliente_id, empresa_id, fecha_lectura, kwh_consumidos, demanda_maxima_kw, tarifa_unitaria, energia_reactiva)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (cliente_id, empresa_id, fecha_lectura.isoformat(), kwh_consumidos, demanda_maxima, tarifa_unitaria, energia_reactiva),
                    commit=True
                )

                if resultado:
                    st.toast("Consumo registrado correctamente", icon=":material/check_circle:")
                    st.rerun()

# ============================================================================
# 5. REGISTRAR MEDIDOR
# ============================================================================

elif opcion == "Registrar medidor":
    st.header(":material/speed: Registrar medidor")

    with st.form("form_medidor"):
        clientes_df = ejecutar_query("SELECT id, nombre FROM clientes ORDER BY nombre")
        
        if clientes_df is not None and not clientes_df.empty:
            cliente_id = st.selectbox(
                "Cliente:",
                clientes_df['id'].values,
                format_func=lambda x: clientes_df[clientes_df['id']==x]['nombre'].values[0]
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                numero_serie = st.text_input("Número de Serie:")
                tipo_medidor = st.selectbox("Tipo:", ["Monofásico", "Trifásico", "Simple"])
                marca = st.selectbox("Marca:", ["Landis+Gyr", "Siemens", "ABB", "Otra"])
            
            with col2:
                modelo = st.text_input("Modelo:")
                fecha_instalacion = st.date_input("Fecha de Instalación:")
                fecha_calibracion = st.date_input("Fecha de Calibración:")
            
            estado = st.selectbox("Estado:", ["Activo", "Inactivo", "Defectuoso"])
            
            if st.form_submit_button("Registrar medidor", icon=":material/save:"):
                resultado = ejecutar_query(
                    """INSERT INTO medidores (cliente_id, numero_serie, tipo_medidor, marca, modelo, fecha_instalacion, fecha_calibracion, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (cliente_id, numero_serie, tipo_medidor, marca, modelo, fecha_instalacion.isoformat(), fecha_calibracion.isoformat(), estado),
                    commit=True
                )

                if resultado:
                    st.toast("Medidor registrado correctamente", icon=":material/check_circle:")
                    st.rerun()

# ============================================================================
# 6. REPORTAR INCIDENTE
# ============================================================================

elif opcion == "Reportar incidente":
    st.header(":material/report: Reportar incidente técnico")

    with st.form("form_incidente"):
        empresas_df = ejecutar_query("SELECT id, nombre FROM empresas ORDER BY nombre")
        
        empresa_id = st.selectbox(
            "Empresa:",
            empresas_df['id'].values if empresas_df is not None else [],
            format_func=lambda x: empresas_df[empresas_df['id']==x]['nombre'].values[0] if empresas_df is not None else ""
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            tipo = st.selectbox("Tipo de Incidente:", [
                "Corte de servicio", "Baja tensión", "Sobrecarga", 
                "Daño en línea", "Falla de transformador"
            ])
            
            fecha_inicio = st.datetime_input("Fecha/Hora de Inicio:")
        
        with col2:
            fecha_cierre = st.datetime_input("Fecha/Hora de Cierre:")
            clientes_afectados = st.number_input("Clientes Afectados:", min_value=0, step=1)
        
        severidad = st.selectbox("Severidad:", ["Baja", "Media", "Alta", "Crítica"])
        descripcion = st.text_area("Descripción del Incidente:")
        
        if st.form_submit_button("Registrar incidente", icon=":material/save:"):
            resultado = ejecutar_query(
                """INSERT INTO incidentes (empresa_id, tipo, descripcion, fecha_inicio, fecha_cierre, duracion_minutos, clientes_afectados, severidad)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (empresa_id, tipo, descripcion, fecha_inicio.isoformat(), fecha_cierre.isoformat(),
                 int((fecha_cierre - fecha_inicio).total_seconds() / 60), clientes_afectados, severidad),
                commit=True
            )

            if resultado:
                st.toast("Incidente registrado correctamente", icon=":material/check_circle:")
                st.rerun()

# ============================================================================
# 7. REGISTRAR RECLAMO
# ============================================================================

elif opcion == "Registrar reclamo":
    st.header(":material/campaign: Registrar reclamo")

    with st.form("form_reclamo"):
        clientes_df = ejecutar_query("""
            SELECT c.id, c.nombre, e.id as empresa_id
            FROM clientes c
            JOIN empresas e ON c.empresa_id = e.id
            ORDER BY c.nombre
        """)
        
        if clientes_df is not None and not clientes_df.empty:
            cliente_id = st.selectbox(
                "Cliente:",
                clientes_df['id'].values,
                format_func=lambda x: clientes_df[clientes_df['id']==x]['nombre'].values[0]
            )
            
            empresa_id = clientes_df[clientes_df['id']==cliente_id]['empresa_id'].values[0]
            
            tipo = st.selectbox("Tipo de Reclamo:", [
                "Facturación", "Calidad de servicio", "Atención al cliente",
                "Error de medición", "Corte indebido"
            ])
            
            descripcion = st.text_area("Descripción del Reclamo:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fecha_registro = st.date_input("Fecha de Registro:")
                estado = st.selectbox("Estado:", ["Abierto", "En resolución", "Cerrado"])
            
            with col2:
                fecha_resolucion = st.date_input("Fecha de Resolución (si aplica):")
                resolucion = st.text_area("Resolución:", height=80)
            
            if st.form_submit_button("Registrar reclamo", icon=":material/save:"):
                resultado = ejecutar_query(
                    """INSERT INTO reclamos (cliente_id, empresa_id, tipo, descripcion, fecha_registro, fecha_resolucion, estado, resolucion)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (cliente_id, empresa_id, tipo, descripcion, fecha_registro.isoformat(),
                     fecha_resolucion.isoformat() if estado == "Cerrado" else None, estado, resolucion if resolucion else None),
                    commit=True
                )

                if resultado:
                    st.toast("Reclamo registrado correctamente", icon=":material/check_circle:")
                    st.rerun()

# ============================================================================
# 8. REGISTRAR PAGO
# ============================================================================

elif opcion == "Registrar pago":
    st.header(":material/credit_card: Registrar pago")

    with st.form("form_pago"):
        facturas_df = ejecutar_query("""
            SELECT f.id, c.nombre as cliente, f.fecha, f.monto_facturado - COALESCE(f.monto_pagado, 0) as pendiente
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            WHERE f.estado IN ('Pendiente', 'Atrasada')
            ORDER BY f.fecha
        """)
        
        if facturas_df is not None and not facturas_df.empty:
            factura_id = st.selectbox(
                "Factura Pendiente:",
                facturas_df['id'].values,
                format_func=lambda x: f"{facturas_df[facturas_df['id']==x]['cliente'].values[0]} - ${facturas_df[facturas_df['id']==x]['pendiente'].values[0]:.2f}"
            )
            
            # Obtener cliente_id y monto
            cursor = conectar_bd().cursor()
            cursor.execute("SELECT cliente_id, monto_facturado FROM facturas WHERE id = ?", (factura_id,))
            cliente_id, monto_facturado = cursor.fetchone()
            
            col1, col2 = st.columns(2)
            
            with col1:
                fecha_pago = st.date_input("Fecha de Pago:")
                monto_pagado = st.number_input("Monto Pagado ($):", min_value=0.0, max_value=float(monto_facturado), step=0.01)
            
            with col2:
                forma_pago = st.selectbox("Forma de Pago:", ["Efectivo", "Transferencia", "Cheque", "Tarjeta"])
                numero_comprobante = st.text_input("Número de Comprobante:")
            
            if st.form_submit_button("Registrar pago", icon=":material/save:"):
                resultado = ejecutar_query(
                    """INSERT INTO pagos (factura_id, cliente_id, fecha_pago, monto_pagado, forma_pago, numero_comprobante)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (factura_id, cliente_id, fecha_pago.isoformat(), monto_pagado, forma_pago, numero_comprobante),
                    commit=True
                )

                if resultado:
                    st.toast("Pago registrado correctamente", icon=":material/check_circle:")
                    st.rerun()

st.caption("Sistema de gestión EDCEE · Base de datos persistente")
