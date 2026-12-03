---
tipo: concepto
modulo: [M5, M8]
tags: [sumo, traci, libsumo, simulacion-de-trafico, sombra-digital, control-semaforico, aprendizaje-por-refuerzo, calibracion, tesis]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 4
estado: activo
---

# SUMO y TraCI: el lado virtual de la sombra digital

**SUMO** (*Simulation of Urban MObility*, Eclipse, código abierto) es un simulador **microscópico** de tráfico: cada vehículo es un agente con su propio modelo de seguimiento y de cambio de carril, sobre una red de calles, carriles, cruces y semáforos. **TraCI** (*Traffic Control Interface*) es su interfaz cliente-servidor: un programa externo, normalmente en Python, avanza la simulación paso a paso y en cada paso **lee** el estado (posiciones, colas, fases) y **escribe** órdenes (mover un vehículo, cambiar una fase). **LibSUMO** ofrece la misma API enlazada en el propio proceso, sin socket. Es más rápida y sirve para entrenar aprendizaje por refuerzo, pero no admite la interfaz gráfica ni varios clientes.

En SynchroCity, SUMO es **el lado virtual** de la sombra digital, y TraCI es el canal por donde entra el estado físico estimado.

Fuentes de esta página:
- protocolo vigente, secciones 4.4 y 4.5 (`sombra digital/Final/corregido_4_vigente/MCIE_Efrain_Alvarado_Final_4_corregido.pdf`, págs. 13–15);
- [[digital-shadows-repositorio]], la demo del grupo ejecutada en WSL;
- [[marco-comparativo]] y [[oe1-sintesis-provisional-52-estudios]], sobre el uso de SUMO en la literatura.

## 1. Las piezas de SUMO que usa la tesis

| Pieza | Qué es | Papel en SynchroCity |
|---|---|---|
| `.net.xml` | Red: aristas, carriles, cruces, conexiones internas y programas semafóricos (`tlLogic`) | Red de Cuenca; la línea base de tiempo fijo es el `tlLogic` |
| `netconvert` | Genera la red desde OSM (`--osm-files`) o desde `nod/edg/con` | Act 4.1: red de Cuenca desde OpenStreetMap (sustituyó a Google Maps por la licencia, ver [[correcciones-protocolo]] obs. 17) |
| `netedit` | Editor gráfico de redes | Refinar la geometría (es la única forma segura de editar, ver §4) |
| `.rou.xml` | Demanda: vehículos, rutas y flujos | Demanda calibrada con los conteos de la sombra |
| DUAROUTER, JTRROUTER, DFROUTER | Generan rutas desde matrices origen-destino, desde probabilidades de giro o desde conteos de detectores | Comparados por el grupo del director en los accesos a Quito ([[estado-del-arte]], paper 1) |
| TraCI / LibSUMO | Control en línea desde Python | Inyectar el estado de la sombra y ejecutar el agente de control |
| HBEFA | Modelo de emisiones integrado | CO₂ y NOx por escenario (HBEFA 4.2 desde SUMO 1.14, ver §3 y §4) |

## 2. Dos maneras de usar TraCI: sincronizar y controlar

**a) Sincronizar (sombra digital).** El estado físico manda y la simulación solo lo replica. La demo del grupo ([[digital-shadows-repositorio]]) lo hace así:
- cada 0,1 s llama a `vehicle.moveToXY` con la posición observada (por visión o por mensajes V2I);
- después lee la posición que SUMO reporta y clasifica el resultado: OK ≤ 0,1 m, WARNING ≤ 0,5 m, FAIL > 0,5 m;
- todo es **causal**: en cada tick solo se usa la información disponible hasta ese instante, como ocurriría en tiempo real.

Es sincronización **unidireccional** físico → virtual: nada vuelve de SUMO al mundo. Esa es la diferencia con un gemelo digital.

Lección de la demo: los 740 FAIL no eran errores de sincronización. Eran vehículos que el dato llevaba más allá del final de una arista sin salida, y SUMO no puede colocar un vehículo fuera de la red. De ahí el estado `FUERA_DE_RED` y la opción `--strict-net`. Para SynchroCity: **la red debe cubrir todo lo que ve la cámara**, o hay que tratar explícitamente lo que sale de ella.

