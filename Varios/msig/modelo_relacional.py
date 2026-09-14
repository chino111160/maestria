# ============================================================================
# MODELO RELACIONAL COMPLETO - SECTOR ELÉCTRICO ECUATORIANO
# Definición de tablas, relaciones y esquema de base de datos
# ============================================================================

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sqlite3
from datetime import datetime

try:
    st.set_page_config(page_title="Modelo Relacional EDCEE", page_icon=":material/schema:", layout="wide")
except st.errors.StreamlitAPIException:
    pass  # ya configurado por el entrypoint de navegación (centro_control.py)

# ============================================================================
# DEFINICIÓN DEL MODELO RELACIONAL
# ============================================================================

MODELO_TABLAS = {
    "empresas": {
        "descripcion": "Empresas distribuidoras de energía",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "nombre": "VARCHAR(100) UNIQUE",
            "ubicacion": "VARCHAR(100)",
            "fecha_fundacion": "DATE",
            "personal_total": "INTEGER",
            "usuarios_conectados": "INTEGER"
        },
        "relaciones": ["← clientes.empresa_id", "← facturas.empresa_id", "← consumos_energia.empresa_id"]
    },
    
    "clientes": {
        "descripcion": "Clientes de las empresas eléctricas",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "nombre": "VARCHAR(150)",
            "tipo": "VARCHAR(50) [Residencial, Comercial, Industrial]",
            "ubicacion": "VARCHAR(100)",
            "consumo_mensual": "DECIMAL(10,2)",
            "estado": "VARCHAR(50) [Activo, Suspendido, Prospección]",
            "fecha_registro": "DATE"
        },
        "relaciones": ["→ empresas.id", "← facturas.cliente_id", "← consumos_energia.cliente_id", "← reclamos.cliente_id"]
    },
    
    "facturas": {
        "descripcion": "Registros de facturación y cobros",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "cliente_id": "INTEGER (FK → clientes.id)",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "fecha": "DATE",
            "monto_facturado": "DECIMAL(12,2)",
            "monto_pagado": "DECIMAL(12,2)",
            "estado": "VARCHAR(50) [Pagado, Pendiente, Vencido]",
            "dias_vencimiento": "INTEGER",
            "concepto_pago": "VARCHAR(200)"
        },
        "relaciones": ["→ clientes.id", "→ empresas.id", "← pagos.factura_id"]
    },
    
    "consumos_energia": {
        "descripcion": "Registro de consumo de energía por cliente",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "cliente_id": "INTEGER (FK → clientes.id)",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "fecha_lectura": "DATE",
            "kwh_consumidos": "DECIMAL(10,2)",
            "demanda_maxima_kw": "DECIMAL(10,2)",
            "tarifa_unitaria": "DECIMAL(6,4)",
            "energia_reactiva": "DECIMAL(10,2)"
        },
        "relaciones": ["→ clientes.id", "→ empresas.id"]
    },
    
    "incidentes": {
        "descripcion": "Incidentes técnicos y cortes de servicio",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "tipo": "VARCHAR(100) [Corte, Baja Tensión, Sobrecarga, Falla Equipo]",
            "descripcion": "TEXT",
            "fecha_inicio": "DATETIME",
            "fecha_cierre": "DATETIME",
            "duracion_minutos": "INTEGER",
            "clientes_afectados": "INTEGER",
            "severidad": "VARCHAR(50) [Baja, Media, Alta, Crítica]"
        },
        "relaciones": ["→ empresas.id", "← detalles_incidente.incidente_id"]
    },
    
    "empleados": {
        "descripcion": "Personal de las empresas",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "nombre": "VARCHAR(150)",
            "puesto": "VARCHAR(100)",
            "departamento": "VARCHAR(100)",
            "salario": "DECIMAL(10,2)",
            "fecha_ingreso": "DATE",
            "estado": "VARCHAR(50) [Activo, Inactivo]"
        },
        "relaciones": ["→ empresas.id"]
    },
    
    "pagos": {
        "descripcion": "Registro de pagos recibidos",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "factura_id": "INTEGER (FK → facturas.id)",
            "cliente_id": "INTEGER (FK → clientes.id)",
            "fecha_pago": "DATE",
            "monto_pagado": "DECIMAL(12,2)",
            "forma_pago": "VARCHAR(50) [Efectivo, Transferencia, Cheque, Tarjeta]",
            "numero_comprobante": "VARCHAR(50)"
        },
        "relaciones": ["→ facturas.id", "→ clientes.id"]
    },
    
    "reclamos": {
        "descripcion": "Reclamos y quejas de clientes",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "cliente_id": "INTEGER (FK → clientes.id)",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "tipo": "VARCHAR(100) [Facturación, Servicio Técnico, Atención Cliente]",
            "descripcion": "TEXT",
            "fecha_registro": "DATETIME",
            "fecha_resolucion": "DATETIME",
            "estado": "VARCHAR(50) [Abierto, En Proceso, Resuelto, Rechazado]",
            "resolucion": "TEXT"
        },
        "relaciones": ["→ clientes.id", "→ empresas.id"]
    },
    
    "medidores": {
        "descripcion": "Medidores de energía",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "cliente_id": "INTEGER (FK → clientes.id)",
            "numero_serie": "VARCHAR(50) UNIQUE",
            "tipo_medidor": "VARCHAR(50) [Analógico, Digital, Smart]",
            "marca": "VARCHAR(100)",
            "modelo": "VARCHAR(100)",
            "fecha_instalacion": "DATE",
            "fecha_calibracion": "DATE",
            "estado": "VARCHAR(50) [Operativo, Retirado, Dañado]"
        },
        "relaciones": ["→ clientes.id"]
    },
    
    "tasas_tarifarias": {
        "descripcion": "Estructura de tarifas por tipo de cliente",
        "campos": {
            "id": "INTEGER PRIMARY KEY",
            "empresa_id": "INTEGER (FK → empresas.id)",
            "tipo_cliente": "VARCHAR(50)",
            "tarifa_basica": "DECIMAL(6,4)",
            "tarifa_punta": "DECIMAL(6,4)",
            "tarifa_fuera_punta": "DECIMAL(6,4)",
            "fecha_vigencia": "DATE",
            "observaciones": "TEXT"
        },
        "relaciones": ["→ empresas.id"]
    }
}

