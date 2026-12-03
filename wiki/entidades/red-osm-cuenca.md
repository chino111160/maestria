---
tipo: entidad
modulo: [M5]
tags: [tesis, synchrocity, openstreetmap, osm, sumo, netconvert, red-vial, oe4, semaforos]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Red vial de Cuenca desde OpenStreetMap

Extracto de OSM del área urbana de Cuenca, descargado el **3-dic-2026** con la API Overpass (`osm_base` 2026-12-03T22:01Z). Sirve para la Act 4.1: reconstruir la red con `netconvert --osm-files` ([[sumo-traci]] §3). OSM sustituyó a Google Maps por la licencia, que es ODbL ([[correcciones-protocolo]], obs. 17).

- **Copia local, fuera de git:** `sombra digital/Datos/osm/cuenca_urbana_vias.osm` (22,7 MB) y la consulta en `consulta_overpass.txt`.
- **Área:** latitud −2,945 a −2,855 y longitud −79,065 a −78,940. Trae todas las vías `highway`, sus nodos y las relaciones de restricción de giro.
- **Red SUMO de prueba** (en WSL, no versionada): `~/ds/osm_test/cuenca_urbana.net.xml`, generada con SUMO 1.28.0.

## Qué trae OSM

- 91 797 nodos y **612 nodos marcados como semáforo** (`highway=traffic_signals`). OSM suele marcar un nodo por acceso, así que no son 612 semáforos.
- Vías: 7 917 residenciales, 2 974 de servicio, 1 086 secundarias, 568 terciarias, 238 primarias y 98 troncales, además de vías peatonales.
- **479 restricciones de giro:** 317 prohíben el giro en U y 133 el giro a la izquierda.

## Red generada con netconvert 1.28.0

Opciones: `--keep-edges.by-vclass passenger --remove-edges.isolated --geometry.remove --roundabouts.guess --ramps.guess --junctions.join --tls.guess-signals --tls.discard-simple --tls.join --output.street-names`.

- Tarda **6 s** y termina sin errores, con 114 avisos: restricciones que no se pudieron aplicar, anchos de vía mal escritos y giros en U ambiguos.
- Resultado: **30 360 aristas**, **403 cruces semaforizados** y **373 programas semafóricos**. Como referencia, el GAD declaraba 340 semáforos (240 aislados y 100 centralizados) y la red del grupo tiene 361 ([[correcciones-protocolo]]).
- **Los programas semafóricos son inventados por netconvert.** 372 de los 373 tienen un ciclo de **90 s**, que es el valor por defecto de SUMO (`--tls.cycle.time`). Coincide con el ciclo de referencia de 90 s de Cuenca solo por casualidad. La línea base de tiempo fijo debe cargarse con los planes reales de la EMOV-EP ([[solicitud-datos-alcaldia]], punto 4).

### Intersecciones piloto del oficio en esta red

| Intersección | En la red de OSM |
|---|---|
| **Huayna Cápac y Gran Colombia** | Cruce semaforizado (nodo 4183242491) |
| **Av. de las Américas y Ordóñez Lasso** | Dos nodos a 5 m, los dos **sin semáforo** («priority»). OSM marca semáforos a 26–32 m, en los accesos, pero netconvert no los convierte ni con `--tls.guess-signals.dist` de 35 o 50 m; el cruce semaforizado más cercano está a 149 m. Además, la calle aparece con dos grafías: «Ordóñez Lasso» y «Ordóñez Lazo» |

**Consecuencia para la Act 4.1:** el piloto de Américas y Ordóñez Lasso necesita definir su semáforo a mano, ya sea corrigiendo OSM o con un archivo `tll` o netedit, y cargarle el plan real. Por la regla de [[sumo-traci]] §4, el cambio va en las fuentes o con netedit, nunca editando el `.net.xml` generado.

## Pendientes

- [ ] Decidir si se modela toda el área urbana o solo una subred alrededor de la zona de estudio. El candidato es el corredor Miguel Vélez ([[zona-de-estudio]]).
- [ ] Definir el semáforo de Américas y Ordóñez Lasso, y revisar en OSM o en campo los 14 cruces con conteo que salen sin semáforo ([[conteos-movilidad-2023]]).
- [ ] Comparar esta red con la del grupo del director (114 km² y 361 semáforos) cuando se consiga.
- [ ] **Ampliar el área de descarga** al este (Challuabamba, conteo 88) y al norte (vía a El Guabo, conteo 105 cuando se ubique), para que todos los nodos con conteo entren en la red. Si se modela solo una subred, esto no hace falta.
- [ ] Añadir la elevación (SRTM o un DEM local) si se quiere que HBEFA4 use la pendiente ([[sumo-traci]] §4).

## Ver también

[[conteos-movilidad-2023]], [[sumo-traci]], [[solicitud-datos-alcaldia]], [[synchrocity-algoritmos-m5]]
