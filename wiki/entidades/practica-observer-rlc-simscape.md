---
tipo: entidad
modulo: [M7]
tags: [practica, observadores, simscape, simulink, rlc, ackermann, principio-de-separacion, muestreo]
fecha_creacion: 2026-10-21
fecha_actualizacion: 2026-10-21
fuentes: 3
estado: activo
---

# Práctica: observador del RLC en Simscape Electrical (observer_rlc)

Práctica de clase (apuntes del 20-oct-2026, clase de observadores de [[m7-modelado-identificacion]]) que Efraín bosquejó en tres hojas manuscritas y en una captura de Simulink. Se construyó en [`Practicas/observer_rlc/`](<../../M7_Modelado e identificacion/Practicas/observer_rlc/>) como dos modelos `.slx` generados por script, y se amplió con el lazo cerrado (control más observador). Continúa la [[practica-rlc-espacio-de-estados]] (el mismo circuito, ahora con medición muestreada, ruido y estimación de la corriente).

## Qué contiene

| Archivo | Qué es |
|---|---|
| `observer_rlc_simscape.slx` + `crear_observer_rlc_simscape.m` | RLC serie en Simscape Electrical con ADC (retenedor de orden cero, T = 2 ms), ruido y bloque MATLAB Function `fcn observador` (lazo abierto: la fuente es un escalón de 10 V). |
| `control_observador_rlc_simscape.slx` + `crear_control_observador_rlc.m` | Lazo cerrado: la fuente controlada recibe `u(k) = sat(Nbar·r − Kc·x̂(k))`; el estado estimado vive en un `Unit Delay`. |
| `figs/` | Resultados y capturas de los dos diagramas. |

Los scripts crean el modelo, lo simulan y muestran las comprobaciones. Los parámetros (R, L, C, factores de desajuste, ruido, T, matrices) están en el Model Workspace del `.slx`.

## Diseño (valores verificados)

- **T = 2 ms**: con ese valor `expm(A·T)` reproduce el `G = [0.9213 7.2683; −0.0160 0.6015]` y `H = [0.0787; 0.0160]` de los apuntes (R = 20 Ω, L = 0.1 H, C = 220 µF). La corrección de lectura de las fotos fue `0.9813 → 0.9213` y `0.0757 → 0.0787`.
- **Observador**: `Ke = acker(G', C', [0.5 ± 0.6j]) = [0.5227 0.0350]`. Con `Ke = [1.5227 0.378]`, tal como se lee en la foto, `G − Ke'·C` tendría autovalores `0.03 ± 1.59j` (inestable): se asumió un error de lectura. Los polos `z₁, z₂` no se leían en los apuntes; los fijó Claude y quedan en una línea del script.
- **Planta imperfecta** (de los apuntes): `R·0.9, L·1.5, C·1.1` (el observador usa los valores nominales). El `1.5` de L podría ser `1.05`.
- **Observabilidad**: `N = [C; C·G] = [1 0; 0.9213 7.2683]`, determinante 7.27 ≠ 0.
- **Muestreo**: el modo oscilatorio tiene periodo 33.4 ms, o sea 16.7 muestras por periodo con T = 2 ms (`fs = 500 Hz`, unas 11 veces el ancho de banda de 44 Hz).
- **Cambio respecto al código de los apuntes**: el bloque devuelve `x̂(k)` (antes de actualizar) y no `x̂(k+1)`, para comparar con el estado real en el mismo instante; sin ese cambio el error inicial mostraba 1.69 V en lugar de 0.5 V por el adelanto de una muestra.

## Resultados

**Observador en lazo abierto** (planta exacta, sin ruido, contra `e^(At)`): diferencia de 7.5e-8 V en `vc` y 1.0e-8 A en `i`. Con la planta imperfecta y ruido de 0.05 V, observador iniciado en `[−0.5; 0.15]` (real `[0; 0]`): el error de `i` baja de 20 mA desde los 14 ms y el de `vc` de 0.2 V desde los 26 ms; error RMS tras 30 ms de 0.112 V en `vc` y 4.5 mA en `i` (0.046 V y 3.0 mA con la planta exacta). El desajuste del modelo y el ruido explican que el error no llegue a cero: `e(k+1) = (G − Ke'C)e + (G_p − G)x + (H_p − H)u − Ke'v`.