# ============================================================================
# PANEL PRINCIPAL
# ============================================================================

st.title(":material/schema: Modelo relacional completo")
st.caption("Distribución y comercialización del sector eléctrico ecuatoriano", text_alignment="center")

# Tabs principales
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Definición de tablas", "Relaciones", "Diagrama ER", "Mapa estratégico", "SQL DDL"
])

# ============================================================================
# TAB 1: DEFINICIÓN DE TABLAS
# ============================================================================
with tab1:
    st.subheader("Definición detallada de tablas")

    for tabla, info in MODELO_TABLAS.items():
        with st.expander(f"Tabla: {tabla}", icon=":material/table_chart:"):
            st.markdown(f"**Descripción:** {info['descripcion']}")

            # Mostrar campos
            st.markdown("**Campos:**")
            campos_df = pd.DataFrame([
                {"Campo": k, "Tipo de Dato": v}
                for k, v in info['campos'].items()
            ])
            st.dataframe(campos_df, width="stretch", hide_index=True)

            # Mostrar relaciones
            if info['relaciones']:
                st.markdown("**Relaciones:** " + " · ".join(f"`{rel}`" for rel in info['relaciones']))

# ============================================================================
# TAB 2: RELACIONES ENTRE TABLAS
# ============================================================================
with tab2:
    st.subheader("Relaciones entre tablas")

    relaciones = [
        ("empresas", "clientes", "1:N", "Una empresa tiene muchos clientes"),
        ("empresas", "facturas", "1:N", "Una empresa genera muchas facturas"),
        ("empresas", "consumos_energia", "1:N", "Una empresa registra muchos consumos"),
        ("empresas", "incidentes", "1:N", "Una empresa puede tener muchos incidentes"),
        ("empresas", "empleados", "1:N", "Una empresa tiene muchos empleados"),
        ("empresas", "reclamos", "1:N", "Una empresa recibe muchos reclamos"),
        ("empresas", "tasas_tarifarias", "1:N", "Una empresa define varias tarifas"),
        ("clientes", "facturas", "1:N", "Un cliente recibe muchas facturas"),
        ("clientes", "consumos_energia", "1:N", "Un cliente tiene múltiples consumos"),
        ("clientes", "pagos", "1:N", "Un cliente realiza múltiples pagos"),
        ("clientes", "reclamos", "1:N", "Un cliente puede hacer varios reclamos"),
        ("clientes", "medidores", "1:N", "Un cliente puede tener varios medidores"),
        ("facturas", "pagos", "1:N", "Una factura puede recibir múltiples pagos"),
        ("medidores", "consumos_energia", "1:N", "Un medidor registra múltiples lecturas"),
    ]
    
    rel_df = pd.DataFrame(relaciones, columns=["Tabla 1", "Tabla 2", "Cardinalidad", "Descripción"])
    st.dataframe(rel_df, width="stretch", hide_index=True)
    
    # Matriz de relaciones
    st.markdown("**Matriz de relaciones:**")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("Relaciones 1:N — una entidad relacionada con muchas otras", icon=":material/call_split:")
    with col2:
        st.info("Foreign keys — claves foráneas que mantienen la integridad referencial", icon=":material/key:")
    with col3:
        st.info("Índices — creados en FK para optimizar consultas", icon=":material/speed:")

