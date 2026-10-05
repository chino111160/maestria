-- ============================================================================
-- DDL EDCEE (SQLite). Generado desde crear_tablas.py; no editar a mano.
-- Ejecutar con: sqlite3 edcee.db < modelo_relacional_edcee.sql
-- ============================================================================

-- SQLite no aplica las claves foraneas salvo que se active en cada conexion
PRAGMA foreign_keys = ON;

-- ----------------------------- TABLAS -----------------------------------
CREATE TABLE IF NOT EXISTS empresas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    ubicacion VARCHAR(100),
    fecha_fundacion DATE,
    personal_total INTEGER,
    usuarios_conectados INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS clientes (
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
);

CREATE TABLE IF NOT EXISTS facturas (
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
);

CREATE TABLE IF NOT EXISTS pagos (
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
);

CREATE TABLE IF NOT EXISTS consumos_energia (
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
);

CREATE TABLE IF NOT EXISTS incidentes (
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
);

CREATE TABLE IF NOT EXISTS reclamos (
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
);

CREATE TABLE IF NOT EXISTS empleados (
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
);

CREATE TABLE IF NOT EXISTS medidores (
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
);

CREATE TABLE IF NOT EXISTS tasas_tarifarias (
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
);

-- ----------------------------- INDICES ----------------------------------
CREATE INDEX IF NOT EXISTS idx_clientes_empresa ON clientes(empresa_id);
CREATE INDEX IF NOT EXISTS idx_clientes_estado ON clientes(estado);
CREATE INDEX IF NOT EXISTS idx_facturas_cliente ON facturas(cliente_id);
CREATE INDEX IF NOT EXISTS idx_facturas_empresa ON facturas(empresa_id);
CREATE INDEX IF NOT EXISTS idx_facturas_fecha ON facturas(fecha);
CREATE INDEX IF NOT EXISTS idx_facturas_estado ON facturas(estado);
CREATE INDEX IF NOT EXISTS idx_pagos_factura ON pagos(factura_id);
CREATE INDEX IF NOT EXISTS idx_pagos_cliente ON pagos(cliente_id);
CREATE INDEX IF NOT EXISTS idx_consumos_cliente ON consumos_energia(cliente_id);
CREATE INDEX IF NOT EXISTS idx_consumos_fecha ON consumos_energia(fecha_lectura);
CREATE INDEX IF NOT EXISTS idx_incidentes_empresa ON incidentes(empresa_id);
CREATE INDEX IF NOT EXISTS idx_incidentes_severidad ON incidentes(severidad);
CREATE INDEX IF NOT EXISTS idx_incidentes_fecha ON incidentes(fecha_inicio);
CREATE INDEX IF NOT EXISTS idx_reclamos_cliente ON reclamos(cliente_id);
CREATE INDEX IF NOT EXISTS idx_reclamos_estado ON reclamos(estado);
CREATE INDEX IF NOT EXISTS idx_reclamos_fecha ON reclamos(fecha_registro);
CREATE INDEX IF NOT EXISTS idx_empleados_empresa ON empleados(empresa_id);
CREATE INDEX IF NOT EXISTS idx_empleados_departamento ON empleados(departamento);
CREATE INDEX IF NOT EXISTS idx_medidores_cliente ON medidores(cliente_id);
CREATE INDEX IF NOT EXISTS idx_medidores_serie ON medidores(numero_serie);
CREATE INDEX IF NOT EXISTS idx_tasas_empresa ON tasas_tarifarias(empresa_id);

-- ----------------------------- VISTAS -----------------------------------
CREATE VIEW IF NOT EXISTS vw_facturacion_resumen AS
SELECT
    e.nombre as empresa,
    COUNT(f.id) as total_facturas,
    SUM(f.monto_facturado) as total_facturado,
    SUM(f.monto_pagado) as total_pagado,
    SUM(f.monto_facturado - f.monto_pagado) as cartera_vencida,
    ROUND(CAST(SUM(f.monto_pagado) AS FLOAT) / CAST(SUM(f.monto_facturado) AS FLOAT) * 100, 2) as tasa_cobro
FROM empresas e
LEFT JOIN facturas f ON e.id = f.empresa_id
GROUP BY e.id, e.nombre;

CREATE VIEW IF NOT EXISTS vw_clientes_activos AS
SELECT
    e.nombre as empresa,
    COUNT(c.id) as total_clientes,
    COUNT(CASE WHEN c.estado = 'Activo' THEN 1 END) as clientes_activos,
    COUNT(CASE WHEN c.estado = 'Suspendido' THEN 1 END) as clientes_suspendidos
FROM empresas e
LEFT JOIN clientes c ON e.id = c.empresa_id
GROUP BY e.id, e.nombre;

CREATE VIEW IF NOT EXISTS vw_consumo_energetico AS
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
ORDER BY ce.fecha_lectura DESC;

CREATE VIEW IF NOT EXISTS vw_incidentes_por_severidad AS
SELECT
    e.nombre as empresa,
    i.severidad,
    COUNT(i.id) as cantidad_incidentes,
    AVG(i.duracion_minutos) as duracion_promedio_min,
    SUM(i.clientes_afectados) as clientes_totales_afectados
FROM incidentes i
JOIN empresas e ON i.empresa_id = e.id
GROUP BY e.id, e.nombre, i.severidad;
