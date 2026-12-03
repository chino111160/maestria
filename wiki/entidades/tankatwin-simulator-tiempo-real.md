---
tipo: entidad
modulo: [M6, M7, M8]
tags: [tiempo-real, simulacion, multitanque, jitter, linux-rt, plecs, arduino, runge-kutta, control-on-off, gemelo-digital]
fecha_creacion: 2026-12-03
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# tankatwin_simulator: el modelo de dos tanques, del Simulink al tiempo real duro

Es material didáctico del **Taller RT 2026** (archivos del 26-ago-2026), hecho por [[galo-guzman]]: su nombre y su correo están en el `pyproject.toml`. Es **un solo modelo**, el de los dos tanques acoplados del multitanque, escrito siete veces. Cada versión baja un nivel hacia el tiempo real duro, y al final hay un script que mide el jitter.

**Fuente:** `Automatizacion/laboratorio/TallerRT_2026/tankatwin_simulator.zip` (84 archivos, unos 10 MB, la mayoría binarios compilados). No se ejecutó nada: se leyó el código y se analizó el CSV grabado.

## El modelo
Es igual en todas las versiones de código:

- dh₁/dt = (q₁ − q₂)/A₁ y dh₂/dt = (q₂ − q₃)/A₂.
- La bomba es todo o nada: q₁ = 66.66 cm³/s.
- Las salidas siguen la ley de **Torricelli**: qᵢ = uᵢ · s · c · √(2g·h).
  - s es el área del orificio: 0.85 cm de diámetro en el tanque 1 y 0.75 cm en el tanque 2.
  - c = 1/√(1+k) es el coeficiente de la válvula, con k₁ = 0.278 y k₂ = 0.
  - uᵢ ∈ {0, 1} indica si la válvula está abierta.
- A = 0.0429 m² = 429 cm² y g = 980 cm/s².
- Se integra con **Runge-Kutta de orden 4** (`ode4_step`). Los niveles se recortan a ≥ 0.
- El controlador de ejemplo es **todo o nada con histéresis de ±0.5 cm**: mantiene h₁ en 10 cm abriendo y cerrando la válvula de salida del tanque 1.
- Cada paso guarda en un CSV la marca de tiempo, el tiempo de cómputo, la iteración, la salida y el mando.

## Las siete versiones

| Carpeta | Qué agrega |
|---|---|
| `0. matlab` | Simulink: `tankatwin_ol` (lazo abierto), `tankatwin_pid`, `model_twotank` y `model_twotank_rt`, con los parámetros en `startTankPars.m` |
| `1. python` | Clase base abstracta (`TankatwinABC`) y simulador con `numpy`. Para ir al ritmo del reloj **duerme lo que sobra del período**, mide el cómputo con `perf_counter_ns` y marca un *overrun* si el paso no termina a tiempo |
| `2. win32` y `3. linux` | Lo mismo en C11 (`gcc -std=c11 -Wall -O2`) |
| `4. arduino` | Lo mismo con `micros()`, enviando el CSV por el puerto serie a 921 600 baudios |
| `5. linux_rt` | **Tiempo real en Linux:** `mlockall` para que la memoria no se pagine, el proceso **fijado a la CPU 2**, `SCHED_FIFO` con prioridad 80 y `clock_nanosleep` con hora **absoluta** (`TIMER_ABSTIME`), para que el retraso no se acumule |
| `6. plecs` | Modelo PLECS y **código C generado para el PLECS RT Box 1** (ARM, `arm-none-eabi`) |
| `time_analysis.py` | Jitter (intervalo real menos período nominal) y tiempo de cómputo: estadísticas con descarte de valores atípicos por IQR, cuenta de *overruns* y 4 gráficas (series e histogramas) |

La progresión es la lección: **el mismo cálculo** pasa de un intérprete a C, a un microcontrolador sin sistema operativo, a Linux con planificación de tiempo real y a un equipo de tiempo real dedicado.