**b) Controlar (evaluación de algoritmos).** El controlador manda sobre los semáforos simulados. Cada 5 s el agente lee el estado por TraCI y decide la fase (`trafficlight.setPhase` o `setPhaseDuration`). Es la parte de la tesis donde entran Webster y el aprendizaje por refuerzo (§3).

La tesis combina las dos: la sombra **calibra la demanda** de la simulación (a), y sobre esa simulación calibrada se **comparan controladores** (b). El control nunca actúa sobre semáforos reales.

## 3. Lo que fija el protocolo (Fases 4 y 5)

**Fase 4: co-simulación y calibración (OE4).**
- **Red:** se reconstruye la red de Cuenca desde OpenStreetMap con `netconvert --osm-files` y se refina la geometría.
- **Interfaz:** Python con TraCI o LibSUMO. La telemetría de la simulación sale por **WebSocket** hacia la visualización web. Las series de flujo de la sombra se publican en un bróker **MQTT/Kafka**, que las reparte a la vez al evaluador de algoritmos y al visor (ver [[mqtt-publicar-suscribir]]).
- **Calibración:** por **recocido simulado**, que ajusta los parámetros de comportamiento del conductor hasta que **GEH ≤ 5 en al menos el 85 % de los aforos**. GEH = √(2(M − C)² / (M + C)), con M el flujo modelado y C el contado (vehículos/h). El GEH es un error relativo que tolera más diferencia absoluta en los flujos grandes: es la métrica estándar de validación de modelos de tráfico. Comparar con [[validacion-de-modelos]] y con las metaheurísticas de [[algoritmos-metaheuristicos-optimizacion]].
- **MDP del agente** (PPO o DQN):

| Elemento | Definición |
|---|---|
| Estado, por intersección | Conteos por carril en los últimos 30 s, fase actual (*one-hot*), tiempo en la fase y cola estimada por aproximación. Dimensión d = 4 × n_carriles + 2 |
| Acción, cada 5 s | Extender la fase en +Δt o pasar a la siguiente |
| Restricciones de seguridad | Verde mínimo 5 s, verde máximo 90 s, todo rojo de 3 s en cada cambio |
| Recompensa | Rₜ = −Σᵢ dᵢ(t), el retraso de los vehículos en cola |
| Esquema | Un agente centralizado; se pasa a CTDE si los 5 nodos no escalan |
| Robustez | Se entrena con ruido gaussiano N(0, 0,15·q̄) en el estado, que imita el error de la demanda estimada (MAPE ≤ 15 %) |

Las restricciones de seguridad las debe imponer el entorno (el *wrapper* de TraCI), no el agente: así ninguna política aprendida puede violarlas.

**Fase 5: evaluación comparativa (OE5).**
- **Línea base:** el plan de tiempo fijo de EMOV-EP como `tlLogic`. Por ejemplo, el ciclo de 90 s (42 s de verde, 6 s de ámbar y 42 s de rojo) reportado para la red de Cuenca.
- **Webster dinámico**, recalculado cada 15 min. Solo es válido con grado de saturación **x < 0,85**: el término de retardo x²/[2q(1 − x)] diverge cuando x → 1. Con x ≥ 0,85 se usa el ciclo máximo con verde proporcional. Hace de sustituto de SCATS, que es propietario.
- **Aprendizaje por refuerzo:** PPO o DQN con el MDP de la Fase 4.
- **Métricas:** retraso medio (s/veh), cola media (m), tiempo de viaje en el corredor (s) y CO₂ (g/veh·km).
- **Emisiones:** HBEFA 4.2 de SUMO, corregido por la altitud (2 560 m s. n. m.), por una flota mayoritariamente anterior a Euro 3 y por gasolina con 500 ppm de azufre. La meta de reducir el CO₂ en un 10 % o más queda condicionada a ese ajuste.
- **Ablación de fuentes:**
  - (A) visión + históricos;
  - (B) solo históricos;
  - (C) solo regresión.

  Verifica la degradación controlada de la [[fusion-bayesiana-de-datos]].
- **Estadística:** al menos 30 réplicas por escenario (con semillas distintas), IC del 95 % y **Wilcoxon pareado** (α = 0,05).

## 4. Versión de SUMO: un riesgo real

