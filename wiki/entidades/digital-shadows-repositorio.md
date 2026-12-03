---
tipo: entidad
modulo: [M8]
tags: [tesis, synchrocity, sombra-digital, sumo, traci, wsl, validacion, grupo-de-investigacion]
fecha_creacion: 2026-11-24
fecha_actualizacion: 2026-12-03
fuentes: 2
estado: activo
---

# Digital_Shadows: repositorio del grupo y demo en WSL

Repositorio de código y datos del artículo «Vision- and V2I-based Digital Shadows of a Signalized Intersection» (Barbecho, Delgado y Dominguez, U. Cuenca), del grupo del director de la tesis ([Pablo Barbecho](pablo-barbecho.md)). Es un antecedente directo, del propio grupo, de la sombra digital de [SynchroCity](../tesis/protocolo.md): una sombra de una intersección semaforizada de Cuenca (la «Rusia») sobre SUMO. La relación exacta con cada objetivo específico no se ha analizado todavía.

- **Ubicación:** `sombra digital/Desarrollo y produccion/Digital_Shadows/` (130 MB). Tiene su propio git; el repo principal lo ignora. La copia del usuario es `chino111160/Digital_Shadows`.
- **Fuentes de esta página:** la sesión del 2026-11-23/24 (entorno, dos demos, correcciones) y el artículo en PDF (`sombra digital/Desarrollo y produccion/Vision and V2I-based Digital Shadows of a.pdf`, 8 págs.), leído el 24-nov solo para cotejar los límites de abajo. La descripción del método viene del código y de la ejecución; la relación con cada objetivo de la tesis sigue sin analizarse.

## Las dos sombras

| Sombra | Entrada | Qué hace | Visor 3D |
|---|---|---|---|
| **Visión** | video del tramo (`rusia_tramo_000-180.mp4`) | YOLOv8 + ByteTrack + homografía; reconstruye en SUMO por TraCI, de forma estrictamente causal | `http://127.0.0.1:8301` |
| **Mensajes V2I** | CSV `inputs/cert/mc_<1\|2\|5>Hz_P<00–50>.csv` (frecuencia y pérdida de paquetes) | reproduce los mensajes con un retraso de 1 s y los aplica a una sombra en SUMO; dos SUMO-GUI (realidad y sombra) + visor | `http://127.0.0.1:8300` |

El criterio de causalidad se vigila con una **guardia** (`modo = assert`): ningún acceso puede usar un mensaje con marca de tiempo posterior a la decisión más el búfer. Es la misma idea de sincronización unidireccional físico → virtual que define a una sombra y no a un gemelo (ver [bitácora](../tesis/bitacora.md)).

## Entorno en WSL2 (Ubuntu, sin sudo)