## Lo que muestran los datos grabados
`3. linux/tankatwin_data.csv` tiene **10 000 muestras** con un período nominal de **100 µs**, en Linux normal, sin tiempo real. El nivel sube de 0 a 0.155 cm, lo que da 1 s simulado: cuadra con 66.66/429 cm/s.

| Medida | Valor |
|---|---|
| intervalo real medio / mediana | **164.8 / 161.7 µs** |
| mínimo / máximo | 122 / **779 µs** |
| desviación estándar | 17 µs |
| percentil 99 | 215 µs |
| tiempo de cómputo del paso RK4 (mediana / máx.) | **176 ns** / 31 µs |

**El modelo tarda unos 0.2 µs; casi todo el resto del período lo pone el sistema operativo.** El lazo nunca alcanza los 100 µs pedidos, y en el peor caso se atrasa casi 8 veces el período. Eso es lo que corrige `5. linux_rt`, pero no hay datos grabados de esa versión para comparar. Medir las dos es el experimento natural.

## Inconsistencias encontradas
1. **Parámetros distintos entre MATLAB y el código.** `startTankPars.m` usa A = 383 cm² y 0.65 cm de diámetro en la salida del tanque 2; el código usa 429 cm² y 0.75 cm. Hay que confirmar cuál corresponde al equipo real antes de usarlo para identificar el sistema.
2. En `linux_rt`, `PERIOD_NS` vale 1 s, pero el comentario dice «1 ms».
3. En `time_analysis.py`, el período por defecto (100 µs) y la ruta por defecto (`c/`) no corresponden a lo que hay en el zip: las versiones entregadas usan `STEP_TIME_S` = 1 s y la carpeta es `3. linux/`. Los datos se grabaron con otra configuración.
4. La versión de **Arduino controla la bomba**, no la válvula como las demás. Además mide el período desde el disparo anterior (`t1 = t2`), así que el retraso se acumula: es el error que `linux_rt` evita con la hora absoluta.
5. El `pyproject.toml` busca el paquete en `src/`, que no existe, así que `pip install .` no lo encuentra. Funciona ejecutándolo desde la carpeta.
6. Un comentario dice que la gravedad está en «cm²/s»; son cm/s².

## Conexión con la maestría y con automatización + IA
- **M8 / gemelo del multitanque.** [[dt-multitanque-gemelo-digital]] es el gemelo visual (`Tankatwin.exe`, OPC UA). Este simulador es el **modelo físico por dentro**, con código abierto, del mismo equipo. El control todo o nada con histéresis es el de la práctica 3 del laboratorio.
- **M6 (tiempo real).** [[planificacion-tiempo-real-rta]] da la teoría (cota de Liu y Layland, tiempo de respuesta). Aquí está la medición: período, jitter, *overrun*, afinidad de CPU, `SCHED_FIFO`, memoria bloqueada y espera absoluta frente a relativa. Va con el proyecto RTOS de [[proyecto-final-m6-rtos-verificacion-ia]].
- **M7 (modelado).** Es el modelo no lineal de tanques que se linealiza alrededor de un punto de operación. La versión RK4 en Python sirve para generar datos de [[identificacion-de-sistemas]] y comparar con los del equipo real.
- **Tesis (SynchroCity).** La estructura es la de una sombra digital: modelo, reloj, registro con marca de tiempo y análisis de latencia. El jitter y el atraso medidos aquí son la métrica de **sincronización** que la tesis debería reportar: cuánto se atrasa la sombra respecto del mundo físico, y con qué dispersión. Ver [[protocolo]].

Otro lazo de período fijo con hardware real: [[pendulo-qube-servo-swingup]] (QUARC a 2 ms).

## Pendiente
- Ejecutar `linux_rt` (en WSL o en una Raspberry Pi con kernel PREEMPT_RT) con el mismo período y comparar su jitter con el del CSV de Linux normal.
- Confirmar los parámetros físicos reales del multitanque.
- El modelo PLECS (`tankatwin.plecs`) y los `.slx` no se abrieron.
