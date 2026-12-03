# Scripts de datos abiertos para la tesis

Los datos (`../conteos_movilidad_2023/`, `../conteos_movilidad_2023_procesado/`, `../osm/`) **no se versionan**. Solo estos scripts, que los regeneran. Se documentan en el wiki: `wiki/entidades/conteos-movilidad-2023.md`, `wiki/entidades/red-osm-cuenca.md` y `wiki/tesis/zona-de-estudio.md`.

Orden:

1. `python descargar_conteos_2023.py`: baja los 45 `.ods` de Cuenca en Datos, con licencia CC No Comercial.
2. `python conteos_2023_a_tabla.py`: genera la tabla larga, el resumen por conteo y `problemas.txt`. Usa `ods_reader.py`, porque pandas falla con las celdas que tienen errores de fórmula. **No guarda el nombre del aforador**, que es un dato personal.
3. `bash descargar_osm.sh`: extrae de Overpass las vías y las restricciones de giro del área definida en `consulta_overpass.txt` (unos 38 MB). Reintenta si Overpass está saturado.
4. `bash red_osm_a_sumo.sh [netconvert]`: crea la red SUMO de prueba. Por defecto usa SUMO 1.28.0 en WSL.
5. `python ubicar_conteos_en_osm.py`: ubica cada conteo en la red, primero por los nombres de calle y luego con `ubicacion_manual_conteos.csv`. Ese archivo es versionado y guarda las ubicaciones hechas a mano, con su referencia OSM, la confianza y el criterio. **Para sumar un nodo nuevo, añadir aquí su fila.**
6. `python candidatas_zona_estudio.py`: lista cada conteo con sus vecinas más cercanas. Necesita `sumolib`.
7. `python mapa_candidatas.py`: genera el mapa de las intersecciones candidatas, en PNG y PDF, en `sombra digital/Desarrollo y produccion/Reunion_DGM_EMOV/`. Necesita `matplotlib`.

Los pasos 1, 2 y 5 solo usan la biblioteca estándar de Python.