# ============================================================================
# TAB 3: DIAGRAMA ER
# ============================================================================
with tab3:
    st.subheader("Diagrama entidad-relación (ER)")

    # Diagrama visual usando plotly
    fig = go.Figure()
    
    # Posiciones de las tablas (X, Y)
    posiciones = {
        "empresas": (0, 0),
        "clientes": (-1, -1),
        "facturas": (0, -1),
        "pagos": (1, -1),
        "consumos_energia": (-1, -2),
        "incidentes": (0, -2),
        "reclamos": (1, -2),
        "empleados": (-2, 0),
        "medidores": (-2, -1),
        "tasas_tarifarias": (1, 0),
    }
    
    # Agregar nodos (tablas)
    for tabla, (x, y) in posiciones.items():
        campos_count = len(MODELO_TABLAS[tabla]['campos'])
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode='markers+text',
            marker=dict(size=60, color='#3498db', opacity=0.8, line=dict(width=2, color='#2c3e50')),
            text=[f"<b>{tabla}</b><br>({campos_count} campos)"],
            textposition="middle center",
            textfont=dict(size=9, color='white'),
            hovertext=tabla,
            name=tabla
        ))
    
    # Agregar relaciones (líneas)
    relaciones_visual = [
        ("empresas", "clientes"),
        ("empresas", "facturas"),
        ("empresas", "consumos_energia"),
        ("empresas", "incidentes"),
        ("empresas", "empleados"),
        ("empresas", "reclamos"),
        ("empresas", "tasas_tarifarias"),
        ("clientes", "facturas"),
        ("clientes", "consumos_energia"),
        ("clientes", "pagos"),
        ("clientes", "reclamos"),
        ("clientes", "medidores"),
        ("facturas", "pagos"),
    ]
    
    for tabla1, tabla2 in relaciones_visual:
        x1, y1 = posiciones[tabla1]
        x2, y2 = posiciones[tabla2]
        fig.add_trace(go.Scatter(
            x=[x1, x2],
            y=[y1, y2],
            mode='lines',
            line=dict(width=2, color='#e74c3c', dash='solid'),
            hoverinfo='skip',
            showlegend=False
        ))
    
    fig.update_layout(
        title="Diagrama Entidad-Relación",
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=40),
        plot_bgcolor='#f8f9fa',
        height=600,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    st.plotly_chart(fig, width="stretch")
    
    # Leyenda
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Nodos:** representan las tablas")
    with col2:
        st.markdown("**Líneas:** representan las relaciones (FK)")
    with col3:
        st.markdown("**Números:** cantidad de campos por tabla")

