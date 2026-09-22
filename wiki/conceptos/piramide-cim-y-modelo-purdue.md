---
tipo: concepto
modulo: [M8]
tags: [piramide-cim, modelo-purdue, isa-95, iec-62443]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Pirámide CIM y modelo Purdue

## Modelo de madurez de las redes industriales (4 etapas)

| Etapa | Qué pasa | Ejemplo en el banco |
|---|---|---|
| **1. Célula aislada** | Automatización a pie de máquina, cableado punto a punto, el dato no sale de la célula, coordinación humana | Controllino ejecutando el PID de velocidad de un motor, sin red — control local puro |
| **2. Planta interconectada (CIM)** | Las células se conectan entre sí y con PCs de planta; nace la comunicación industrial; aparecen buses de campo | Controllino + ESP32 PLC comparten RS-485, publican a un SCADA por Modbus TCP |
| **3. Empresa integrada** | La información de planta alimenta MES/ERP (producción, calidad, inventarios); se tocan OT e IT | El SCADA alimenta un MES simulado (Node-RED) sobre Ethernet TCP/IP; firewall como pasarela OT/IT |
| **4. Industria 4.0/IIoT** | Datos en tiempo casi real de extremo a extremo; gateways traducen OT↔IT; aparecen atajos campo→nube | ESP32 publica por WiFi/MQTT directo a la nube (Mosquitto/ThingsBoard) |

**Ninguna etapa borra a la anterior** — una planta moderna contiene las cuatro conviviendo.

## La pirámide CIM (Computer-Integrated Manufacturing) — 5 niveles

```
NIVEL 4 — ERP     finanzas, compras, ventas          (días-meses, volumen muy alto, tolerancia alta)
NIVEL 3 — MES     órdenes, calidad, trazabilidad      (horas-turnos)
NIVEL 2 — SUPERVISIÓN   SCADA/HMI: visualizar, alarmar, registrar   (segundos)
NIVEL 1 — CONTROL       PLC/PAC: ejecutar lazos y lógica            (decenas de ms)
NIVEL 0 — CAMPO         sensores/actuadores: medir y actuar         (µs-ms, volumen mínimo, tolerancia mínima)
```

**Al subir**: crecen el volumen por mensaje y la tolerancia al retardo. **Al bajar**: crecen la frecuencia y la exigencia de tiempo real. Familias de red por franja: **redes de empresa/fábrica** (ERP-MES, Ethernet-TCP/IP corporativo) · **redes de célula** (supervisión-coordinación, Ethernet industrial) · **redes de control/buses de campo** (control-campo, tiempo real estricto).

## El modelo Purdue (PERA, Williams 1992) — no es lo mismo que la pirámide CIM

Numera los niveles **0 a 5** y fija qué equipo/función vive en cada uno; base de **ISA-95/IEC 62264** (intercambio MES↔ERP) y **ISA/IEC 62443** (seguridad, zonas y conductos).

| Nivel Purdue | Qué vive ahí |
|---|---|
| 0 | Proceso físico: sensores, transmisores, actuadores |
| 1 | Control básico: PLC/RTU ejecutando lógica en tiempo real |
| 2 | Control supervisorio: SCADA, DCS, HMI |
| **3.5** | **IDMZ** (zona desmilitarizada industrial) — historiador espejo, salto de acceso remoto, broker de mensajería |
| 3 | Operaciones del sitio: MES, historiadores |
| 4 | Negocio del sitio: ERP, planificación |
| 5 | Red corporativa: correo, internet, TI de empresa |

**Regla práctica**: si alguien dice "nivel 3.5" o "IDMZ", está hablando de Purdue, no de la pirámide CIM.

## CIM vs. Purdue, criterio por criterio

| Criterio | Pirámide CIM | Modelo Purdue |
|---|---|---|
| Origen | Movimiento CIM, años 70-80 | PERA, Universidad de Purdue, 1992 |
| Naturaleza | Esquema conceptual/didáctico | Arquitectura de referencia formal |
| Niveles | 4, 5 o 6 según el autor, sin numeración fija | 0 a 5, más IDMZ (3.5) |
| Define | Qué función/dato hay en cada capa | Qué equipo hay en cada nivel y qué flujos se permiten |
| Normalización | Ninguna | Base de ISA-95/IEC 62264 e ISA-99/IEC 62443 |
| Para qué se usa | Enseñar/ordenar la arquitectura funcional | Segmentar la red, definir zonas y conductos |

**CIM describe funciones; Purdue delimita fronteras de red.**

## Por qué le importa a la ciberseguridad: zonas y conductos (IEC 62443)

La IDMZ materializa la regla de que planta y red corporativa **nunca se hablan directamente**. IEC 62443 no obliga a usar Purdue, pero toma su jerarquía como base: define **zonas** (activos agrupados por requisitos de seguridad comunes) y **conductos** (camino de comunicación permitido entre dos zonas, documentado, con reglas de filtrado explícitas). Dos equipos del mismo nivel Purdue pueden caer en zonas distintas.

## Actualización 2026: qué sigue en pie, qué se rompió

- **Sigue en pie**: el tráfico no fluye libre entre niveles; planta y corporativo se hablan solo por la IDMZ.
- **Se rompió**: el sensor IIoT publica directo a la nube; el proveedor entra en remoto al nivel 2; la virtualización borró las capas físicas (ya no hay un switch por nivel que dibuje la frontera — la frontera es lógica: VLANs, reglas de firewall virtual).
- **Respuesta de la industria**: **NAMUR Open Architecture (NOA)** — un segundo canal de monitoreo/optimización por OPC UA que expone datos de planta sin intervenir en el núcleo de control.
- Conclusión: Purdue en 2026 no es obsoleto, pero tampoco basta por sí solo — hay que reforzar la IDMZ, rediseñar la segmentación por zonas de impacto, e inventariar cada conducto (incluidos los no obvios).

## Fuentes

- [`M8_Informatica Industrial/Clase 2 - Piramide CIM y redes de control vs datos.pdf`](<../../M8_Informatica Industrial/Clase 2 - Piramide CIM y redes de control vs datos.pdf>) (bloques I-II)

## Ver también

[[redes-industriales-fundamentos]], [[redes-de-control-vs-redes-de-datos]], [[banco-de-control-ot-lab]]