- Todo vive en `~/ds`: `uv` → Python 3.10 → `~/ds/venv`, y un clon en `~/ds/Digital_Shadows` (saltos de línea LF).
- **SUMO 1.12.0 es la versión soportada** (`eclipse-sumo`, `traci` y `sumolib` 1.12.0; la que fija el README del repo). **No se actualizó**: el pipeline de visión hace caer SUMO (código 245, sin mensaje, también sin ventanas) desde la 1.18.0 hasta la 1.28.0, la última; ver [«Actualizar SUMO»](#actualizar-sumo-por-que-no-se-subio-de-version).
- Scripts nuevos en el repo: `scripts/wsl/setup_wsl.sh` (instala el entorno) y `scripts/wsl/run_demo.sh` con los modos `vision`, `vision-gui`, `messages [CSV]`, `messages-smoke` y `readout`.
- Las ventanas SUMO-GUI salen por WSLg (`DISPLAY=:0`); los visores 3D se abren en el navegador de Windows.
- Desde la copia de Windows hay que pasar los `.sh` por `sed 's/\r$//'` al clon (`core.autocrlf=true` los deja con CRLF y los rompe).
- `ffplay` no está instalado (`sudo apt install ffmpeg`); sin él la demo de visión corre sin ventana de video.

## Qué se corrigió en el repo

Commits en la copia del usuario (`3e3e23a`, `59dc4ff`, `c781d98`), ya subidos a `chino111160/Digital_Shadows`; el repo del director no se tocó.

1. **Guardia de procedencia → aviso.** Los md5 fijados en `scripts/paper_figures/common.py` vienen del árbol interno de los autores y no coinciden con la versión pública; abortaba la demo. Ahora avisa y sigue; `DS_STRICT_PROVENANCE=1` la vuelve estricta.
2. **Tolerancia a `ffplay` ausente** y creación del directorio de datos del modo `readout`.
3. **Validación `FUERA_DE_RED`** (ver abajo).
4. **Lanzador con código de salida 0** (`vista_dos_ventanas_3d.sh`).
5. README: sección de WSL2 y nota sobre `FUERA_DE_RED`.

## Por qué había 740 FAIL, y qué se hizo

El reproductor compara, tras cada tick de 0,1 s, la posición ordenada con la que SUMO reporta tras `moveToXY`: OK ≤ 0,1 m, WARNING ≤ 0,5 m, FAIL > 0,5 m. En `mc_2Hz_P00.csv` salían 21 238 OK, **22 WARNING y 740 FAIL**, con un error máximo de 28,47 m.

**Causa (verificada en `validation_log.csv` y en la red):** todos los WARNING y FAIL estaban en las tres aristas de salida `-E3` (90,8 m), `-E5` (65,1 m) y `-E6` (40,9 m), que en `intersection_rusia.net.xml` son callejones sin salida. El CSV sigue moviendo al vehículo en línea recta más allá del final de la arista; SUMO no puede colocarlo donde no hay calle y lo deja congelado a ~1 m del extremo, así que el error crece ~1,4 m por tick hasta que el vehículo se retira por timeout. Afectó a 42 de los 62 vehículos; ningún tick dentro de la intersección ni en las aproximaciones falló.

**Solución (opción elegida por el usuario):** esos ticks se reportan aparte con estado `FUERA_DE_RED` y salen de OK/WARN/FAIL y del error de posición. Un tick califica solo si (1) su estado bruto no es OK, (2) el carril es un callejón sin salida, (3) el punto ordenado está en el final del carril o más allá (tolerancia de 1,5 m por el clamp de ~1 m) y (4) el punto leído por SUMO queda por detrás del ordenado a lo largo del carril. `summary.json` añade `n_FUERA_DE_RED` y `error_pos_m_bruto_max`; `--strict-net` restaura la clasificación anterior.

## Resultados verificados

| | Visión | Mensajes V2I (`mc_2Hz_P00`, 180 s) |
|---|---|---|
| Resultado | sonda de causalidad **PASS**: 70 vehículos dibujados, 0 interpolaciones a través de huecos | guardia **PASS**: 26 426 accesos, 0 violaciones, adelanto máximo 0,447 s |
| Estados / vehículos | — | 22 000 estados, 62 vehículos, 0 teletransportes, 62 retiros por timeout |
| OK / WARN / FAIL | — | 21 238 / 0 / 0, más **762 FUERA_DE_RED** (= 22 + 740) |
| Error de posición máx. | — | **0,081 m** (bruto con fuera de red: 28,47 m) |
| Retardo efectivo | — | error máximo 0,048 s |

Procedencia de los estados V2I: 17 576 interpolados, 4 208 observados y 216 inciertos. El visor de visión terminó en `ENDED` con `steps=5325 dropped=0`.

## Lanzador de la sombra de mensajes y código de salida

`messages` deja las dos ventanas SUMO-GUI abiertas a propósito para inspeccionar el estado final: al terminar la simulación cada una muestra «Simulation ended» y hay que pulsar **Yes** y cerrar la ventana (o Ctrl+C). Antes no había forma de saber si la sesión había terminado bien; una vez salió con código 4, que no se pudo reproducir ni explicar. Ahora el script termina con `exit 0` y, tras completarse la corrida, Ctrl+C o SIGTERM también dan 0 (antes de completarla conservan 143/130).

Verificado: en modo sin ventanas, TERM antes de terminar → 143 y sesión completa → 0; con las dos ventanas reales, cerrarlas a mano → `codigo de salida del lanzador = 0` (corrida `demo_095040`, 2026-11-24).

## Actualizar SUMO: por qué no se subió de versión

(Qué significa para la tesis, y las reglas para la red de Cuenca: [[../conceptos/sumo-traci]].)

El 2026-11-24 se intentó pasar a la última versión (PyPI `eclipse-sumo` 1.28.0). La sombra de mensajes funciona con ella (mismas métricas que con 1.12, salvo 517 rutas diferidas frente a 525), pero la de visión no.

- **Síntoma:** `--readout` muere en `simulationStep` con `Connection closed by SUMO`; el proceso de SUMO sale con 245 a través del envoltorio de pip (= −11 mod 256); ejecutando el binario real el código es 139, **SIGSEGV confirmado**.
- **Reproducción mínima, sin TraCI:** los 982 comandos TraCI grabados se redujeron con ddmin a 9 y luego a un archivo de rutas de 7 líneas: `sumo -n intersection_rusia.net.xml -r crash.rou.xml -e 60` (dos vehículos en el carril 2 de `E1`, rutas `E1 -E3` y `E1 -E6`). Sale con 0 en 1.12.0 a 1.17.0 y **con 139 en todas las versiones desde la 1.18.0** hasta la 1.28.0 (las 18 versiones de PyPI probadas). Justo antes de caer, uno de los vehículos está en el carril interno `:J5_9_1` del cruce y el otro se acerca por `E1_2`.
- **Qué no es:** no lo causa un `changeTarget` fallido. 1.28 solo cambia el texto del error («unreachable» en vez de «No route found»); comprobar la alcanzabilidad para no hacer esa llamada no evita la caída (probado y descartado). Tampoco cambian el resultado las opciones de colisión, `--ignore-junction-blocker`, `--lanechange.duration` ni el reenrutado.
- **Qué la necesita:** dos vehículos que van a enlaces en conflicto del mismo cruce (`E1 -E3` y `E1 -E6`) y están en el mismo carril de `E1`; ni TraCI, ni `moveToXY`, ni semáforo, ni el paso de simulación influyen (el `moveToXY` y el `remove`+`add` que parecían necesarios en la reproducción de 982 comandos eran un artefacto). Desaparece con `--no-internal-links true` (interviene el manejo de carriles internos), pero eso cambia el modelo, así que no es solución; también desaparece al regenerar el cruce con `netconvert`, así que depende de la geometría interna exacta.
- **1.17.0 tampoco sirve como reemplazo:** pasa la sonda (70 dibujados, 3 `remove+add` / 63 `changeTarget`, igual que 1.12) y dibuja los mismos carriles, pero `exit_frames` cambia en los 8 vehículos que salen al sur (unos 140 fotogramas menos).
- **Decisión:** se queda 1.12.0. La reproducción mínima, la bisección y el borrador del issue (`ISSUE.md`) quedaron en `docs/sumo_crash_1_18/` del repo. El 2026-11-24 se presentó como [eclipse-sumo/sumo#19197](https://github.com/eclipse-sumo/sumo/issues/19197) desde la cuenta del usuario, con la red (generada con netedit 1.12.0, del repo del director) incrustada en el texto; el director no lo había confirmado. No se encontró un issue existente igual (el #13994, también de 1.18.0, es de sublane y `moveToXY`). Pendiente: revisar si responden o lo corrigen antes de pasar de 1.12.0.
- **Respuesta del mantenedor (2026-11-26):** Jakob Erdmann (`namdre`) contestó en el issue que **el fallo está en la red, no en SUMO**. Según él, los nombres y el orden de los carriles internos son inconsistentes y el error desaparece al abrir y guardar la red con netedit 1.12.0. Cree que un proceso propio la modificó después de que netedit la escribiera y recomienda reconstruirla con la última versión de netconvert/netedit. **Verificado el mismo día:**
  - Al volver a guardar la red con `netconvert -s` (1.12.0 o 1.28.0), el repro sale con 0 en 1.12.0, 1.17.0, 1.18.0 y 1.28.0. Con la red original sigue cayendo desde la 1.18.0.
  - En la red original, la conexión `E1_1 → -E3_1` (por `:J5_20_0`) está al final de la lista y fuera de secuencia, lo que indica que se añadió a mano o por script después de guardar con netedit. El giro a la izquierda `E1_2 → -E6` va por `:J5_11_0` → `:J5_17_0`.
  - Al volver a guardar, se mantienen las mismas 5 conexiones desde `E1`, pero se renumeran los carriles internos (p. ej., `:J5_9_2`, `:J5_12_0`) y cambian algunas formas (`shape`).
  - netconvert 1.12.0 avisa de conexiones múltiples hacia `-E3_1`, `-E5_0` y `-E3_0`.
  - **Sombra de visión con la red regenerada (probado el 2026-12-03).** Se corrió el `readout` en tres copias del clon. En las copias con la red regenerada, el `lane_map.yaml` se volvió a derivar con `scripts/derive_sumo_lane_map.py --write`: pasan los 5 controles y el ancla, y solo cambian los IDs de los carriles internos. El propio `lane_map.yaml` original anota la conexión añadida: «additive net-edit :J5_20 (oeste-c2→este-c2, v117)».

    | Corrida | Termina | Sonda | Vehículos iguales a A (6 columnas) | Lecturas | Lecturas a más de 0,5 m de A |
    |---|---|---|---|---|---|
    | A: 1.12.0, red original (base) | sí, 39 s | PASS, 70 dibujados, 3 remove+add / 63 changeTarget | — | 31 440 | — |
    | B: 1.12.0, red regenerada | sí, 40 s | igual que A | 65/70 | 31 440 | 1 003 (3,2 %) |
    | C: 1.28.0, red regenerada | **sí, 43 s (antes caía)** | igual que A | 50/70 | 30 121 | 1 630 |

    - **Efecto de la red (A frente a B), pequeño y localizado.** Afecta a 5 vehículos que salen al este (`v1`, `v31`, `v34`, `v65`, `v87`): `exit_frames` baja entre 0 y 7 fotogramas, `entry_frames` cambia en 3 y algunos tramos caen en otro carril interno. Es la zona de la conexión añadida y de los avisos de netconvert sobre `-E3`.
    - **Efecto de la versión (B frente a C), grande.** Cambia `exit_frames` en 19 vehículos:
      - las 8 salidas al sur tienen unos 140 fotogramas menos, lo mismo que ya daba 1.17.0;
      - las salidas al oeste tienen entre 150 y 170 más.

      Además hay 1 319 lecturas menos y 10 vehículos con avisos `Vehicle '…' is not known` (2 en la base). No se investigó la causa; es coherente con el cambio de dinámica entre versiones de [[sumo-traci]] §4.
    - **Conclusión:** regenerar la red resuelve la caída, y la 1.28 es utilizable. Pero las cifras del artículo del grupo solo se reproducen con 1.12.0 y la red original. Para la tesis lo que importa es fijar una versión y no mezclarlas. Cambiar la red publicada del repo del director requiere su visto bueno.
    - Copias de la prueba en WSL: `~/ds/vt_A`, `vt_B` y `vt_C`, con logs en `~/ds/vt_*.log`.

## Límites verificados

1. **`--strict-net`, probado en ejecución** (`causal_player.py` sobre `mc_2Hz_P00.csv`, 180 s, SUMO 1.12.0): por defecto 21 238 OK / 0 / 0, 762 `FUERA_DE_RED`, error 0,081 m; con `--strict-net` 21 238 / 22 WARN / 740 FAIL, error 28,47 m. Es el resultado original, así que la reclasificación no altera los OK.
2. **Tolerancia de 1,5 m:** en los 762 ticks el punto leído por SUMO queda a ≤ 1,035 m del final del carril (mínimo ≈ 0 m) y el máximo es casi igual en las tres aristas (−E3 1,008, −E5 1,019, −E6 1,035) pese a medir 91, 65 y 41 m, así que no depende del largo de la arista. Deja ~0,46 m de holgura. **Sin resolver:** el ~1 m no se pudo reproducir en un experimento sintético (con `keepRoute=2` SUMO deja el vehículo fuera de red en el punto exacto), por lo que no se sabe cómo varía con otro tipo de vehículo o con otra red; con otra red hay que volver a medirlo con este mismo análisis.
3. **Métricas del artículo (visión):** no reproducidas. El artículo (8 págs.) da la Tabla II sobre la grabación completa de 282,7 s: detección 104/106 = 0,981, ruta completa 100/106 = 0,943. La demo corre el tramo de 180 s. `scripts/evaluate_shadow_fidelity.py` sobre ese tramo da 70 vehículos de sombra y 73 cruces de referencia (el artículo también dice 73 en el tramo etiquetado), pero 67 emparejados y 6 pérdidas con sus ventanas de 1,0/1,25 s, y 68 y 5 con la ventana de 1,9 s del artículo. El artículo implica ≈ 71 de 73 en el tramo (inferencia: 104 menos los 33 de fuera del tramo). Ese evaluador es un emparejador anterior (categorías completo/parcial/fantasma, no el húngaro con bandas léxicas del artículo); el script que produce la Tabla II no se encontró en el repo.
4. **Tramos fuera de red en el artículo:** no hay mención. En las 8 páginas no aparecen las aristas sin salida, `FUERA_DE_RED` ni la clasificación OK/WARN/FAIL; el error de posición del artículo es el de GPS (0, 1,5 y 5 m) en los mensajes. La validación contra la lectura de SUMO es del repo, no una métrica publicada. Sí coincide la escala de la corrida: 62 vehículos reconstruidos en la ventana de 180 s, 59 cruzan. El escenario de la demo (`mc_2Hz_P00`: 2 msg/s, 0 % de pérdida) no es el de reporte del artículo (2 msg/s, 50 % de pérdida, 1,5 m de GPS), y su Tabla I (detección 0,814) necesita además el emparejador y 50 repeticiones, que no se ejecutaron.
5. **Causa de la caída de SUMO ≥ 1.18:** acotada y con reproducción mínima (sección anterior), pero no explicada: no se miró el código fuente de SUMO ni se obtuvo un backtrace (no hay gdb en el entorno).

Sigue sin explicación el código 4 de una ejecución anterior del lanzador; lo más probable es el cierre manual de las ventanas.

## Enlaces

- [Pablo Barbecho](pablo-barbecho.md) — director de tesis y autor del repositorio.
- [Artículo del SLR (OE1)](slr-articulo-oe1.md) — la revisión que ubica el hueco que esta línea de trabajo y SynchroCity pretenden llenar.
- [Bitácora](../tesis/bitacora.md), 2026-11-24.
