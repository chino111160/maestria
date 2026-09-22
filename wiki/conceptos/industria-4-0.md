---
tipo: concepto
modulo: [M8]
tags: [industria-4.0, iiot, edge-computing, mqtt]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Industria 4.0 e IIoT

## Cuatro revoluciones industriales

| # | Año | Tecnología | Comunicación |
|---|---|---|---|
| 1.0 Mecanización | 1784 | Máquina de vapor, telar mecánico | Ninguna red |
| 2.0 Electrificación | 1870 | Electricidad, línea de montaje | Señales eléctricas y relés (lógica cableada) |
| 3.0 Automatización | 1969 | Electrónica, PLC, robots | Lazo 4-20mA, RS-232/485, buses de campo (Modbus 1979) |
| 4.0 Conexión | 2011 | Sistemas ciberfísicos, IIoT, nube | Ethernet industrial, OPC UA, MQTT |

Las tres primeras se definen por la energía o la lógica; **la cuarta se define por la conexión** — el objeto de estudio de este módulo.

## Definición

**Industria 4.0**: la fábrica cuyos activos físicos están representados y conectados digitalmente — producción flexible, monitoreo continuo, decisiones basadas en datos. Su concepto técnico central: **CPS (sistema ciberfísico)** — el proceso físico y su representación digital operando conectados, unidos por la red industrial.

## Tecnologías habilitadoras

- **IIoT** (Internet Industrial de las Cosas) — el equipo de planta (no el celular) se conecta y reporta, con requisitos industriales de robustez/determinismo/seguridad.
- **Edge computing** — procesar junto a la máquina: filtrar, agregar, decidir antes de enviar a la nube (menos tráfico, menos latencia, el lazo crítico nunca depende de internet).
- **Nube** — histórico, analítica, dashboards, modelos de IA.
- **MQTT** — mensajería pub/sub ligera, estándar de facto de la telemetría IIoT.
- **Gateways** — traducen entre el mundo legado (RS-485, buses de campo) y el mundo IP (WiFi, Ethernet, nube) — la pieza que hace viable digitalizar plantas existentes sin reemplazarlas.

**Decisión de arquitectura clave de la I4.0**: qué se procesa en el borde (edge) y qué sube a la nube.

## Arquitectura IIoT (4 eslabones)

```
COSAS (sensores/actuadores) → NODO DE FRONTERA (edge: PLC/gateway) → TI EN PREMISAS (SCADA, historiadores) → NUBE (dashboards, IA, acceso remoto)
```

Cada enlace es una red distinta a diseñar: cosas→edge = buses de campo; edge→premisas = Ethernet industrial; premisas→nube = IP/MQTT.

## Caso real: gateway para PLC legado (DataLights, Cuenca)

Un PLC legado (S7-200, décadas en producción, protocolos serie) se integra sin tocarlo: un **gateway** lo lee por Modbus RS-485/OPC y publica hacia el mundo IP (WiFi/MQTT) → nube/dashboard. **Digitalizar no exige reemplazar** — la industria no se rediseña desde cero.

## Comprar vs. construir

| Comprar (llave en mano) | Construir (desarrollo propio) |
|---|---|
| Despliegue rápido, soporte del proveedor | Se ajusta exactamente al proceso |
| Menor riesgo técnico inicial | El conocimiento queda en casa |
| Licencias recurrentes, *lock-in* | Exige tiempo y equipo capacitado |

Postura del curso: **construir**, con hardware abierto y protocolos estándar — "solo quien entiende lo que hay debajo puede evaluar con criterio lo que le venden".

## Casos reales ecuatorianos (DataLights, Cuenca — MedCon 2023)

- **Bombas de crudo**: monitoreo remoto vía Modbus RS-485 + módem hasta la nube.
- **Monitoreo de CO2**: sensórica + telemetría continua a dashboards (contexto COVID).
- **Predicción de fugas de agua + IA**: datos de campo alimentando modelos de IA para anticipar fugas — la analítica (IT) devolviéndole valor a la operación (OT).

## Fuentes

- [`M8_Informatica Industrial/Clase 1 - Redes industriales e Industria 4.0.pdf`](<../../M8_Informatica Industrial/Clase 1 - Redes industriales e Industria 4.0.pdf>)

## Ver también

[[redes-industriales-fundamentos]], [[piramide-cim-y-modelo-purdue]], [[banco-de-control-ot-lab]]
