#!/usr/bin/env python3
# ============================================================================
# SCRIPT PARA CREAR TABLAS DEL MODELO RELACIONAL
# Sector Eléctrico Ecuatoriano (EDCEE)
# ============================================================================

import sqlite3
import sys
import textwrap
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

BD_FILE = "edcee.db"

# Sentencias SQL para crear las tablas
TABLAS_SQL = [
    # Tabla: EMPRESAS
    """CREATE TABLE IF NOT EXISTS empresas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre VARCHAR(100) UNIQUE NOT NULL,
        ubicacion VARCHAR(100),
        fecha_fundacion DATE,
        personal_total INTEGER,
        usuarios_conectados INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",

    # Tabla: CLIENTES
    """CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        empresa_id INTEGER NOT NULL,
        nombre VARCHAR(150) NOT NULL,
        tipo VARCHAR(50),
        ubicacion VARCHAR(100),
        consumo_mensual DECIMAL(10,2),
        estado VARCHAR(50),
        fecha_registro DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )""",

    # Tabla: FACTURAS
    """CREATE TABLE IF NOT EXISTS facturas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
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
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )""",

    # Tabla: PAGOS
    """CREATE TABLE IF NOT EXISTS pagos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        factura_id INTEGER NOT NULL,
        cliente_id INTEGER NOT NULL,
        fecha_pago DATE NOT NULL,
        monto_pagado DECIMAL(12,2),
        forma_pago VARCHAR(50),
        numero_comprobante VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (factura_id) REFERENCES facturas(id) ON DELETE CASCADE,
        FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
    )""",

    # Tabla: CONSUMOS_ENERGIA
    """CREATE TABLE IF NOT EXISTS consumos_energia (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        empresa_id INTEGER NOT NULL,
        fecha_lectura DATE NOT NULL,
        kwh_consumidos DECIMAL(10,2),
        demanda_maxima_kw DECIMAL(10,2),
        tarifa_unitaria DECIMAL(6,4),
        energia_reactiva DECIMAL(10,2),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE,
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )""",

    # Tabla: INCIDENTES
    """CREATE TABLE IF NOT EXISTS incidentes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        empresa_id INTEGER NOT NULL,
        tipo VARCHAR(100),
        descripcion TEXT,
        fecha_inicio DATETIME,
        fecha_cierre DATETIME,
        duracion_minutos INTEGER,
        clientes_afectados INTEGER,
        severidad VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )""",

    # Tabla: RECLAMOS
    """CREATE TABLE IF NOT EXISTS reclamos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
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
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )""",

    # Tabla: EMPLEADOS
    """CREATE TABLE IF NOT EXISTS empleados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        empresa_id INTEGER NOT NULL,
        nombre VARCHAR(150) NOT NULL,
        puesto VARCHAR(100),
        departamento VARCHAR(100),
        salario DECIMAL(10,2),
        fecha_ingreso DATE,
        estado VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )""",

    # Tabla: MEDIDORES
    """CREATE TABLE IF NOT EXISTS medidores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        numero_serie VARCHAR(50) UNIQUE NOT NULL,
        tipo_medidor VARCHAR(50),
        marca VARCHAR(100),
        modelo VARCHAR(100),
        fecha_instalacion DATE,
        fecha_calibracion DATE,
        estado VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
    )""",

    # Tabla: TASAS_TARIFARIAS
    """CREATE TABLE IF NOT EXISTS tasas_tarifarias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        empresa_id INTEGER NOT NULL,
        tipo_cliente VARCHAR(50),
        tarifa_basica DECIMAL(6,4),
        tarifa_punta DECIMAL(6,4),
        tarifa_fuera_punta DECIMAL(6,4),
        fecha_vigencia DATE,
        observaciones TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE RESTRICT
    )"""
]

# Índices para optimización
INDICES_SQL = [
    "CREATE INDEX IF NOT EXISTS idx_clientes_empresa ON clientes(empresa_id)",
    "CREATE INDEX IF NOT EXISTS idx_clientes_estado ON clientes(estado)",
    "CREATE INDEX IF NOT EXISTS idx_facturas_cliente ON facturas(cliente_id)",
    "CREATE INDEX IF NOT EXISTS idx_facturas_empresa ON facturas(empresa_id)",
    "CREATE INDEX IF NOT EXISTS idx_facturas_fecha ON facturas(fecha)",
    "CREATE INDEX IF NOT EXISTS idx_facturas_estado ON facturas(estado)",
    "CREATE INDEX IF NOT EXISTS idx_pagos_factura ON pagos(factura_id)",
    "CREATE INDEX IF NOT EXISTS idx_pagos_cliente ON pagos(cliente_id)",
    "CREATE INDEX IF NOT EXISTS idx_consumos_cliente ON consumos_energia(cliente_id)",
    "CREATE INDEX IF NOT EXISTS idx_consumos_fecha ON consumos_energia(fecha_lectura)",
    "CREATE INDEX IF NOT EXISTS idx_incidentes_empresa ON incidentes(empresa_id)",
    "CREATE INDEX IF NOT EXISTS idx_incidentes_severidad ON incidentes(severidad)",
    "CREATE INDEX IF NOT EXISTS idx_incidentes_fecha ON incidentes(fecha_inicio)",
    "CREATE INDEX IF NOT EXISTS idx_reclamos_cliente ON reclamos(cliente_id)",
    "CREATE INDEX IF NOT EXISTS idx_reclamos_estado ON reclamos(estado)",
    "CREATE INDEX IF NOT EXISTS idx_reclamos_fecha ON reclamos(fecha_registro)",
    "CREATE INDEX IF NOT EXISTS idx_empleados_empresa ON empleados(empresa_id)",
    "CREATE INDEX IF NOT EXISTS idx_empleados_departamento ON empleados(departamento)",
    "CREATE INDEX IF NOT EXISTS idx_medidores_cliente ON medidores(cliente_id)",
    "CREATE INDEX IF NOT EXISTS idx_medidores_serie ON medidores(numero_serie)",
    "CREATE INDEX IF NOT EXISTS idx_tasas_empresa ON tasas_tarifarias(empresa_id)"
]

# Vistas para consultas útiles
VISTAS_SQL = [
    """CREATE VIEW IF NOT EXISTS vw_facturacion_resumen AS
    SELECT 
        e.nombre as empresa,
        COUNT(f.id) as total_facturas,
        SUM(f.monto_facturado) as total_facturado,
        SUM(f.monto_pagado) as total_pagado,
        SUM(f.monto_facturado - f.monto_pagado) as cartera_vencida,
        ROUND(CAST(SUM(f.monto_pagado) AS FLOAT) / CAST(SUM(f.monto_facturado) AS FLOAT) * 100, 2) as tasa_cobro
    FROM empresas e
    LEFT JOIN facturas f ON e.id = f.empresa_id
    GROUP BY e.id, e.nombre""",

    """CREATE VIEW IF NOT EXISTS vw_clientes_activos AS
    SELECT 
        e.nombre as empresa,
        COUNT(c.id) as total_clientes,
        COUNT(CASE WHEN c.estado = 'Activo' THEN 1 END) as clientes_activos,
        COUNT(CASE WHEN c.estado = 'Suspendido' THEN 1 END) as clientes_suspendidos
    FROM empresas e
    LEFT JOIN clientes c ON e.id = c.empresa_id
    GROUP BY e.id, e.nombre""",

    """CREATE VIEW IF NOT EXISTS vw_consumo_energetico AS
    SELECT 
        e.nombre as empresa,
        c.nombre as cliente,
        ce.fecha_lectura,
        ce.kwh_consumidos,
        ce.demanda_maxima_kw,
        ce.kwh_consumidos * ce.tarifa_unitaria as costo_estimado
    FROM consumos_energia ce
    JOIN clientes c ON ce.cliente_id = c.id
    JOIN empresas e ON ce.empresa_id = e.id
    ORDER BY ce.fecha_lectura DESC""",

    """CREATE VIEW IF NOT EXISTS vw_incidentes_por_severidad AS
    SELECT 
        e.nombre as empresa,
        i.severidad,
        COUNT(i.id) as cantidad_incidentes,
        AVG(i.duracion_minutos) as duracion_promedio_min,
        SUM(i.clientes_afectados) as clientes_totales_afectados
    FROM incidentes i
    JOIN empresas e ON i.empresa_id = e.id
    GROUP BY e.id, e.nombre, i.severidad"""
]

# ============================================================================
# DATOS DE EJEMPLO PARA POBLAR LAS TABLAS
# ============================================================================

DATOS_EJEMPLO = {
    "empresas": [
        ("CENTROSUR", "Cuenca", "2008-01-15", 850, 42500),
        ("EEACA", "Manta", "2010-06-20", 650, 38000),
        ("EERSSA", "Riobamba", "2005-03-10", 720, 45000),
    ],
    
    "clientes": [
        (1, "Cliente Residencial 001", "Residencial", "Zona 1", 150.50, "Activo", "2023-01-15"),
        (1, "Cliente Comercial 001", "Comercial", "Zona 2", 850.75, "Activo", "2023-02-20"),
        (1, "Cliente Industrial 001", "Industrial", "Zona 3", 3500.00, "Activo", "2023-03-10"),
        (2, "Cliente Residencial 002", "Residencial", "Zona 4", 180.30, "Activo", "2023-04-05"),
        (2, "Cliente Comercial 002", "Comercial", "Zona 5", 920.60, "Suspendido", "2023-05-12"),
        (3, "Cliente Residencial 003", "Residencial", "Zona 6", 165.40, "Activo", "2023-06-18"),
        (3, "Cliente Industrial 002", "Industrial", "Zona 7", 4200.00, "Activo", "2023-07-22"),
    ],
    
    "tasas_tarifarias": [
        (1, "Residencial", 0.12, 0.18, 0.10, "2026-01-01", "Tarifa residencial enero 2026"),
        (1, "Comercial", 0.15, 0.22, 0.12, "2026-01-01", "Tarifa comercial enero 2026"),
        (1, "Industrial", 0.10, 0.16, 0.08, "2026-01-01", "Tarifa industrial enero 2026"),
        (2, "Residencial", 0.13, 0.19, 0.11, "2026-01-01", "Tarifa residencial enero 2026"),
        (2, "Comercial", 0.16, 0.23, 0.13, "2026-01-01", "Tarifa comercial enero 2026"),
        (3, "Residencial", 0.11, 0.17, 0.09, "2026-01-01", "Tarifa residencial enero 2026"),
        (3, "Industrial", 0.09, 0.15, 0.07, "2026-01-01", "Tarifa industrial enero 2026"),
    ],
    
    "empleados": [
        (1, "Juan García", "Gerente", "Administrativo", 3500.00, "2015-03-15", "Activo"),
        (1, "María López", "Técnico", "Técnica", 1800.00, "2018-06-20", "Activo"),
        (1, "Carlos Rodríguez", "Analista", "Comercial", 2000.00, "2020-01-10", "Activo"),
        (2, "Ana Martínez", "Gerente", "Administrativo", 3200.00, "2016-02-14", "Activo"),
        (2, "Pedro Sánchez", "Técnico", "Técnica", 1750.00, "2019-05-20", "Activo"),
        (3, "Laura Fernández", "Coordinadora", "Comercial", 2100.00, "2017-11-08", "Activo"),
        (3, "Diego López", "Operario", "Operativa", 1600.00, "2021-07-15", "Activo"),
    ],
}

# ============================================================================
# FUNCIONES PRINCIPALES
# ============================================================================

def conectar_bd(bd_file):
    """Conecta a la base de datos SQLite"""
    try:
        conn = sqlite3.connect(bd_file)
        print(f"✅ Conexión establecida con: {bd_file}")
        return conn
    except sqlite3.Error as e:
        print(f"❌ Error al conectar: {e}")
        sys.exit(1)

def crear_tablas(conn, tablas_sql):
    """Crea todas las tablas"""
    cursor = conn.cursor()
    tablas_creadas = 0
    
    print("\n" + "="*60)
    print("📊 CREANDO TABLAS")
    print("="*60)
    
    for i, tabla_sql in enumerate(tablas_sql, 1):
        try:
            cursor.execute(tabla_sql)
            # Extraer nombre de la tabla
            nombre_tabla = tabla_sql.split("TABLE IF NOT EXISTS")[1].split("(")[0].strip()
            print(f"  ✅ Tabla {i}: {nombre_tabla}")
            tablas_creadas += 1
        except sqlite3.Error as e:
            print(f"  ❌ Error en tabla {i}: {e}")
    
    conn.commit()
    print(f"\n✅ Total de tablas creadas: {tablas_creadas}/{len(tablas_sql)}")
    return tablas_creadas

def crear_indices(conn, indices_sql):
    """Crea los índices para optimización"""
    cursor = conn.cursor()
    indices_creados = 0
    
    print("\n" + "="*60)
    print("🔍 CREANDO ÍNDICES")
    print("="*60)
    
    for i, indice_sql in enumerate(indices_sql, 1):
        try:
            cursor.execute(indice_sql)
            nombre_indice = indice_sql.split("INDEX IF NOT EXISTS")[1].split("ON")[0].strip()
            print(f"  ✅ Índice {i}: {nombre_indice}")
            indices_creados += 1
        except sqlite3.Error as e:
            print(f"  ⚠️  Índice {i}: {e}")
    
    conn.commit()
    print(f"\n✅ Total de índices creados: {indices_creados}/{len(indices_sql)}")
    return indices_creados

def crear_vistas(conn, vistas_sql):
    """Crea las vistas"""
    cursor = conn.cursor()
    vistas_creadas = 0
    
    print("\n" + "="*60)
    print("👁️  CREANDO VISTAS")
    print("="*60)
    
    for i, vista_sql in enumerate(vistas_sql, 1):
        try:
            cursor.execute(vista_sql)
            nombre_vista = vista_sql.split("VIEW IF NOT EXISTS")[1].split("AS")[0].strip()
            print(f"  ✅ Vista {i}: {nombre_vista}")
            vistas_creadas += 1
        except sqlite3.Error as e:
            print(f"  ❌ Error en vista {i}: {e}")
    
    conn.commit()
    print(f"\n✅ Total de vistas creadas: {vistas_creadas}/{len(vistas_sql)}")
    return vistas_creadas

def poblar_datos(conn, datos_ejemplo):
    """Puebla las tablas con datos de ejemplo"""
    cursor = conn.cursor()
    registros_insertados = 0
    
    print("\n" + "="*60)
    print("📝 POBLANDO DATOS DE EJEMPLO")
    print("="*60)
    
    # Insertar empresas
    try:
        for empresa in datos_ejemplo["empresas"]:
            cursor.execute("""
                INSERT INTO empresas (nombre, ubicacion, fecha_fundacion, personal_total, usuarios_conectados)
                VALUES (?, ?, ?, ?, ?)
            """, empresa)
        conn.commit()
        print(f"  ✅ Empresas: {len(datos_ejemplo['empresas'])} registros")
        registros_insertados += len(datos_ejemplo["empresas"])
    except sqlite3.Error as e:
        print(f"  ❌ Error en empresas: {e}")
    
    # Insertar clientes
    try:
        for cliente in datos_ejemplo["clientes"]:
            cursor.execute("""
                INSERT INTO clientes (empresa_id, nombre, tipo, ubicacion, consumo_mensual, estado, fecha_registro)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, cliente)
        conn.commit()
        print(f"  ✅ Clientes: {len(datos_ejemplo['clientes'])} registros")
        registros_insertados += len(datos_ejemplo["clientes"])
    except sqlite3.Error as e:
        print(f"  ❌ Error en clientes: {e}")
    
    # Insertar empleados
    try:
        for empleado in datos_ejemplo["empleados"]:
            cursor.execute("""
                INSERT INTO empleados (empresa_id, nombre, puesto, departamento, salario, fecha_ingreso, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, empleado)
        conn.commit()
        print(f"  ✅ Empleados: {len(datos_ejemplo['empleados'])} registros")
        registros_insertados += len(datos_ejemplo["empleados"])
    except sqlite3.Error as e:
        print(f"  ❌ Error en empleados: {e}")
    
    # Insertar tasas tarifarias
    try:
        for tasa in datos_ejemplo["tasas_tarifarias"]:
            cursor.execute("""
                INSERT INTO tasas_tarifarias (empresa_id, tipo_cliente, tarifa_basica, tarifa_punta, tarifa_fuera_punta, fecha_vigencia, observaciones)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, tasa)
        conn.commit()
        print(f"  ✅ Tasas Tarifarias: {len(datos_ejemplo['tasas_tarifarias'])} registros")
        registros_insertados += len(datos_ejemplo["tasas_tarifarias"])
    except sqlite3.Error as e:
        print(f"  ❌ Error en tasas tarifarias: {e}")
    
    print(f"\n✅ Total de registros insertados: {registros_insertados}")
    return registros_insertados

