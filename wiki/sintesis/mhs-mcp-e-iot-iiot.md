---
tipo: sintesis
modulo: [M8, M6]
tags: [mhs, mcp, anthropic, iot, iiot, opcua, mqtt, agentes, ia-industrial]
fecha_creacion: 2026-11-02
fecha_actualizacion: 2026-12-05
fuentes: 1
estado: activo
---

# MHS (Model Hardware Standard) y MCP frente a IoT/IIoT

> **Fuente:** anuncio oficial [Previewing the Model Hardware Standard](https://www.anthropic.com/news/model-hardware-standard-research-preview) (Anthropic, 2026-08-27), leído el 2026-11-02. La especificación en sí no es pública; no está en `raw` del vault. Las comparaciones con OPC UA/MQTT son análisis propio. Las cifras son autorreportadas por Anthropic y sus socios.

## Lo que dice el anuncio oficial

- **Qué es:** especificación compartida para que agentes operen dispositivos físicos de forma segura; nació de la colaboración Anthropic (Beneficial Deployments) con HHMI Janelia. Es agnóstica del modelo.
- **Arquitectura:** un *driver estandarizado* con pocas primitivas (leer/escribir) que cualquier dispositivo puede atender; dispositivos *descubribles* en red en un formato común; y *perfiles en lenguaje natural* que el driver convierte en un archivo de referencia con capacidades de medición, parámetros ajustables y **límites de seguridad que el driver hace cumplir** (incluye datos físicos como el peso de un brazo).
- **Tres mecanismos de control:** MCP, línea de comandos y archivos de código (API). Con ello se orquestan varios equipos a la vez.
- **Reparto de trabajo:** el agente supervisa (secuencia pasos, vigila resultados); para operaciones largas o rápidas empaqueta comandos en scripts determinísticos y los equipos corren sin razonar en cada paso. Ejemplo: Claude exploró un láser con una cámara y luego escribió un script que lo alineaba con un solo comando.
- **Dispositivos:** cualquiera con interfaz programable (microscopios, manejadores de líquidos, brazos, lectores de placas, cámaras, qPCR, láseres de computadores cuánticos). Los que no la tienen aún no se soportan.
- **Resultados reportados:** integración de semanas/meses a horas/minutos; Carnegie Mellon ~3x más rápido en diluciones seriadas; QuEra recuperó el bloqueo del láser el 99,3 % de las veces sin humano; Janelia unificó un banco que usaba siete programas de proveedores.
- **Socios:** Genentech, UW (Baker, Pinglay), CMU, Janelia, QuEra, Tetsuwan; AWS (Strands Robots), Automata, Danaher, Doosan Robotics, MBF Bioscience, QIAGEN, Tecan, Universal Robots; Hugging Face (LeRobot) y Raspberry Pi (driver de cámara).
- **Acceso:** lista de espera en modelhardwarestandard.com; Anthropic planea abrir el código sin dar fecha y publicar hallazgos como guía de despliegue seguro.
- **Límites declarados:** el modelo percibe el mundo físico por texto e imagen, así que su razonamiento espacial y físico es limitado y requiere supervisión experta (en Genentech hubo que guiarlo para ver que la espuma era un problema físico y no un fallo de software). Las evaluaciones de seguridad y la hoja de ruta de seguridad física siguen en desarrollo.

**Lectura para M8:** el patrón "driver con primitivas + límites de seguridad impuestos fuera del modelo + scripts determinísticos para lo rápido" coincide con lo que sugiere este documento para planta: el agente supervisa, no cierra el lazo rápido.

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

## Prototipo hecho: servidor MCP de solo lectura sobre la sombra (2026-11-02)

Carpeta `MHS MCP+IOT IIOT/sombra_mcp/`: un servidor MCP que lee por OPC UA el prototipo `sombra_servidor.py` (datos simulados) y expone `listar_intersecciones`, `estado_interseccion` e `intersecciones_degradadas`. Probado de punta a punta por stdio: con la cámara caída el agente recibe el flujo fusionado como `UncertainSubNormal`, la visión como `BadNoData` y la incertidumbre subida a ≈6,7 veh/min. Lecciones: (1) `mcp` 2.x renombró `FastMCP` a `MCPServer`; (2) asyncua lanza excepción al leer un dato Uncertain/Bad salvo `raise_on_bad_status=False`, y ese es justo el caso que el agente debe ver. Sin probar: registro en Claude Code, servidor real, seguridad.

**Segundo servidor (2026-12-05): el del gemelo.** `fase7_gemelo/mcp_gemelo/` responde «¿qué plan sugiere el gemelo y por qué?». Es de solo lectura sobre los mensajes MQTT retenidos, con 6 herramientas y una explicación por nodo que calcula el propio supervisor. Mantiene la misma regla: el agente consulta y explica, y aplicar un plan es cosa de la guardia de borde y del operador. Ver [[gemelo-digital-complemento-synchrocity]].

## Preguntas abiertas

- ¿Se publica la especificación MHS? ¿Qué modelo de seguridad y de permisos define?
- ¿Cómo mapea MHS a OPC UA (nodos → herramientas) y a MQTT (tópicos → recursos)?
- ¿Hay interés del director (grupo de Barbecho) en agentes sobre OT?
