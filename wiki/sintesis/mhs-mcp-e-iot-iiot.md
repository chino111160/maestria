---
tipo: sintesis
modulo: [M8, M6]
tags: [mhs, mcp, anthropic, iot, iiot, opcua, mqtt, agentes, ia-industrial, sin-fuente-cruda]
fecha_creacion: 2026-11-02
fecha_actualizacion: 2026-11-02
fuentes: 0
estado: activo
---

# MHS (Model Hardware Standard) y MCP frente a IoT/IIoT

> **Sin fuente cruda.** Los datos de MHS vienen de prensa secundaria (búsqueda web del 2026-11-02); no se leyó el anuncio oficial ni la especificación, que según los reportes no es pública. Las comparaciones con OPC UA/MQTT son análisis propio. Verificar antes de citar en la tesis.

## Qué es cada pieza

| Pieza | Qué estandariza | Quién habla con quién |
|---|---|---|
| **MCP** (Model Context Protocol) | Cómo un modelo/agente descubre y llama *herramientas y datos* | agente ↔ software/servicios |
| **MHS** (Model Hardware Standard, Anthropic, preview 2026-08-27) | Cómo un agente opera *equipo físico* con interfaz programable (microscopios, manejadores de líquidos, láseres, brazos robóticos) | agente ↔ instrumento |
| **OPC UA** (M8) | Modelo de información y servicios seguros entre equipos industriales | cliente/servidor OT ↔ OT/MES |
| **MQTT** (M8) | Mensajería publicar/suscribir ligera | dispositivo ↔ broker ↔ consumidores |

Según los reportes, MHS se apoya en MCP, no depende de un modelo concreto, y nació con HHMI Janelia; socios del preview: AWS (Strands Robots), Hugging Face (LeRobot), Raspberry Pi, Automata, Universal Robots. Un caso reportado (QuEra, calibración de láser, 99,3 % en 700 pruebas) es autorreportado.

## Dónde encaja en la pirámide CIM / Purdue

OPC UA y MQTT resuelven el **transporte y la semántica de los datos** entre niveles. MCP/MHS añaden una capa **de decisión**: un agente que no solo lee, sino que *actúa* sobre el equipo. Ver [[conceptos/piramide-cim-y-modelo-purdue]] y [[conceptos/industria-4-0]].

- Analogía útil: MHS es a los agentes de IA lo que el driver/OPC UA es a un SCADA: una capa estándar que evita integrar cada instrumento a mano.
- Diferencia clave: OPC UA/MQTT son deterministas y orientados a datos; un agente LLM es no determinista. Por eso tiene sentido ponerlo en niveles **supervisorios** (L3-L4, calibración, ajuste de consignas), no en el lazo rápido (L1-L2), donde seguirían PLC/MCU.

## Arquitectura de referencia IoT/IIoT con agente

```
Agente (LLM) ──MCP──> Servidor MCP/MHS ──> Gateway/edge ──> Sensores/actuadores
                          │                    │  (OPC UA, Modbus, MQTT)
                          └── límites, permisos, registro de auditoría
```

1. **Dispositivo** (M6): MCU/SoC con sensores y actuadores; ver [[conceptos/sistemas-embebidos-soc-esp]].
2. **Conectividad** (M8): Modbus, OPC UA, MQTT; ver [[conceptos/protocolos-modbus-opcua-practica]] y [[conceptos/mqtt-publicar-suscribir]].
3. **Edge/gateway**: traduce protocolo industrial a herramientas MCP (leer variable, escribir consigna, estado).
4. **Agente**: planifica y llama herramientas; el servidor impone rangos, confirmaciones y bitácora.

## Riesgos específicos (a considerar si se usa en planta)

- **Seguridad de escritura**: un agente con acceso de escritura a un actuador necesita límites duros fuera del modelo (enclavamientos, rangos, modo solo lectura por defecto).
- **Superficie de ataque IoT**: el red-team de Anthropic (oct-2026, controlado) evaluó si modelos pequeños (9B) podrían correr en hardware IoT barato; refuerza segmentar la OT y monitorear tráfico anómalo entre dispositivos. Fuente secundaria.
- **Madurez**: MHS es preview cerrado y requiere aprobación; MCP sí es abierto y utilizable hoy.

## Conexión con la tesis (SynchroCity) y el curso

- La sombra digital de SynchroCity es unidireccional físico→virtual, así que **no** usa escritura sobre equipo. Un servidor MCP **solo de lectura** sobre la capa OPC UA descrita en [[sintesis/m8-aplicada-a-synchrocity-opcua]] permitiría a un agente consultar y explicar el estado de la fusión sin riesgo de actuar.
- Escribir hacia el mundo físico (cambiar fases semafóricas) sería otro proyecto: sería el paso de sombra a gemelo digital bidireccional.
- Práctica de M8 como banco de pruebas: el control ON/OFF contra el gemelo digital de tanques ([[entidades/practicas-opcua-prosys-uaexpert]], [[entidades/dt-multitanque-gemelo-digital]]) sería un candidato para exponer como herramientas MCP en simulación, sin tocar el sistema real.

## Preguntas abiertas

- ¿Se publica la especificación MHS? ¿Qué modelo de seguridad y de permisos define?
- ¿Cómo mapea MHS a OPC UA (nodos → herramientas) y a MQTT (tópicos → recursos)?
- ¿Hay interés del director (grupo de Barbecho) en agentes sobre OT?