# ============================================================================
# TAB 4: MAPA ESTRATÉGICO
# ============================================================================
with tab4:
    st.subheader("Mapa estratégico · Balanced Scorecard")

    # Mapa estratégico
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### Perspectiva financiera
        **Tabla: empresas, facturas, pagos**
        - Ingresos operativos
        - Tasas de cobro
        - Cartera vencida
        - ROE y Liquidez
        
        ---
        
        ### Perspectiva de Clientes
        **Tabla: clientes, reclamos**
        - Satisfacción del cliente
        - Retención
        - Nuevos clientes
        - Resolución de reclamos
        """)
    
    with col2:
        st.markdown("""
        ### Perspectiva de Procesos Internos
        **Tabla: consumos_energia, incidentes, medidores**
        - Calidad del servicio
        - Disponibilidad
        - Pérdidas de energía
        - Tiempo de reparación
        
        ---
        
        ### Perspectiva de Aprendizaje
        **Tabla: empleados, capacitacion**
        - Capacitación del personal
        - Rotación de empleados
        - Retención de talento
        - Productividad
        """)

    # Diagrama del mapa estratégico
    fig = go.Figure()
    
    # Definir perspectivas y objetivos
    perspectivas = {
        "Financiera": {
            "y": 3,
            "objetivos": ["Ingresos", "Rentabilidad", "Liquidez"],
            "color": "#2ecc71"
        },
        "Clientes": {
            "y": 2,
            "objetivos": ["Satisfacción", "Retención", "Crecimiento"],
            "color": "#3498db"
        },
        "Procesos": {
            "y": 1,
            "objetivos": ["Calidad", "Eficiencia", "Innovación"],
            "color": "#f39c12"
        },
        "Aprendizaje": {
            "y": 0,
            "objetivos": ["Personal", "Tecnología", "Cultura"],
            "color": "#9b59b6"
        }
    }
    
    # Agregar perspectivas
    for i, (perspectiva, data) in enumerate(perspectivas.items()):
        y = data['y']
        color = data['color']
        
        # Cuadro de perspectiva
        fig.add_trace(go.Scatter(
            x=[0.5], y=[y],
            mode='markers+text',
            marker=dict(size=100, color=color, opacity=0.7),
            text=[f"<b>{perspectiva}</b>"],
            textposition="middle center",
            textfont=dict(size=10, color='white', weight='bold'),
            showlegend=False
        ))
        
        # Objetivos
        for j, objetivo in enumerate(data['objetivos']):
            x = 0.15 + (j * 0.35)
            fig.add_trace(go.Scatter(
                x=[x], y=[y],
                mode='markers+text',
                marker=dict(size=50, color=color, opacity=0.4),
                text=[objetivo],
                textposition="middle center",
                textfont=dict(size=8),
                showlegend=False
            ))
            
            # Línea de conexión
            fig.add_trace(go.Scatter(
                x=[x, 0.5], y=[y, y],
                mode='lines',
                line=dict(width=1, color=color, dash='dot'),
                showlegend=False
            ))
    
    fig.update_layout(
        title="Mapa Estratégico - Balanced Scorecard",
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=40),
        plot_bgcolor='#f8f9fa',
        height=500,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 1]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.5, 3.5])
    )
    
    st.plotly_chart(fig, width="stretch")

# ============================================================================
# TAB 5: SQL DDL
# ============================================================================
with tab5:
    st.subheader("SQL — Data Definition Language")
    
    sql_ddl = """-- ============================================================================
-- DDL - CREACIÓN DE TABLAS CON RELACIONES
-- ============================================================================

