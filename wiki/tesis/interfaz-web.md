---
tipo: tesis
modulo: [M8]
tags: [tesis, synchrocity, interfaz, visualizacion, requisitos, maqueta, act-4-3, mqtt, websocket, leaflet]
fecha_creacion: 2026-12-04
fecha_actualizacion: 2026-12-04
fuentes: 2
estado: activo
---

# Interfaz web de SynchroCity: requisitos y maqueta

Esta página documenta el borrador de la interfaz web de la sombra digital, del **19-nov-2026**. Corresponde a la **actividad 4.3** del [[protocolo]], «Desarrollo de la interfaz visual de SynchroCity», en las etapas E2 y E3 del [[cronograma]]. Es una propuesta para discutir con el director, no el diseño final.

Los archivos están en [`sombra digital/Desarrollo y produccion/Interfaz_web/`](<../../sombra digital/Desarrollo y produccion/Interfaz_web/>). Se movieron ahí el 2026-12-04 desde `sombra digital/Final/MCIE_corregido/`.
- [`SynchroCity_requisitos_interfaz.md`](<../../sombra digital/Desarrollo y produccion/Interfaz_web/SynchroCity_requisitos_interfaz.md>): la lista de requisitos.
- [`SynchroCity_maqueta_interfaz.html`](<../../sombra digital/Desarrollo y produccion/Interfaz_web/SynchroCity_maqueta_interfaz.html>): una maqueta navegable de las pantallas. Es un único archivo que se abre con doble clic. Tiene modo claro y oscuro, y **todos sus datos son inventados**; lo dice una franja visible en cada pantalla.

## La maqueta: 5 pantallas

| Pantalla | Qué muestra | Requisitos |
|---|---|---|
| 1 · Mapa de la red | Esquema de 5 nodos con nivel de servicio A–F por retraso. Distingue los nodos observados con cámara (N1, N3) de los estimados, muestra el estado de las fuentes, la calidad de la red y el retraso medio | RF-01 a RF-04, RF-06, RF-12 |
| 2 · Detalle de nodo | Flujo por carril y por clase, estimación fusionada ± σ, peso de cada fuente y serie con banda de incertidumbre | RF-07 a RF-11 |
| 3 · Fuentes y falla | Estado activa, degradada o caída de cada fuente; aviso de modo degradado | RF-12 a RF-14, RF-24 a RF-26 (simular la caída de una fuente) |
| 4 · Simulación | Elección del control (tiempo fijo, Webster o RL), escenario, fases y controles de reproducción | RF-15 a RF-19 |
| 5 · Comparación | Los tres controles lado a lado, con IC 95 % y Wilcoxon | RF-20 a RF-23 |

Las pantallas de histórico y reproducción, y el modo presentación (RF-29 a RF-32), no están dibujadas. Tiene tres modos, **Tiempo real**, **Reproducción** y **Simulación**, y ventanas de 1 y 5 minutos. El mapa es un esquema: la versión real usará OpenStreetMap.

## Los requisitos, en resumen

La lista separa lo que dice el protocolo (**P**) de lo que es propuesta (**Prop**), y prioriza con MoSCoW (M debe, S debería, C podría).

- **Funcionales (RF-01 a RF-32), en 9 grupos:**
  - mapa;
  - panel de nodo;
  - fuentes y calidad del dato;
  - simulación y control;
  - comparación de controles;
  - robustez y ablación, con las configuraciones (A) visión + históricos, (B) solo históricos y (C) solo regresión;
  - validación de la visión (CPE y MAPE *leave-one-out*);
  - histórico y reproducción;
  - modo presentación para la defensa, rotulado «Datos simulados».
- **Interfaces de datos (RD-01 a RD-06):**
  - conteos agregados por [[../conceptos/mqtt-publicar-suscribir|MQTT]] o Kafka, y telemetría de simulación por WebSocket;
  - cada mensaje de nodo lleva nodo, fuente, fin de ventana, duración, valor, `sigma` y calidad;
  - **la interfaz nunca recibe video ni imágenes.**
- **No funcionales (RN-01 a RN-10):** código abierto, interfaz en español, accesibilidad sin depender solo del color, despliegue con `docker compose up`, TLS, LOPDP y, sobre todo, **solo lectura hacia lo físico** (RN-06).
- **Criterios de aceptación:** por ejemplo, con σ_cámara = 2 y σ_histórico = 6 la interfaz debe mostrar pesos de 90 % y 10 %, coherentes con la [[../conceptos/fusion-bayesiana-de-datos|fusión bayesiana]] de varianza inversa.
- **Plan por etapas:**
  - E2 (mar–jul 2027): MVP con mapa, panel de nodo, fuentes, recepción de datos y Docker;
  - E3 (ago–dic 2027): simulación, comparación, ablación, reproducción y modo presentación.

### Principios

Cinco principios guían el diseño:
1. Solo lectura hacia los semáforos reales. Actuar sobre ellos sería un gemelo digital, que queda como trabajo futuro.
2. La incertidumbre es parte del dato.
3. Lo simulado y lo medido se distinguen siempre. Así se evita repetir lo del póster, cuyas cifras ilustrativas parecían resultados ([[material-difusion]]).
4. Privacidad desde el diseño.
5. Reproducible con un comando.

## Lo que hay que revisar

- **El número de nodos.** Los requisitos y la maqueta usan el grafo de **5 nodos** del protocolo. Desde el 3-dic-2026 la fusión **ya no se limita a 5**: entran todas las intersecciones con datos útiles ([[zona-de-estudio]]). Hay que pensar el mapa y los paneles para decenas de nodos.
- **Preguntas abiertas del borrador:**
  - Leaflet + Three.js, como dice el protocolo, o MapLibre;
  - MQTT o Kafka;
  - alojar la interfaz en el servidor de la universidad o en un sitio público, lo que afecta a los datos de la EMOV-EP ([[solicitud-datos-alcaldia]]);
  - qué parte de la red SUMO del grupo se puede reutilizar ([[../conceptos/sumo-traci]]);
  - los umbrales exactos de los niveles A–F. Se propone el HCM, por confirmar.

## Relación con otros prototipos

- **El dashboard de mayo de 2026**, `Gemelo Digital/gemelos-digitales-tesis/prototipo_dashboard_2026-05/`, es de la etapa «gemelo digital» y muestra una sola intersección con cifras ilustrativas. Esta maqueta lo reemplaza como propuesta de interfaz.
- **El prototipo OPC UA de M8**, [[../sintesis/m8-aplicada-a-synchrocity-opcua]], ya implementa la fusión, la calidad del dato y el modo degradado con datos simulados. Es el *backend* natural de los paneles 2 y 3.
- **El laboratorio `sombra digital/synchrocity-lab/`**, con bróker, pasarela y app en Docker, ya usa los campos `sigma`, `periodo_s` y `fuente_id` que propone RD-03.
- **La demo del director**, [[../entidades/digital-shadows-repositorio]], hace la simulación SUMO de la intersección Rusia que alimentaría las pantallas 4 y 5.

## Ver también

[[protocolo]], [[cronograma]], [[zona-de-estudio]], [[bitacora]], [[../conceptos/fusion-bayesiana-de-datos]], [[../conceptos/sumo-traci]]
