---
tipo: entidad
modulo: [M4, M2]
tags: [tesis, synchrocity, datos-abiertos, aforos, conteos, emov-ep, dgm, oe3, oe4, calibracion]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Conteos de Movilidad 2023 (Cuenca en Datos)

Dataset abierto del GAD de Cuenca con **aforos vehiculares de un día por intersección**, levantados en 2023 por la DGM y la EMOV-EP. El protocolo lo cita como insumo del OE3 ([[protocolo]], `referencias.bib`).

- **Ficha:** [cuencaendatos.cuenca.gob.ec/dataset/conteos-de-movilidad-2023](https://cuencaendatos.cuenca.gob.ec/dataset/conteos-de-movilidad-2023)
- **Autor:** «Direccion de Movilidad - EMOV EP».
- **Licencia:** Creative Commons No Comercial; el uso académico está permitido.
- **Fechas de la ficha:** creada el 11-sep-2024 y modificada el 28-mar-2025.
- **Copia local (descargada el 3-dic-2026, fuera de git):**
  - `sombra digital/Desarrollo y produccion/Datos/conteos_movilidad_2023/`: los 45 `.ods` y los metadatos CKAN;
  - `sombra digital/Desarrollo y produccion/Datos/conteos_movilidad_2023_procesado/`: las tablas derivadas;
  - `sombra digital/Desarrollo y produccion/Datos/_scripts/`: los scripts para descargar, convertir y ubicar los conteos. **Esta carpeta sí se versiona**; su `LEEME.md` explica el orden de ejecución.

## Qué contiene

- **45 archivos `.ods`, no 49** como dice el protocolo; conviene corregirlo. Uno (el 101, 25 de Marzo y Juan Estrobel) solo tiene ciclistas y peatones, así que hay **44 conteos vehiculares**.
- **Un día por intersección, casi siempre de 06:00 a 20:00 en intervalos de 15 min** (56 intervalos). Algunos llegan a las 22:00. Son días laborables, sobre todo miércoles, entre enero y noviembre de 2023.
- **Estructura de cada hoja:** cabecera con aforador, fecha y dirección. Debajo, una columna por **código de movimiento** (A1…D3), cada una dividida en **livianos, buses y camiones**. Hay archivos con hojas adicionales de ciclistas, peatones, FHP o TPDA.
- **Códigos:** la letra es el acceso (A–D; A–G en el Puente Fabián Alarcón) y el número es el movimiento. En los 6 archivos donde la plantilla lo rotula, **1 = recto, 2 = izquierda y 3 = derecha**. **No hay croquis:** no se sabe qué calle es cada acceso, así que los conteos no pueden asignarse a los carriles de SUMO sin la ayuda de la EMOV-EP.
- **Volúmenes:** 526 257 vehículos en total en los 44 conteos. Por intersección van de unos 1 300 en 14 h (Paquisha) a más de 51 000 (Puente Fabián Alarcón, 7 accesos). La hora pico más alta es de unos 5 100 veh/h.

## Calidad: avisos encontrados

| Conteo | Aviso |
|---|---|
| 76 (Rafael M. Arízaga y Miguel Vélez) | La fecha de la hoja dice **2020**, el horario empieza a las **04:45** y dura solo 7 h. Probable error de plantilla; no usar sin confirmar |
| 097, 66, 68, 70, 79, 88 | La fecha de la hoja **no coincide** con la del nombre del archivo (de 1 a 23 días de diferencia; en el 79, posible inversión de día y mes) |
| 101 | Sin hoja vehicular |
| Un archivo | Tiene hojas vinculadas a un archivo externo de un conteo de 2022 (`…VICENTE MIDEROS(3-08-2022).XLSX`): restos de la plantilla |

El nombre del aforador aparece en cada hoja; es un dato personal y no se copia a las tablas derivadas ni al wiki.

## Ubicación en la red de OpenStreetMap

Se cruzaron los dos nombres de calle de cada conteo con la red SUMO generada desde OSM ([[red-osm-cuenca]]). Resultado en `ubicacion_en_osm.csv`. **El 3-dic se ubicaron a mano 10 de los 12 que no salían por nombre** (ver abajo); hoy son **42 de 44 ubicados, todos dentro de la red** desde que se amplió el área de OSM, y 19 de ellos en cruces semaforizados.

- **18 por nombre en cruces semaforizados de OSM:**
  - Presidente Córdova y Tarqui;
  - 1 de Mayo y Gaspar de Carvajal;
  - 27 de Febrero y Francisco Moscoso;
  - González Suárez y Guapondelig;
  - 12 de Abril y Edwin Sacoto;
  - 12 de Octubre y Conquistadores;
  - Remigio Crespo y Edwin Sacoto;
  - Pasaje del Paraíso y Del Arupo;
  - España y Chapetones;
  - Benalcázar y España;
  - Remigio Crespo y Lorenzo Piedra;
  - Luis Cordero y Gran Colombia;
  - Tomás Ordóñez y Honorato Vázquez;
  - Miguel Vélez con Simón Bolívar, Mariscal Lamar y Sangurima;
  - Calle Vieja y Elia Liut;
  - 24 de Mayo y Cuzco.

  Son los candidatos naturales para calibrar y validar SUMO (GEH ≤ 5).
- **14 ubicados por nombre, pero sin semáforo en OSM.** Pueden ser cruces sin semáforo o semáforos que faltan en OSM.
- **12 no salían por nombre** porque eran redondeles, nombres escritos distinto en OSM o puntos fuera del área descargada.

### Ubicación manual (3-dic-2026)

Se usaron el extracto local, Overpass y Nominatim. Las coordenadas, la referencia OSM, la confianza y el criterio de cada una están en `sombra digital/Desarrollo y produccion/Datos/_scripts/ubicacion_manual_conteos.csv` (versionado). `ubicar_conteos_en_osm.py` las asigna al cruce SUMO más cercano.

| Conteo | Dónde quedó | Confianza | Vehículos en 14 h |
|---|---|---|---|
| 109 | Cristóbal Colón y Lope de Vega. En OSM, Lope de Vega es nombre alternativo de Juan Ramón Jiménez | exacta | 877 |
| 112 | Paquisha y Coronel Remigio **Machuca** (el archivo escribe «Machucha»), a 60 m del 111 | exacta | 1 309 |
| 68 | Manuela Cañizares y Francisco **Ascázubi** (así en OSM), a 122 m del 102 | exacta | 4 567 |
| **69** | **Puente Fabián Alarcón:** cruce semaforizado de la Panamericana Norte con la Av. de las Américas, a 23 m de la parada de bus de ese nombre; tiene 7 accesos | probable | **51 428**, con **5 138 veh/h en la hora pico, el nudo más cargado del dataset** |
| 74 | «Redondel del Seguro Social» de OSM: Circunvalación Sur y José Carrasco Arteaga, a 434 m del 89 | probable | 16 163 |
| 62 | Redondel de arranque de la Vía al Valle desde la Circunvalación Sur | probable | 26 581 |
| 77 | Vía al Despacho y Vía El Valle–Baguanchi | probable | 11 622 |
| 67 | Y de la Vía al Despacho con la Vía a Monay, a 1,3 km del caserío Guncay | aproximada | 5 889 |
| 66 | Circunvalación Sur, llamada localmente «la Autopista», en el acceso a Santa María del Vergel; el archivo dice «Santa Marianita» | aproximada | 3 170 |
| 88 | Calle Del Bombero y Vía Cultura Challuabamba, junto al enlace de la Autopista Cuenca–Azogues. Desde la ampliación del área (3-dic) ya está dentro de la red | aproximada | 10 521 |
| 83 | **Sin ubicar.** «Los Laderos» no está en OSM ni en Nominatim | — | 32 086 |
| 105 | **Sin ubicar.** «Miguel Uzhca» no está en OSM ni en Nominatim; la vía a El Guabo queda al norte, fuera del área | — | 8 390 |

Los conteos con confianza «probable» o «aproximada», el 83 y el 105 se confirman con el croquis de la EMOV-EP ([[solicitud-datos-alcaldia]]).

**Ninguna de las dos intersecciones piloto del oficio está en el dataset.** El 83 (Av. Américas y Los Laderos, unos 32 000 vehículos en 14 h) está sobre la misma avenida que Américas y Ordóñez Lasso, pero no se pudo ubicar. Lo más cercano a Huayna Cápac y Gran Colombia es el 78 (Luis Cordero y Gran Colombia, a una cuadra de la línea Huayna Cápac–Gran Colombia). Ver [[solicitud-datos-alcaldia]]. Como los pilotos ya no son fijos, la selección se hace por datos en [[zona-de-estudio]]: el corredor Miguel Vélez tiene 5 intersecciones seguidas con conteo, y la 80, la 81 y la 82 se contaron el mismo día.

## Para qué sirve en la tesis

- **Calibración de SUMO (OE4):** el volumen por movimiento y franja de 15 min en los 18 cruces semaforizados es el «C» del GEH ([[sumo-traci]] §3). Hace falta el croquis de accesos para asignar cada código a una arista.
- **Fusión (OE3):** sirve como *a priori* histórico por franja horaria ([[fusion-bayesiana-de-datos]]), pero es **de un solo día por sitio**. No da variabilidad entre días (σ_hist) ni series continuas. Para el *a priori* de las intersecciones piloto hacen falta los aforos que se pidieron en el oficio.
- **Composición vehicular:** la proporción de livianos, buses y camiones por sitio sirve para definir los `vType` de SUMO y las clases HBEFA4.
- **Conexión con la maestría:**
  - la limpieza (fechas inconsistentes, plantilla con errores, celdas con fórmulas rotas) es el trabajo de calidad de datos de M4 ([[evaluacion-y-despliegue-modelos]]);
  - las llegadas por intervalo son el proceso de conteo de M2 ([[tarea-1-procesos-estocasticos]]).

## Pendientes

- [ ] Pedir a la EMOV-EP, en la reunión, el **croquis de accesos** (qué calle es A, B, C y D) y confirmar la convención 1 = recto, 2 = izquierda y 3 = derecha.
- [ ] Confirmar las fechas de los 7 conteos con aviso, sobre todo el 76.
- [x] Ubicar a mano los 12 conteos sin ubicar: 10 ubicados el 3-dic. Faltan el 83 y el 105, que hay que pedir a la EMOV-EP, y confirmar los de confianza «probable» o «aproximada».
- [ ] Corregir «49 archivos» por 45 (44 vehiculares) en el protocolo.

## Ver también

[[red-osm-cuenca]], [[solicitud-datos-alcaldia]], [[sumo-traci]], [[fusion-bayesiana-de-datos]], [[protocolo]]
