# ============================================================================
# POBLADOR DE RELACIONES - EDCEE
# Script para agregar datos relacionados a las tablas existentes
# ============================================================================

import sqlite3
from datetime import datetime, timedelta
import random
import numpy as np

BD_FILE = "edcee.db"

def conectar_bd():
    """Conecta a la BD"""
    return sqlite3.connect(BD_FILE)

def poblar_relaciones():
    """Agrega datos relacionados a las tablas"""
    conn = conectar_bd()
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📊 POBLADOR DE RELACIONES - BASE DE DATOS EDCEE")
    print("="*60)
    
    try:
        # ====================================================================
        # 1. AGREGAR MEDIDORES (relacionados con clientes)
        # ====================================================================
        print("\n📝 Insertando Medidores...")
        
        cursor.execute("SELECT id FROM clientes LIMIT 20")
        clientes = cursor.fetchall()
        
        medidores = []
        for idx, (cliente_id,) in enumerate(clientes, 1):
            medidores.append((
                cliente_id,
                f"MED-{10000+idx:05d}",
                random.choice(['Monofásico', 'Trifásico', 'Simple']),
                random.choice(['Landis+Gyr', 'Siemens', 'ABB']),
                f"Model-{random.randint(100, 999)}",
                f"2022-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
                f"2023-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
                'Activo' if random.random() > 0.1 else 'Inactivo'
            ))
        
        cursor.executemany(
            "INSERT INTO medidores (cliente_id, numero_serie, tipo_medidor, marca, modelo, fecha_instalacion, fecha_calibracion, estado) VALUES (?,?,?,?,?,?,?,?)",
            medidores
        )
        conn.commit()
        print(f"   ✅ {len(medidores)} medidores agregados")
        
        # ====================================================================
        # 2. AGREGAR FACTURAS (relacionadas con clientes y empresas)
        # ====================================================================
        print("\n📝 Insertando Facturas...")
        
        cursor.execute("SELECT id, empresa_id FROM clientes LIMIT 50")
        clientes_facturas = cursor.fetchall()
        
        facturas = []
        factura_id = 1
        base_date = datetime(2024, 1, 1)
        
        for cliente_id, empresa_id in clientes_facturas:
            # Crear 6 facturas por cliente (últimos 6 meses)
            for mes in range(6):
                fecha = (base_date + timedelta(days=30*mes)).strftime('%Y-%m-%d')
                monto_facturado = round(random.uniform(50, 500), 2)
                
                facturas.append((
                    cliente_id,
                    empresa_id,
                    fecha,
                    monto_facturado,
                    round(monto_facturado * 0.85, 2),  # monto_pagado
                    random.choice(['Pagada', 'Pendiente', 'Atrasada']),
                    random.randint(15, 60),  # dias_vencimiento
                    f"Consumo de energía mes {mes+1}"  # concepto_pago
                ))
                factura_id += 1
        
        cursor.executemany(
            """INSERT INTO facturas 
            (cliente_id, empresa_id, fecha, monto_facturado, monto_pagado, estado, dias_vencimiento, concepto_pago) 
            VALUES (?,?,?,?,?,?,?,?)""",
            facturas
        )
        conn.commit()
        print(f"   ✅ {len(facturas)} facturas agregadas")
        
        # ====================================================================
        # 3. AGREGAR PAGOS (relacionados con facturas y clientes)
        # ====================================================================
        print("\n📝 Insertando Pagos...")
        
        cursor.execute("SELECT id FROM facturas WHERE estado IN ('Pagada', 'Atrasada') LIMIT 100")
        facturas_pagadas = cursor.fetchall()
        
        pagos = []
        pago_id = 1
        
        for (factura_id,) in facturas_pagadas:
            # Obtener cliente y monto de la factura
            cursor.execute("SELECT cliente_id, monto_facturado FROM facturas WHERE id = ?", (factura_id,))
            resultado = cursor.fetchone()
            if resultado:
                cliente_id, monto = resultado
                
                fecha_pago = (base_date + timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d')
                monto_pago = round(monto * random.uniform(0.8, 1.0), 2)
                
                pagos.append((
                    factura_id,
                    cliente_id,
                    fecha_pago,
                    monto_pago,
                    random.choice(['Efectivo', 'Transferencia', 'Cheque', 'Tarjeta']),
                    f"CP-{random.randint(100000, 999999)}"
                ))
                pago_id += 1
        
        cursor.executemany(
            """INSERT INTO pagos 
            (factura_id, cliente_id, fecha_pago, monto_pagado, forma_pago, numero_comprobante) 
            VALUES (?,?,?,?,?,?)""",
            pagos
        )
        conn.commit()
        print(f"   ✅ {len(pagos)} pagos agregados")
        
        # ====================================================================
        # 4. AGREGAR CONSUMOS DE ENERGÍA (relacionados con clientes)
        # ====================================================================
        print("\n📝 Insertando Consumos de Energía...")
        
        cursor.execute("SELECT id, empresa_id FROM clientes LIMIT 30")
        clientes_consumo = cursor.fetchall()
        
        consumos = []
        consumo_id = 1
        
        for cliente_id, empresa_id in clientes_consumo:
            # Crear consumos para últimos 6 meses
            for mes in range(6):
                fecha_lectura = (base_date + timedelta(days=30*mes)).strftime('%Y-%m-%d')
                kwh = round(random.uniform(50, 1500), 2)
                
                consumos.append((
                    cliente_id,
                    empresa_id,
                    fecha_lectura,
                    kwh,  # kwh_consumidos
                    round(random.uniform(5, 50), 2),  # demanda_maxima_kw
                    round(random.uniform(0.05, 0.15), 4),  # tarifa_unitaria
                    round(random.uniform(5, 50), 2)  # energia_reactiva
                ))
                consumo_id += 1
        
        cursor.executemany(
            """INSERT INTO consumos_energia 
            (cliente_id, empresa_id, fecha_lectura, kwh_consumidos, demanda_maxima_kw, tarifa_unitaria, energia_reactiva) 
            VALUES (?,?,?,?,?,?,?)""",
            consumos
        )
        conn.commit()
        print(f"   ✅ {len(consumos)} registros de consumo agregados")
        
        # ====================================================================
        # 5. AGREGAR INCIDENTES TÉCNICOS (relacionados con empresas)
        # ====================================================================
        print("\n📝 Insertando Incidentes Técnicos...")
        
        incidentes = []
        incidente_id = 1
        tipos_incidentes = ['Corte de servicio', 'Baja tensión', 'Sobrecarga', 'Daño en línea', 'Falla de transformador']
        severidades = ['Baja', 'Media', 'Alta', 'Crítica']
        
        for empresa_id in [1, 2, 3]:
            for _ in range(15):
                fecha_inicio = (base_date + timedelta(days=random.randint(1, 180))).isoformat()
                duracion = random.randint(5, 480)
                fecha_cierre = (base_date + timedelta(days=random.randint(1, 180), minutes=duracion)).isoformat()
                
                incidentes.append((
                    empresa_id,
                    random.choice(tipos_incidentes),
                    f"Incidente #{incidente_id}: Descripción técnica del evento",
                    fecha_inicio,
                    fecha_cierre,
                    duracion,
                    random.randint(50, 5000),
                    random.choice(severidades)
                ))
                incidente_id += 1
        
        cursor.executemany(
            """INSERT INTO incidentes 
            (empresa_id, tipo, descripcion, fecha_inicio, fecha_cierre, duracion_minutos, clientes_afectados, severidad) 
            VALUES (?,?,?,?,?,?,?,?)""",
            incidentes
        )
        conn.commit()
        print(f"   ✅ {len(incidentes)} incidentes agregados")
        
        # ====================================================================
        # 6. AGREGAR RECLAMOS (relacionados con clientes)
        # ====================================================================
        print("\n📝 Insertando Reclamos...")
        
        cursor.execute("SELECT id, empresa_id FROM clientes LIMIT 25")
        clientes_reclamos = cursor.fetchall()
        
        reclamos = []
        reclamo_id = 1
        tipos_reclamos = ['Facturación', 'Calidad de servicio', 'Atención al cliente', 'Error de medición', 'Corte indebido']
        
        for cliente_id, empresa_id in clientes_reclamos:
            for _ in range(random.randint(0, 3)):
                fecha_registro = (base_date + timedelta(days=random.randint(1, 180))).isoformat()
                fecha_resolucion = (base_date + timedelta(days=random.randint(1, 180), hours=random.randint(24, 720))).isoformat()
                
                reclamos.append((
                    cliente_id,
                    empresa_id,
                    random.choice(tipos_reclamos),
                    f"Reclamo #{reclamo_id}: Descripción detallada del reclamo presentado",
                    fecha_registro,
                    fecha_resolucion if random.random() > 0.4 else None,
                    random.choice(['Abierto', 'En resolución', 'Cerrado']),
                    "Resuelto conforme a políticas de atención" if random.random() > 0.5 else None
                ))
                reclamo_id += 1
        
        cursor.executemany(
            """INSERT INTO reclamos 
            (cliente_id, empresa_id, tipo, descripcion, fecha_registro, fecha_resolucion, estado, resolucion) 
            VALUES (?,?,?,?,?,?,?,?)""",
            reclamos
        )
        conn.commit()
        print(f"   ✅ {len(reclamos)} reclamos agregados")
        
        # ====================================================================
        # 7. MOSTRAR ESTADÍSTICAS
        # ====================================================================
        print("\n" + "="*60)
        print("📊 ESTADÍSTICAS FINALES")
        print("="*60)
        
        tablas = {
            'empresas': None,
            'clientes': None,
            'medidores': None,
            'facturas': None,
            'pagos': None,
            'consumos_energia': None,
            'incidentes': None,
            'reclamos': None,
            'empleados': None,
            'tasas_tarifarias': None
        }
        
        for tabla in tablas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            tablas[tabla] = count
        
        total = sum(tablas.values())
        
        for tabla, count in tablas.items():
            print(f"   • {tabla:20} → {count:5} registros")
        
        print("="*60)
        print(f"   📦 TOTAL: {total} registros")
        print("="*60)
        
        # ====================================================================
        # 8. VALIDAR RELACIONES
        # ====================================================================
        print("\n✅ VALIDACIÓN DE RELACIONES")
        print("-"*60)
        
        # Facturas con clientes válidos
        cursor.execute("""
            SELECT COUNT(*) FROM facturas f 
            WHERE NOT EXISTS (SELECT 1 FROM clientes c WHERE c.id = f.cliente_id)
        """)
        huérfanas = cursor.fetchone()[0]
        print(f"   • Facturas huérfanas: {huérfanas}")
        
        # Pagos con facturas válidas
        cursor.execute("""
            SELECT COUNT(*) FROM pagos p 
            WHERE NOT EXISTS (SELECT 1 FROM facturas f WHERE f.id = p.factura_id)
        """)
        huérfanos = cursor.fetchone()[0]
        print(f"   • Pagos huérfanos: {huérfanos}")
        
        # Consumos con clientes válidos
        cursor.execute("""
            SELECT COUNT(*) FROM consumos_energia ce 
            WHERE NOT EXISTS (SELECT 1 FROM clientes c WHERE c.id = ce.cliente_id)
        """)
        huérfanos_consumo = cursor.fetchone()[0]
        print(f"   • Consumos huérfanos: {huérfanos_consumo}")
        
        print("\n✨ ¡Datos relacionales poblados correctamente!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    poblar_relaciones()
