---
tipo: tesis
modulo: [M4, M5]
tags: [tesis, synchrocity, intersecciones, zona-de-estudio, conteos, osm, sumo, oe2, oe3, oe4]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 2
estado: activo
---

# Selección de la zona de estudio (intersecciones de referencia)

**Decisión del 3-dic-2026:** Américas y Ordóñez Lasso, y Huayna Cápac y Gran Colombia, no son obligatorias. Son el ejemplo del [[protocolo]] y del oficio N.º 2311, que las propone para «definirlas en conjunto» ([[solicitud-datos-alcaldia]]). Las intersecciones de referencia se eligen **donde haya los datos que la tesis necesita**, y pueden ser **más de dos**.

**Estado (3-dic-2026): decisión aplazada.** No se eligen los nodos del análisis hasta tener los datos históricos y los videos que entreguen la DGM y la EMOV-EP. Con eso estará el cuadro completo. Las candidatas de abajo son la propuesta de partida para la reunión, no una selección.

**Principio de trabajo (3-dic-2026):** la tesis **no se ciñe al protocolo** en el número de nodos. **El conjunto de nodos crece de forma incremental**, cada vez que aparezca una intersección con información relevante, sea de datos abiertos, de la EMOV-EP, de cámaras o de campo.

**Decisión del 3-dic-2026, segunda parte:** el grafo de fusión **no se limita a 5 nodos**. Se integran **todas las intersecciones que tengan datos útiles**, porque eso da un mejor resultado (ver «Cuántos nodos»). Hay que cambiar el texto del protocolo, que dice «grafo híbrido de 5 nodos» ([[correcciones-protocolo]], obs. 2 y 14), y acordarlo con el director.

## Qué necesita cada capa

El protocolo corregido organiza las intersecciones en tres capas ([[correcciones-protocolo]], obs. 14):

| Capa | Qué necesita | Fuente posible |
|---|---|---|
| (a) **Con cámara**, para el dataset Cuenca-ITS y la visión (OE2) | Video de varios días y franjas, y que la DGM o la EMOV-EP lo autoricen | Cámaras propias o municipales (se decide en la reunión) |
| (b) **Grafo de fusión** (OE3): todos los nodos que tengan datos | Conteos históricos por movimiento en **nodos vecinos**, idealmente del mismo día | [[conteos-movilidad-2023]] más aforos que entregue la EMOV-EP |
| (c) **Red SUMO** para evaluar el control semafórico (OE4) | Semáforo con su plan real, la geometría y conteos para calibrar con GEH | [[red-osm-cuenca]] más el plan semafórico de la EMOV-EP |

**Criterios:**
1. Hay conteos y la fecha es fiable.
2. Tiene semáforo, en OSM y en campo.
3. Está junto a otras intersecciones con conteo, para formar un corredor o una subred.
4. Hay video o permiso para instalar una cámara.
5. El volumen y la hora pico son suficientes para que el control adaptativo marque diferencia.

El criterio 4 solo se sabrá después de la reunión con la Alcaldía.

## Candidatas según los datos abiertos (3-dic-2026)

Se cruzaron los conteos de 2023 con la red de OSM. Tras la ubicación manual de 10 conteos más, **42 tienen coordenadas en la red** y **19 de ellos están en cruces con semáforo**. Desde la ampliación del área de OSM esto incluye el 88, en Challuabamba. Solo 2 siguen sin ubicar. Las cifras salen de `candidatas_zona_estudio.py` ([[conteos-movilidad-2023]]). Se agruparon por distancia.

### 1. Corredor Av. Miguel Vélez (Centro Histórico): el núcleo más denso del grafo