def obtener_estadisticas(conn):
    """Obtiene estadísticas de las tablas creadas"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📊 ESTADÍSTICAS DE BASE DE DATOS")
    print("="*60)
    
    tablas = ["empresas", "clientes", "facturas", "pagos", "consumos_energia", 
              "incidentes", "reclamos", "empleados", "medidores", "tasas_tarifarias"]
    
    total_registros = 0
    for tabla in tablas:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            total_registros += count
            print(f"  • {tabla:20} → {count:4} registros")
        except sqlite3.Error:
            pass
    
    print(f"\n✅ Total de registros en BD: {total_registros}")
    return total_registros

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def ddl_sqlite():
    """Script DDL completo (SQLite) construido desde TABLAS_SQL, INDICES_SQL y VISTAS_SQL.

    Es la unica fuente del esquema: lo usan la pagina Modelo relacional (descarga) y
    modelo_relacional_edcee.sql (se regenera con `python crear_tablas.py --ddl`).
    """
    def limpio(sql):
        lineas = sql.strip().splitlines()
        cuerpo = textwrap.dedent("\n".join(lineas[1:])).splitlines()
        return "\n".join([lineas[0].rstrip()] + [l.rstrip() for l in cuerpo])

    partes = [
        "-- ============================================================================",
        "-- DDL EDCEE (SQLite). Generado desde crear_tablas.py; no editar a mano.",
        "-- Ejecutar con: sqlite3 edcee.db < modelo_relacional_edcee.sql",
        "-- ============================================================================",
        "",
        "-- SQLite no aplica las claves foraneas salvo que se active en cada conexion",
        "PRAGMA foreign_keys = ON;",
        "",
        "-- ----------------------------- TABLAS -----------------------------------",
    ]
    partes += [limpio(s) + ";\n" for s in TABLAS_SQL]
    partes += ["-- ----------------------------- INDICES ----------------------------------"]
    partes += [limpio(s) + ";" for s in INDICES_SQL]
    partes += ["", "-- ----------------------------- VISTAS -----------------------------------"]
    partes += [limpio(s) + ";\n" for s in VISTAS_SQL]
    return "\n".join(partes).rstrip() + "\n"


def main():
    """Función principal"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "   🔧 CREADOR DE MODELO RELACIONAL - EDCEE   ".center(58) + "║")
    print("║" + "   Sector Eléctrico Ecuatoriano".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    # Conectar a BD
    conn = conectar_bd(BD_FILE)
    
    # Crear tablas
    tablas_creadas = crear_tablas(conn, TABLAS_SQL)
    
    # Crear índices
    indices_creados = crear_indices(conn, INDICES_SQL)
    
    # Crear vistas
    vistas_creadas = crear_vistas(conn, VISTAS_SQL)
    
    # Poblar datos
    registros_insertados = poblar_datos(conn, DATOS_EJEMPLO)
    
    # Estadísticas
    total_registros = obtener_estadisticas(conn)
    
    # Resumen final
    print("\n" + "="*60)
    print("✅ PROCESO COMPLETADO EXITOSAMENTE")
    print("="*60)
    print(f"  📊 Tablas creadas:        {tablas_creadas}")
    print(f"  🔍 Índices creados:       {indices_creados}")
    print(f"  👁️  Vistas creadas:        {vistas_creadas}")
    print(f"  📝 Registros insertados:  {registros_insertados}")
    print(f"  📦 Total en BD:           {total_registros}")
    print(f"  💾 Archivo BD:            {BD_FILE}")
    print("="*60)
    print("\n✨ ¡La base de datos está lista para usar!\n")
    
    # Cerrar conexión
    conn.close()

if __name__ == "__main__":
    if "--ddl" in sys.argv:
        with open("modelo_relacional_edcee.sql", "w", encoding="utf-8", newline="\n") as f:
            f.write(ddl_sqlite())
        print("modelo_relacional_edcee.sql regenerado desde TABLAS_SQL/INDICES_SQL/VISTAS_SQL")
    else:
        main()
