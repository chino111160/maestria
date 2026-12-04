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

Extracto de OSM de Cuenca, descargado el **3-dic-2026** con la API Overpass. **Ese mismo día se amplió el área** (`osm_base` 2026-12-03T22:37Z) para que entren todos los conteos ([[conteos-movilidad-2023]]). Sirve para la Act 4.1: reconstruir la red con `netconvert --osm-files` ([[sumo-traci]] §3). OSM sustituyó a Google Maps por la licencia, que es ODbL ([[correcciones-protocolo]], obs. 17).

- **Copia local, fuera de git:** `sombra digital/Desarrollo y produccion/Datos/osm/cuenca_urbana_vias.osm` (37,8 MB). El extracto inicial (22,7 MB) se retiró a `reciclaje/` el 3-dic en la depuración de `sombra digital/`; se recupera con `python reciclaje/restaurar.py "area_inicial"`. Se llamaba `cuenca_urbana_vias_area_inicial.osm`.
- **Consulta versionada:** `sombra digital/Desarrollo y produccion/Datos/_scripts/consulta_overpass.txt`. `descargar_osm.sh` reintenta si Overpass responde 502; el 3-dic hicieron falta 4 intentos.
- **Área actual:** latitud −2,960 a −2,800 y longitud −79,080 a −78,890. Añade Challuabamba, Ricaurte y la vía a El Guabo. El área inicial era −2,945 a −2,855 de latitud y −79,065 a −78,940 de longitud. Trae todas las vías `highway`, sus nodos y las relaciones de restricción de giro.
- **Red SUMO de prueba** (no versionada): `sombra digital/Desarrollo y produccion/Datos/osm/cuenca_urbana.net.xml`, generada con `red_osm_a_sumo.sh` y SUMO 1.28.0.

## Qué trae OSM

- **Área ampliada:** 165 139 nodos y **615 nodos marcados como semáforo** (`highway=traffic_signals`). OSM suele marcar un nodo por acceso, así que no son 615 semáforos.
- Vías: 9 919 residenciales, 4 638 de servicio, 1 122 secundarias, 767 terciarias, 252 primarias y 130 troncales, además de vías peatonales.
- **480 relaciones de restricción de giro.** En el área inicial eran 479: 317 prohibían el giro en U y 133 el giro a la izquierda.
- La periferia añade casi el doble de nodos, pero solo 3 semáforos más: los semáforos están en el área urbana.

## Red generada con netconvert 1.28.0

Opciones: `--keep-edges.by-vclass passenger --remove-edges.isolated --geometry.remove --roundabouts.guess --ramps.guess --junctions.join --tls.guess-signals --tls.discard-simple --tls.join --output.street-names`.

- **Área ampliada:** tarda **26 s** y termina sin errores, con 117 avisos: restricciones que no se pudieron aplicar, anchos de vía mal escritos y giros en U ambiguos. Resultado: **40 429 aristas**, **406 cruces semaforizados** y **375 programas semafóricos**.
- **Área inicial:** 6 s, 114 avisos, 30 360 aristas, 403 cruces semaforizados y 373 programas. Como referencia, el GAD declaraba 340 semáforos (240 aislados y 100 centralizados) y la red del grupo tiene 361 ([[correcciones-protocolo]]).
- **Los programas semafóricos son inventados por netconvert.** En el área ampliada, 374 de los 375 tienen un ciclo de **90 s**, que es el valor por defecto de SUMO (`--tls.cycle.time`). Coincide con el ciclo de referencia de 90 s de Cuenca solo por casualidad. La línea base de tiempo fijo debe cargarse con los planes reales de la EMOV-EP ([[solicitud-datos-alcaldia]], punto 4).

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
- [x] **Área de descarga ampliada** (3-dic) al este (Challuabamba, conteo 88) y al norte (Ricaurte y la vía a El Guabo). El conteo 88 ya está en la red. El 105 sigue sin ubicar porque «Miguel Uzhca» no está en OSM.
- [ ] Añadir la elevación (SRTM o un DEM local) si se quiere que HBEFA4 use la pendiente ([[sumo-traci]] §4).

## Ver también

[[conteos-movilidad-2023]], [[sumo-traci]], [[solicitud-datos-alcaldia]], [[synchrocity-algoritmos-m5]], [[../sintesis/qubo-semaforico-qaoa]] (paso 57: QUBO de coordinación sobre los 375 semáforos de esta red)