- **Conflicto en el protocolo:** la sección de recursos dice «SUMO 1.20», pero la demo del grupo **fija 1.12.0** (`eclipse-sumo`, `traci` y `sumolib`). Desde la 1.18.0, SUMO cae (segfault) con la red de la intersección Rusia.
- **Causa:** se reportó como [eclipse-sumo/sumo#19197](https://github.com/eclipse-sumo/sumo/issues/19197). El mantenedor respondió que el fallo está en la red: tiene carriles internos con nombres y orden inconsistentes, porque se editó después de generarla. Volver a guardarla con `netconvert -s` lo corrige en todas las versiones probadas. Detalle en [[digital-shadows-repositorio]] y en [[cronograma]].
- **Reglas para la Act 4.1:**
  1. **Nunca editar a mano ni por script el `.net.xml` ya generado.** Se editan las fuentes (OSM o `nod/edg/con`) o se usa netedit, y se regenera la red.
  2. **Fijar la versión** de los tres paquetes en el entorno y en la tesis, y regenerar la red con esa misma versión.
  3. Antes de subir de versión, repetir la demo y comparar los resultados (con 1.17.0 cambian las salidas de 8 vehículos).
  4. **Decidir y corregir en el protocolo** entre 1.20 y una versión reciente. Con la red regenerada ya no hace falta quedarse en 1.12.

### HBEFA 4.2 según la versión (verificado el 2026-12-03)

Prueba: un vehículo por clase de emisión sobre la red de Rusia regenerada, con los paquetes de PyPI en WSL, más la [página HBEFA4 de la documentación de SUMO](https://sumo.dlr.de/docs/Models/Emissions/HBEFA4-based.html) y su *ChangeLog*.

- **La 1.12.0 no tiene HBEFA 4.** Rechaza toda clase `HBEFA4/...` («emissionClass ... doesn't exist»), igual que la 1.13.0; solo trae HBEFA 3.1. Por eso **la versión de la demo no sirve para la métrica de emisiones del protocolo**, aunque la red regenerada ya no cae.
- **Desde la 1.14 (probada la 1.14.1) existe HBEFA4**, y la documentación lo da como «HBEFA in version 4.2». Funciona en todas las versiones probadas hasta la 1.28.0, incluida la 1.20 del protocolo. Desde la **1.23.0** es el modelo por defecto y usa la **pendiente de la vía** (*ChangeLog*, #16307), cosa que importa en Cuenca si la red tiene elevación.
- **Clases útiles para la flota de Cuenca** (probadas en 1.20 y 1.28):
  - turismos anteriores a Euro 1: `HBEFA4/PC_petrol_ltECE`, `HBEFA4/PC_petrol_ECE-15_04` y `HBEFA4/PC_petrol_PreEuro_3WCat_1987-90`;
  - motos: `HBEFA4/MC_4S_le250cc_preEuro`;
  - buses urbanos: `HBEFA4/UBus_Std_gt15-18t_Euro-III`.

  No existen `Euro-0` ni `PreEuro` a secas.
- **La altitud y el azufre no están en SUMO.** La documentación no los menciona. La corrección por 2 560 m s. n. m. y por 500 ppm de azufre que pide el protocolo hay que hacerla **fuera de SUMO**, como factores aplicados a la salida de emisiones, y justificarla con una referencia.
- **Las cifras dependen de la versión.** Para el mismo vehículo y la misma clase (`HBEFA3/PC_G_EU4`), el CO₂ es 369 g en 1.12 a 1.26 y **231 g desde la 1.27.0**. El cambio no viene del modelo de emisiones sino de la dinámica: el viaje dura 12 s en lugar de 16 s. Entre 1.17 y 1.18 también cambia (`HBEFA4/PC_petrol_Euro-4`: 339 → 361 g). Las réplicas y la línea base deben correr todas con una sola versión fijada.
- **Consecuencia:** la versión mínima es la **1.14**, y la recomendable es la **1.23 o posterior** (HBEFA4 por defecto, con pendiente).
- **La sombra de visión con la red regenerada en 1.28.0 corre completa** (probado el 2026-12-03): la sonda pasa con 70 vehículos dibujados y no hay caída. Pero no da los mismos resultados que con 1.12.0: cambia el `exit_frames` de 19 de los 70 vehículos. Casi toda la diferencia viene de la versión; la red regenerada por sí sola cambia solo 5 vehículos ([[digital-shadows-repositorio]]). Para la tesis eso basta, siempre que todo se corra con la misma versión.

## 5. SUMO en la literatura y en el grupo

- **Revisión sistemática (OE1):**
  - SUMO aparece en unos **24 de los 53 estudios** y TraCI en 7; VISSIM en 7 y CityFlow en 5 ([[oe1-sintesis-provisional-52-estudios]]);
  - unos 40 estudios se validan solo en simulación: la transferencia de la simulación a la realidad es el hueco común.
- **Referencias cercanas** ([[marco-comparativo]]):

| Estudio | Qué aporta |
|---|---|
| R0560 | YOLOv8 + PPO en SUMO, con código en GitHub. La más cercana a SynchroCity |
| R0595 | PLC con lógica de escalera + CNN en SUMO, puente con M8 |
| R0003 y R0057 | Gemelos digitales en SUMO |
| UM-DS (Málaga, 2026) | Sombra digital de movilidad urbana sobre SUMO, sin control semafórico ni visión |

- **Grupo del director** ([[estado-del-arte]]):
  - comparación de generadores de demanda (DUAROUTER, JTRROUTER y DFROUTER);
  - RUTGe: un generador de tráfico de 24 h con PPO sobre SUMO;
  - generación de tráfico con aprendizaje federado;
  - **red SUMO de Cuenca de 114 km² con 361 semáforos** y ciclo fijo de 90 s, ya construida para Gap-Fuzzy. Conviene pedirla antes de reconstruir la red desde cero.

## Conexión con la maestría

| Módulo | Qué aporta a SUMO/TraCI |
|---|---|
| M5 | La red de SUMO es un grafo dirigido. Las rutas de DUAROUTER son caminos mínimos con costo dinámico ([[caminos-minimos-dijkstra-floyd-warshall]]); la capacidad de un corredor es un flujo máximo ([[flujo-maximo-ford-fulkerson-edmonds-karp]]). Los seis informes de [[synchrocity-algoritmos-m5]] usan una «Red Vial SUMO» |
| M2 | Llegadas de Poisson y Bernoulli: SUMO las genera con `flow` y la probabilidad de inserción (ver [[tarea-1-procesos-estocasticos]]). Las 30 réplicas con semillas distintas son realizaciones de un proceso estocástico |
| M7 | La calibración es identificación de parámetros con un modelo de caja negra (recocido simulado en lugar de mínimos cuadrados). Validarla con aforos que no se usaron al calibrar, como en [[validacion-de-modelos]] |
| M8 | TraCI es un bucle de supervisión y control como el de un SCADA: leer el estado, decidir y escribir la consigna. MQTT u OPC UA hacia SUMO, en [[m8-aplicada-a-synchrocity-opcua]]. Entorno reproducible con Docker Compose, en [[taller-1-docker]] |
| M3 | Webster es una optimización analítica del ciclo; [[qubo-semaforico-qaoa]] es el mismo problema planteado como QUBO |

## Pendientes

- [ ] Fijar la versión de SUMO y corregir «1.20» en el protocolo (§4).
- [ ] Pedir al grupo la red de Cuenca de 114 km² y comprobar que `netconvert -s` la regenera sin avisos.
- [x] Red de prueba desde OSM con netconvert 1.28.0: 30 360 aristas, 403 cruces semaforizados y programas de 90 s por defecto. Américas y Ordóñez Lasso sale sin semáforo ([[red-osm-cuenca]], 2026-12-03). Datos de calibración en [[conteos-movilidad-2023]].
- [x] HBEFA 4.2: disponible desde la 1.14; no está en la 1.12.0 de la demo (§4, verificado el 2026-12-03). Pendiente de eso: elegir la referencia para la corrección por altitud y azufre, que SUMO no hace.
- [x] Correr la sombra de visión con la red de Rusia regenerada en 1.28.0 y compararla con 1.12.0: corre completa, con diferencias que vienen de la versión ([[digital-shadows-repositorio]], 2026-12-03).- [ ] Decidir entre TraCI (interfaz gráfica, depuración) y LibSUMO (entrenamiento del agente). Lo habitual es usar las dos con el mismo código.
- [x] Umbral de Webster: el PDF vigente dice **x < 0,85**; la página [[protocolo]] decía x < 1 (resumen de una versión anterior) y ya lleva la nota.

## Ver también

[[protocolo]], [[cronograma]], [[digital-shadows-repositorio]], [[fusion-bayesiana-de-datos]], [[estado-del-arte]], [[marco-comparativo]]
