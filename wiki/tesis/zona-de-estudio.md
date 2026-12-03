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

## Qué necesita cada capa

El protocolo corregido organiza las intersecciones en tres capas ([[correcciones-protocolo]], obs. 14):

| Capa | Qué necesita | Fuente posible |
|---|---|---|
| (a) **Con cámara**, para el dataset Cuenca-ITS y la visión (OE2) | Video de varios días y franjas, y que la DGM o la EMOV-EP lo autoricen | Cámaras propias o municipales (se decide en la reunión) |
| (b) **Grafo de fusión de 5 nodos** (OE3) | Conteos históricos por movimiento en **nodos vecinos**, idealmente del mismo día | [[conteos-movilidad-2023]] más aforos que entregue la EMOV-EP |
| (c) **Red SUMO** para evaluar el control semafórico (OE4) | Semáforo con su plan real, la geometría y conteos para calibrar con GEH | [[red-osm-cuenca]] más el plan semafórico de la EMOV-EP |

**Criterios:**
1. Hay conteos y la fecha es fiable.
2. Tiene semáforo, en OSM y en campo.
3. Está junto a otras intersecciones con conteo, para formar un corredor o una subred.
4. Hay video o permiso para instalar una cámara.
5. El volumen y la hora pico son suficientes para que el control adaptativo marque diferencia.

El criterio 4 solo se sabrá después de la reunión con la Alcaldía.

## Candidatas según los datos abiertos (3-dic-2026)

Se cruzaron los conteos de 2023 con la red de OSM. 32 tienen coordenadas en la red, y 18 de ellas están en cruces con semáforo. Las cifras salen de `candidatas_zona_estudio.py` ([[conteos-movilidad-2023]]). Se agruparon por distancia.

### 1. Corredor Av. Miguel Vélez (Centro Histórico): el mejor candidato para el grafo de 5 nodos

| Conteo | Intersección | Semáforo (OSM) | Fecha | Vehículos en 14 h | Hora pico |
|---|---|---|---|---|---|
| 80 | Miguel Vélez y Mariscal Sucre | no | **10-may-2023** | 10 850 | 15:45 |
| 81 | Miguel Vélez y Simón Bolívar | sí | **10-may-2023** | 10 840 | 16:45 |
| 82 | Miguel Vélez y Mariscal Lamar | sí | **10-may-2023** | 6 549 | 17:00 |
| 86 | Miguel Vélez y Sangurima | sí | 24-may-2023 | 10 714 | 16:30 |
| 87 | Miguel Vélez y Pío Bravo | no | 24-may-2023 | 5 472 | 18:00 |
| (76) | Rafael M. Arízaga y Miguel Vélez | no | fecha dudosa | — | — |

- **Cinco intersecciones seguidas en unos 450 m, todas con 4 accesos.** Coincide con el grafo de 5 nodos del protocolo.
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

### Intersecciones aisladas con mucho volumen

- **108 (Pasaje del Paraíso y Del Arupo):** 31 068 vehículos y **2 923 veh/h en la hora pico, la más alta del dataset**. Tiene semáforo; la vecina con conteo más cercana, 27 de Febrero y Francisco Moscoso (096), está a 924 m.
- **75 (Remigio Crespo y Lorenzo Piedra):** 27 162 vehículos y 2 336 veh/h. Tiene semáforo y queda a 681 m del corredor Miguel Vélez.
- 103 (12 de Octubre y Conquistadores): 24 791 vehículos; Cristóbal Colón y Miguel Hernández (110) está a 497 m.
- 098 (González Suárez y Guapondelig): 23 032 vehículos.
- 89 (24 de Mayo y Cuzco): 15 212 vehículos.
- 096 (27 de Febrero y Francisco Moscoso): 16 956 vehículos.

Sirven como capa (c) o para validar, pero no forman subred.

## Propuesta para llevar a la reunión

Llevar la **lista de candidatas** en vez de dos intersecciones fijas, y preguntar **dónde hay cámaras municipales, un controlador accesible o permiso para instalar cámara**. La cruz de las dos listas decide. Una combinación razonable:
- (b) y (c): el corredor Miguel Vélez como subred calibrable de 5 nodos;
- (a): una o dos intersecciones con cámara dentro de ese corredor o en uno de los ejes con mucho volumen (100 y 106, 71, 108 o 75);
- (c): Américas y Ordóñez Lasso, y Huayna Cápac y Gran Colombia, si la EMOV-EP las prefiere y entrega sus aforos.

**Antes de fijarlas:** conseguir el croquis de accesos de los conteos y verificar en campo los semáforos que OSM no tiene.

## Ver también

[[conteos-movilidad-2023]], [[red-osm-cuenca]], [[solicitud-datos-alcaldia]], [[protocolo]], [[correcciones-protocolo]], [[fusion-bayesiana-de-datos]], [[sumo-traci]]
