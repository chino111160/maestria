-- ============================================================================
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