**Lazo cerrado** (controlador con polos continuos −100 ± 100j, `z = 0.8024 ± 0.1627j`; `Kc = [−0.5563 −2.3956]`, `Nbar = 0.4437`):

- **Principio de separación**: los autovalores del sistema aumentado `[x; e]` son exactamente la unión de los del controlador y los del observador (`0.5 ± 0.6j` y `0.8024 ± 0.1627j`).
- **Con la planta imperfecta y ruido**: sobreimpulso de `vc` 29.6 % y asentamiento (2 %) 65.5 ms en lazo abierto, y 12.0 % y 51.0 ms en lazo cerrado con estado estimado; `|u|` máximo 10.6 V; error RMS de estimación tras 30 ms de 0.046 V en `vc` y 2.8 mA en `i`.
- **Estado estimado frente a estado real** (modelo discreto de la planta imperfecta, sin ruido): 11.9 % de sobreimpulso con el estimado y 13.4 % con el real; diferencia máxima en `vc` de 0.55 V (efecto del error inicial del observador). Con la planta exacta, la diferencia baja a 1.7e-2 V desde los 30 ms.
- **Validación del `.slx`**: Simscape contra el mismo lazo discreto en MATLAB, planta exacta y sin ruido: 3.4e-8 V.

## Detalles técnicos que costaron tiempo

- **Fuente controlada**: no está en `ee_lib` sino en la Foundation Library (`fl_lib/Electrical/Electrical Sources/Controlled Voltage Source`); sus puertos son `LConn(1)` = +, `RConn(2)` = −, `RConn(1)` = entrada de control (comprobado por simulación).
- **Lazo algebraico**: un solo bloque MATLAB Function con `persistent`, cuya salida `u` dependiera de la medición del mismo instante, producía un lazo algebraico con la red Simscape. Se resolvió con la estructura estándar: `x̂(k)` en un `Unit Delay`, un bloque `controlador` (entradas `x̂` y `r`) y otro `observador` (entradas `x̂`, `u`, `y`).
- Los bloques de la biblioteca de Simscape tienen nombres con saltos de línea en la ruta; el script los busca con `find_system(lib, 'Name', ...)`.

## Límites

- Los resultados RMS corresponden a una sola realización del ruido (semilla 7).
- No se modeló la cuantización del ADC (hay un bloque `Quantizer` disponible).
- El controlador y el observador están diseñados con polos elegidos por Claude; el observador es solo algo más rápido que el controlador (`|z|` 0.781 contra 0.819), lo que da un compromiso razonable con el ruido, pero no es un diseño óptimo. Un filtro de Kalman ([[filtro-de-kalman]]) es el refinamiento natural si se conocen las varianzas.
- Solo se probó con MATLAB R2026a (Simulink, Simscape y Simscape Electrical 26.1).

## Fuentes

- Tres fotos de los apuntes de Efraín (diagrama del modelo, código de `fcn`, análisis inverso y observabilidad, tiempo discreto, `c2d`; 20-oct-2026) y su captura del modelo `observer_rlc_simscape` en Simulink.
- [`M7_Modelado e identificacion/06_Observers.pdf`](<../../M7_Modelado e identificacion/06_Observers.pdf>) y [`04_StateSpace.pdf`](<../../M7_Modelado e identificacion/04_StateSpace.pdf>) como marco teórico.
- Scripts y modelos de [`Practicas/observer_rlc/`](<../../M7_Modelado e identificacion/Practicas/observer_rlc/>).

## Ver también

[[observadores-de-estado]], [[control-por-realimentacion-de-estados]], [[controlabilidad-y-observabilidad]], [[sistemas-lti-discretos]], [[practica-rlc-espacio-de-estados]], [[espacio-de-estados]]