-- Tabla: EMPRESAS
CREATE TABLE empresas (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    ubicacion VARCHAR(100),
    fecha_fundacion DATE,
    personal_total INTEGER,
    usuarios_conectados INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla: CLIENTES
CREATE TABLE clientes (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    empresa_id INTEGER NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    tipo VARCHAR(50),
    ubicacion VARCHAR(100),
    consumo_mensual DECIMAL(10,2),
    estado VARCHAR(50),
    fecha_registro DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_empresa (empresa_id),
    INDEX idx_estado (estado)
);

-- Tabla: FACTURAS
CREATE TABLE facturas (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    cliente_id INTEGER NOT NULL,
    empresa_id INTEGER NOT NULL,
    fecha DATE NOT NULL,
    monto_facturado DECIMAL(12,2),
    monto_pagado DECIMAL(12,2),
    estado VARCHAR(50),
    dias_vencimiento INTEGER,
    concepto_pago VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_cliente (cliente_id),
    INDEX idx_empresa (empresa_id),
    INDEX idx_fecha (fecha)
);

-- Tabla: PAGOS
CREATE TABLE pagos (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    factura_id INTEGER NOT NULL,
    cliente_id INTEGER NOT NULL,
    fecha_pago DATE NOT NULL,
    monto_pagado DECIMAL(12,2),
    forma_pago VARCHAR(50),
    numero_comprobante VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (factura_id) REFERENCES facturas(id) ON DELETE CASCADE,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE,
    INDEX idx_factura (factura_id),
    INDEX idx_cliente (cliente_id)
);

-- Tabla: CONSUMOS_ENERGIA
CREATE TABLE consumos_energia (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    cliente_id INTEGER NOT NULL,
    empresa_id INTEGER NOT NULL,
    fecha_lectura DATE NOT NULL,
    kwh_consumidos DECIMAL(10,2),
    demanda_maxima_kw DECIMAL(10,2),
    tarifa_unitaria DECIMAL(6,4),
    energia_reactiva DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_cliente (cliente_id),
    INDEX idx_fecha (fecha_lectura)
);

-- Tabla: INCIDENTES
CREATE TABLE incidentes (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    empresa_id INTEGER NOT NULL,
    tipo VARCHAR(100),
    descripcion TEXT,
    fecha_inicio DATETIME,
    fecha_cierre DATETIME,
    duracion_minutos INTEGER,
    clientes_afectados INTEGER,
    severidad VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_empresa (empresa_id),
    INDEX idx_severidad (severidad)
);

-- Tabla: RECLAMOS
CREATE TABLE reclamos (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    cliente_id INTEGER NOT NULL,
    empresa_id INTEGER NOT NULL,
    tipo VARCHAR(100),
    descripcion TEXT,
    fecha_registro DATETIME,
    fecha_resolucion DATETIME,
    estado VARCHAR(50),
    resolucion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_cliente (cliente_id),
    INDEX idx_estado (estado)
);

-- Tabla: EMPLEADOS
CREATE TABLE empleados (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    empresa_id INTEGER NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    puesto VARCHAR(100),
    departamento VARCHAR(100),
    salario DECIMAL(10,2),
    fecha_ingreso DATE,
    estado VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_empresa (empresa_id),
    INDEX idx_departamento (departamento)
);

-- Tabla: MEDIDORES
CREATE TABLE medidores (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    cliente_id INTEGER NOT NULL,
    numero_serie VARCHAR(50) UNIQUE NOT NULL,
    tipo_medidor VARCHAR(50),
    marca VARCHAR(100),
    modelo VARCHAR(100),
    fecha_instalacion DATE,
    fecha_calibracion DATE,
    estado VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE,
    INDEX idx_cliente (cliente_id),
    INDEX idx_numero_serie (numero_serie)
);

-- Tabla: TASAS_TARIFARIAS
CREATE TABLE tasas_tarifarias (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    empresa_id INTEGER NOT NULL,
    tipo_cliente VARCHAR(50),
    tarifa_basica DECIMAL(6,4),
    tarifa_punta DECIMAL(6,4),
    tarifa_fuera_punta DECIMAL(6,4),
    fecha_vigencia DATE,
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT,
    INDEX idx_empresa (empresa_id)
);

-- ============================================================================
-- VISTAS ÚTILES
-- ============================================================================

CREATE VIEW vw_facturacion_resumen AS
SELECT 
    e.nombre as empresa,
    COUNT(f.id) as total_facturas,
    SUM(f.monto_facturado) as total_facturado,
    SUM(f.monto_pagado) as total_pagado,
    SUM(f.monto_facturado - f.monto_pagado) as cartera_vencida,
    ROUND(SUM(f.monto_pagado) / SUM(f.monto_facturado) * 100, 2) as tasa_cobro
FROM empresas e
LEFT JOIN facturas f ON e.id = f.empresa_id
GROUP BY e.id, e.nombre;

CREATE VIEW vw_clientes_activos AS
SELECT 
    e.nombre as empresa,
    COUNT(c.id) as total_clientes,
    COUNT(CASE WHEN c.estado = 'Activo' THEN 1 END) as clientes_activos,
    COUNT(CASE WHEN c.estado = 'Suspendido' THEN 1 END) as clientes_suspendidos
FROM empresas e
LEFT JOIN clientes c ON e.id = c.empresa_id
GROUP BY e.id, e.nombre;

-- ============================================================================
-- ÍNDICES PARA OPTIMIZACIÓN
-- ============================================================================

CREATE INDEX idx_facturas_estado ON facturas(estado);
CREATE INDEX idx_clientes_tipo ON clientes(tipo);
CREATE INDEX idx_consumos_kwh ON consumos_energia(kwh_consumidos);
CREATE INDEX idx_incidentes_fecha ON incidentes(fecha_inicio);
CREATE INDEX idx_reclamos_fecha ON reclamos(fecha_registro);
"""
    
    st.markdown("### Crear Tablas con este código SQL:")
    st.code(sql_ddl, language='sql')
    
    # Botón de descarga
    st.download_button(
        label="Descargar DDL SQL",
        icon=":material/download:",
        data=sql_ddl,
        file_name="modelo_relacional_edcee.sql",
        mime="text/plain"
    )

# ============================================================================
# FOOTER
# ============================================================================
st.caption("Modelo relacional completo · Diseño e implementación de base de datos para el sistema integral EDCEE · 10 tablas · 13 relaciones · Balanced Scorecard")