| Conteo | Intersección | Semáforo (OSM) | Fecha | Vehículos en 14 h | Hora pico |
|---|---|---|---|---|---|
| 80 | Miguel Vélez y Mariscal Sucre | no | **10-may-2023** | 10 850 | 15:45 |
| 81 | Miguel Vélez y Simón Bolívar | sí | **10-may-2023** | 10 840 | 16:45 |
| 82 | Miguel Vélez y Mariscal Lamar | sí | **10-may-2023** | 6 549 | 17:00 |
| 86 | Miguel Vélez y Sangurima | sí | 24-may-2023 | 10 714 | 16:30 |
| 87 | Miguel Vélez y Pío Bravo | no | 24-may-2023 | 5 472 | 18:00 |
| (76) | Rafael M. Arízaga y Miguel Vélez | no | fecha dudosa | — | — |

- **Cinco intersecciones seguidas en unos 450 m, todas con 4 accesos.** Es el núcleo más denso de nodos vecinos con conteo.
- **El 80, el 81 y el 82 se contaron el mismo día, y el 86 y el 87 otro mismo día.** Eso permite comprobar la conservación de flujo entre nodos vecinos: lo que sale de uno debe llegar al siguiente. Sirve para validar la fusión con *leave-one-out* y para calibrar una subred pequeña en SUMO.
- **En contra:** el volumen es moderado (unos 900 veh/h en la hora pico) y en la cuadrícula del centro las cuadras son cortas. El 80 y el 87 salen sin semáforo en OSM; hay que confirmarlo en campo.

### 2. Av. 12 de Abril y Av. Remigio Crespo con Edwin Sacoto: dos nodos con mucho volumen

- 100 (12 de Abril y Edwin Sacoto): 14 610 vehículos, con 2 656 veh/h en la hora pico.
- 106 (Remigio Crespo y Edwin Sacoto): 17 253 vehículos.
- Las dos tienen semáforo, están a 370 m y tienen 4 accesos. Son buenas para evaluar el control adaptativo sobre un eje con mucha demanda.
- En contra: se contaron en días distintos (19-jul y 4-oct). Los Cedros y Las Margaritas (104), sin semáforo, queda a 850 m.

### 3. Av. España con Sebastián de Benalcázar: zona del aeropuerto y el terminal

- 71 (Benalcázar y España): con semáforo y 2 633 veh/h en la hora pico, la segunda más alta del dataset.
- 72 (Benalcázar y Del Chorro): sin semáforo, a 121 m.
- 70 (España y Chapetones): con semáforo, a 286 m, pero con fecha dudosa.
- Calle Vieja y Elia Liut (84) está a 611 m, y González Suárez y Guapondelig (098), a 703 m.

### Grupos que aparecieron con la ubicación manual

- **Puente Fabián Alarcón (69):** cruce semaforizado de la Panamericana Norte con la Av. de las Américas. Tiene 7 accesos, **51 428 vehículos y 5 138 veh/h en la hora pico, el nudo más cargado del dataset**. Es un candidato fuerte para la capa (c) y para cámara: si el control adaptativo mejora aquí, se nota.
- **Paquisha:** el 111 y el 112 están a 60 m.
- **Cristóbal Colón:** el 109 y el 110 están a 60 m, y la 103 (12 de Octubre y Conquistadores) a 471 m.
- **Manuela Cañizares:** el 102 y el 68 están a 122 m.
- **24 de Mayo con el Redondel del Seguro Social:** el 89 y el 74 están a 434 m.
- **Vía al Valle con la Circunvalación Sur:** el 62 (redondel, 26 581 vehículos) y el 66 están a 518 m, y la 108 (Pasaje del Paraíso y Del Arupo) a 728 m.
- **El Despacho:** el 67 y el 77 están a 722 m. Es periurbano.

### Intersecciones aisladas con mucho volumen

