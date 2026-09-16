---
tipo: modulo
modulo: [M7]
tags: [modelado, identificacion-de-sistemas, control, filtro-de-kalman]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 10
estado: activo
---

# M7 — Modelado e Identificación de Sistemas

Fuente cruda: [`../../M7Modelado e identificacion/`](<../../M7Modelado e identificacion/>)

Temario según numeración de clases: introducción, sistemas LTI, modelado paramétrico, espacio de estados, filtro de Kalman, observadores, validación de modelos. Módulo con actividad muy reciente (varias carpetas de simulaciones `choi1/2/3`, script `modeloValvula_v2.m`, `.mat` de modelos de válvula proporcional).

## Fuentes ingeridas

- [x] `01_Intro.pdf` (2026-09-16) — introducción a identificación de sistemas, LS, identificación gráfica, familia AR/MA/ARMA/ARX/ARMAX/OE/Box-Jenkins, calidad del modelo, ejemplos aplicados (granja eólica, circuito de molienda de cemento). Profesor: [[luis-ismael-minchala]].
- [x] `02_LTI_systems.pdf` (2026-09-16) — sistemas LTI discretos (secuencias, convolución, LCCDE), respuesta en frecuencia y transformada de Fourier, autocorrelación/periodograma de procesos estacionarios, formalización π/ψ de AR/MA/ARMA. Incluye **Assignment no. 1** (9 ejercicios) — ver [estudio/pendientes](../estudio/pendientes.md).
- [x] `valve_id_matlab/` + `valve_id_julia/` (2026-09-16) — proyecto de identificación de válvula de control proporcional resuelto en paralelo en MATLAB y Julia (resultados numéricos casi idénticos, validación cruzada). Ver [[proyecto-identificacion-valvula-control]], [[identificacion-grafica]], [[sintonia-pid]].
- [x] `03_parametricModeling.pdf` (2026-09-16) — ecuaciones de Yule-Walker, LS aplicado a ARX (formulación completa, interpretación geométrica, LS ponderado), mínimos cuadrados recursivos (RLS, RELS, RAML), señales de excitación PRBS. Incluye **Activity no. 1**, **Activity no. 2** y **Assignment no. 2** — ver [estudio/pendientes](../estudio/pendientes.md).
- [x] `choi3 simulaciones/` (2026-09-16) — práctica resuelta de `03_parametricModeling.pdf`: `yuleWalker_fo.m`/`yuleWalker_so.m` (Yule-Walker orden 1 y n, ver [[ecuaciones-yule-walker]]), `idEx.m` (Activity no. 2, ajuste polinomial), `minimos_recursivos.m` (RLS completo con PRBS, ver [[minimos-cuadrados-recursivos]]), `ler.m` (LS por lotes + RLS, con un bug menor: referencia `data2.txt` que no existe en la carpeta), `rlc_diffEq.m` (circuito RLC en espacio de estados — resulta ser directamente el ejemplo de código de `04_StateSpace.pdf` slide 13, con parámetros propios). `lsr_motor_simulink.slx` no revisado (requiere Simulink).
- [x] `04_StateSpace.pdf` (2026-09-16) — definiciones de espacio de estados, linealización, función de transferencia matricial, discretización, formas canónicas (controlable/observable/diagonal/Jordan), no unicidad de la representación, matriz de transición, controlabilidad y observabilidad con ejemplos numéricos (`ctrb`/`obsv`). Incluye **Activity No. 1** (intercambiador de calor) — ver [estudio/pendientes](../estudio/pendientes.md).
- [x] `05_Kalman_Filter.pdf` (2026-09-16) — filtro de Kalman completo (predicción-actualización), su equivalencia formal con RLS de la clase 3, ejemplo escalar resuelto numéricamente, filtrado de ruido, estimación de estado, extensión EKF. Los archivos de ejemplo EKF (`battmodel.m`, `ekf.m`) que la clase referencia **no están en el vault**.
- [x] `06_Observers.pdf` (2026-09-16) — observador de orden completo, condición necesaria/suficiente (observabilidad), dinámica del error, fórmula de Ackermann, ejemplo de motor DC (deadbeat vs. Bessel), caso de estudio de péndulo invertido (observabilidad según qué se mide). Incluye **Class activity** (motor DC con `Ts=50ms`) — ver [estudio/pendientes](../estudio/pendientes.md).
- [x] `07_ModelValidation.pdf` (2026-09-16) — cierre del ciclo de identificación: selección de estructura preliminar (ETFE, orden vía covarianza de regresores), FIT%, validación cruzada, análisis de residuos (blancura, correlación cruzada, test de Ljung-Box), diagnóstico de qué hacer si falla. Tarea final reutiliza `valve.txt` — ver [estudio/pendientes](../estudio/pendientes.md).
- [x] `choi2 simulaciones/` (2026-09-16) — práctica de `02_LTI_systems.pdf` (no de modelado paramétrico, corrección de una nota anterior): convolución animada, filtro de media móvil (coautoría real del profesor), periodograma (reproduce el ejemplo de temperaturas de Inglaterra del deck), análisis Fourier de audio. Ver [[practica-choi2-lti-dsp]].

Con esto, **la serie completa de 7 clases de M7 está ingerida** (01–07), junto con todos los proyectos/prácticas resueltas encontradas en el vault (`valve_id_matlab/julia`, `choi1/2/3`).

## Fuentes detectadas (aún sin ingerir — bajo valor o no accesibles)

- Ljung — System Identification: Theory for the User; Box/Jenkins/Reinsel/Ljung — Time Series Analysis; Landau — Digital Control Systems (libros de referencia completos — se citan puntualmente desde las páginas de concepto, no se ingieren como libro)
- `airquality.csv`, `SeriesF.txt` (datasets de práctica, ya referenciados indirectamente vía los ejemplos de R/MATLAB de las clases)
- `Calendario Modelado e identificación.html` — revisado: es un guardado roto de una página web dinámica (parece un shell de una app, no un calendario real), sin contenido de fechas extraíble
- `lsr_motor_simulink.slx` — modelo de motor en Simulink (RLS), no se puede leer como texto

## Conceptos generados

[[identificacion-de-sistemas]], [[metodo-minimos-cuadrados]], [[identificacion-grafica]], [[modelos-lineales-de-series-temporales]], [[calidad-del-modelo-y-diseno-experimental]], [[procesos-estocasticos-y-ruido-blanco]], [[sistemas-lti-discretos]], [[respuesta-en-frecuencia-y-transformada-fourier]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[sintonia-pid]], [[ecuaciones-yule-walker]], [[minimos-cuadrados-recursivos]], [[senales-de-excitacion-para-identificacion]], [[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[filtro-de-kalman]], [[observadores-de-estado]], [[validacion-de-modelos]]

## Entidades relacionadas

[[luis-ismael-minchala]], [[proyecto-identificacion-valvula-control]], [[practica-choi2-lti-dsp]]

## Conexión con tesis / enfoque IA+automatización

Módulo núcleo: identificación de sistemas y espacio de estados es la base formal para modelar la dinámica de tráfico de SynchroCity (sombra digital de la tesis), y el filtro de Kalman/observadores son técnicas directamente aplicables a estimación de estado en sistemas de control industrial. Ver [tesis/estado-del-arte.md](../tesis/estado-del-arte.md).
