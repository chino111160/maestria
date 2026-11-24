---
tipo: entidad
modulo: [M8]
tags: [tesis, synchrocity, sombra-digital, sumo, traci, wsl, validacion, grupo-de-investigacion]
fecha_creacion: 2026-11-24
fecha_actualizacion: 2026-11-24
fuentes: 1
estado: activo
---

# Digital_Shadows: repositorio del grupo y demo en WSL

Repositorio de código y datos del artículo «Vision- and V2I-based Digital Shadows of a Signalized Intersection» (Barbecho, Delgado y Dominguez, U. Cuenca), del grupo del director de la tesis ([Pablo Barbecho](pablo-barbecho.md)). Es un antecedente directo, del propio grupo, de la sombra digital de [SynchroCity](../tesis/protocolo.md): una sombra de una intersección semaforizada de Cuenca (la «Rusia») sobre SUMO. La relación exacta con cada objetivo específico no se ha analizado todavía.

- **Ubicación:** `tesis/sombra digital/Desarrollo y produccion/Digital_Shadows/` (130 MB). Tiene su propio git; el repo principal lo ignora. La copia del usuario es `chino111160/Digital_Shadows`.
- **Fuente de esta página:** la sesión del 2026-11-23/24, en la que se preparó el entorno, se ejecutaron las dos demos y se corrigió lo que impedía correrlas. No se leyó el artículo; lo descrito del método viene del código y de la ejecución.

## Las dos sombras

| Sombra | Entrada | Qué hace | Visor 3D |
|---|---|---|---|
| **Visión** | video del tramo (`rusia_tramo_000-180.mp4`) | YOLOv8 + ByteTrack + homografía; reconstruye en SUMO por TraCI, de forma estrictamente causal | `http://127.0.0.1:8301` |
| **Mensajes V2I** | CSV `inputs/cert/mc_<1\|2\|5>Hz_P<00–50>.csv` (frecuencia y pérdida de paquetes) | reproduce los mensajes con un retraso de 1 s y los aplica a una sombra en SUMO; dos SUMO-GUI (realidad y sombra) + visor | `http://127.0.0.1:8300` |

El criterio de causalidad se vigila con una **guardia** (`modo = assert`): ningún acceso puede usar un mensaje con marca de tiempo posterior a la decisión más el búfer. Es la misma idea de sincronización unidireccional físico → virtual que define a una sombra y no a un gemelo (ver [bitácora](../tesis/bitacora.md)).

## Entorno en WSL2 (Ubuntu, sin sudo)

- Todo vive en `~/ds`: `uv` → Python 3.10 → `~/ds/venv`, y un clon en `~/ds/Digital_Shadows` (saltos de línea LF).
- **SUMO 1.12.0 es obligatorio** (`eclipse-sumo`, `traci` y `sumolib` 1.12.0). Con 1.28 el pipeline cae con código 245 sin mensaje, incluso sin ventanas.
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

## Límites

- `--strict-net` no se probó en ejecución; solo se comprobó que 762 = 740 + 22 y que los OK no cambian.
- La tolerancia de 1,5 m sale de la medición en estas tres aristas; con otra red hay que revisarla.
- De la demo de visión solo se verificó la sonda de causalidad, no las métricas del artículo.
- No se ha cotejado con el artículo qué dice de los tramos fuera de red.
- El origen del código 4 sigue sin explicación; lo más probable es el cierre manual de las ventanas.

## Enlaces

- [Pablo Barbecho](pablo-barbecho.md) — director de tesis y autor del repositorio.
- [Artículo del SLR (OE1)](slr-articulo-oe1.md) — la revisión que ubica el hueco que esta línea de trabajo y SynchroCity pretenden llenar.
- [Bitácora](../tesis/bitacora.md), 2026-11-24.