- **108 (Pasaje del Paraíso y Del Arupo):** 31 068 vehículos y **2 923 veh/h en la hora pico, la más alta del dataset**. Tiene semáforo; la vecina con conteo más cercana, 27 de Febrero y Francisco Moscoso (096), está a 924 m.
- **75 (Remigio Crespo y Lorenzo Piedra):** 27 162 vehículos y 2 336 veh/h. Tiene semáforo y queda a 681 m del corredor Miguel Vélez.
- 103 (12 de Octubre y Conquistadores): 24 791 vehículos; Cristóbal Colón y Miguel Hernández (110) está a 497 m.
- 098 (González Suárez y Guapondelig): 23 032 vehículos.
- 89 (24 de Mayo y Cuzco): 15 212 vehículos.
- 096 (27 de Febrero y Francisco Moscoso): 16 956 vehículos.

Sirven como capa (c), como nodos del grafo o para validar. No forman una subred densa.

## Cuántos nodos: todos los que se puedan integrar

**Lo que hay hoy en datos abiertos:** 42 intersecciones con conteo ubicadas en la red, 19 de ellas con semáforo, repartidas en 3 grupos densos, otros 7 pares o grupos pequeños y varios nodos sueltos. Además hay 2 conteos sin ubicar y 406 cruces semaforizados en la red de OSM ampliada. **Lo que puede sumar la reunión:** los aforos y las cámaras de la EMOV-EP.

**Por qué conviene integrar más nodos:**
- **Más vecinos por nodo.** La fusión estima los nodos sin cámara a partir de los vecinos y de su histórico ([[fusion-bayesiana-de-datos]]), y con más vecinos con dato la estimación mejora y el *leave-one-out* tiene más casos.
- **STGCN y DCRNN dejan de ser extensión futura.** Se marcaron así porque 5 nodos eran pocos (obs. 1 y 2). Con decenas de nodos son núcleo viable.
- **Las intersecciones vecinas se pueden evaluar juntas.** El control semafórico adaptativo se mide también en la coordinación entre intersecciones, no solo en una aislada (OE4).

**Límite que hay que tener presente:** cada conteo de 2023 es **un solo día y en fechas distintas**. Sirven como *a priori* por franja horaria y para calibrar, pero no son series simultáneas. Un nodo solo «vive» en el grafo si tiene una fuente continua (cámara o un detector de la EMOV-EP) o se estima a partir de sus vecinos que sí la tienen. **Por eso conviene pedirle a la EMOV-EP los datos continuos que tenga: detectores de lazo, conteos de los controladores centralizados o video**, porque eso es lo que realmente amplía el grafo.

**Cómo armarlo:**
1. Usar como nodos todos los que tengan conteo, más los que sume la EMOV-EP.
2. Usar como aristas los tramos de la red OSM que los conectan. Las distancias y conexiones salen de `candidatas_zona_estudio.py` y de la red SUMO.
3. Marcar en cada nodo qué fuente tiene (cámara, detector, solo histórico o nada) y medir el error de fusión según el tipo de nodo.

## Propuesta para llevar a la reunión

Llevar la **lista de candidatas** en vez de dos intersecciones fijas, y preguntar **dónde hay cámaras municipales, un controlador accesible o permiso para instalar cámara**. La cruz de las dos listas decide. Una combinación razonable:
- (b): **todas** las intersecciones con datos; el corredor Miguel Vélez y los ejes de Edwin Sacoto y España–Benalcázar son los núcleos más densos;
- (c): una subred calibrable en SUMO que cubra esos núcleos;
- (a): una o dos intersecciones con cámara dentro de ese corredor o en uno de los ejes con mucho volumen (100 y 106, 71, 108 o 75);
- (c): Américas y Ordóñez Lasso, y Huayna Cápac y Gran Colombia, si la EMOV-EP las prefiere y entrega sus aforos.

**Antes de fijarlas:** conseguir el croquis de accesos de los conteos y verificar en campo los semáforos que OSM no tiene.

## Ver también

[[conteos-movilidad-2023]], [[red-osm-cuenca]], [[solicitud-datos-alcaldia]], [[protocolo]], [[correcciones-protocolo]], [[fusion-bayesiana-de-datos]], [[sumo-traci]]
