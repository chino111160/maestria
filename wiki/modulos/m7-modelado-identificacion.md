---
tipo: modulo
modulo: [M7]
tags: [modelado, identificacion-de-sistemas, control, filtro-de-kalman]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-29
fuentes: 11
estado: activo
---

# M7 — Modelado e Identificación de Sistemas

Fuente cruda: [`../../M7_Modelado e identificacion/`](<../../M7_Modelado e identificacion/>)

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

- [x] `modelado e identificacion.pdf` (2026-09-22) — **horario oficial de clases** de M7, firmado electrónicamente el 22-jul-2025 por Fabián Astudillo Salinas, PhD., director de la maestría (ver [[fabian-astudillo-salinas]]). 15 sesiones del 8-sep al 1-dic-2026 (martes 18h00–21h00 salvo 3 sábados 08h00–12h00), 49 horas totales. Las últimas 5 fechas (10, 14, 17, 24-nov y 1-dic) están etiquetadas "tutorías" en el horario oficial — **confirma** que coinciden exactamente con los 5 Talleres APE de `estudio/pendientes.md`, es decir que el componente práctico (30 % de la nota) se dicta dentro de esos bloques de tutoría, no en sesiones aparte. Reemplaza como fuente a `Calendario Modelado e identificación.html` (guardado roto, ver abajo).

## Manual de Laboratorios APE (componente práctico, 30 % de la nota) — lectura parcial

`Manual de Laboratorios ape.pdf` (36 págs., Minchala, 17-sep-2026): 5 prácticas de taller (10-nov a 1-dic-2026) con MATLAB + NI myDAQ + Entrenador de Planta de Control (EPC, DataLights), cada una con Parte A (simulación) y Parte B (hardware) y cada una cierra un entregable de avance del proyecto final (identificación de un sistema dinámico con datos reales). **Leído en detalle**: prefacio, cap. 1 (equipo, mapeo de canales, seguridad, calendario, ponderación) y **Práctica 1** completa (adquisición y caracterización de series temporales de la planta térmica). **Práctica 2** también leída completa (motor DC: caracterización estática voltaje-velocidad, Yule-Walker AR/ARMA, Reto del freno, avance de proyecto). **Solo índice**: Prácticas 3–5 y anexo pendientes de lectura. Fechas y estado en [estudio/pendientes](../estudio/pendientes.md).

Trabajo derivado para la Práctica 1 (2026-09-19): carpeta `M7_Modelado e identificacion/Practicas/practica1_ape/` con 4 scripts MATLAB (`p1_prueba_de_vida.m`, `p1_adquisicion.m`, `p1_analisis.m`, `p1_reto_ventilador.m`; análisis y lógica de adquisición se probaron en MATLAB R2025b contra una myDAQ y una planta térmica simuladas; **no se han probado con el equipo real**) y `Informe_Practica1_APE_plantilla.docx`. Discrepancias detectadas en el manual: el código de la Parte A carga `valve.txt`, pero el archivo del vault es `valveProp.txt`, y su columna 1 es el voltaje de control (entrada), no una salida.

Trabajo derivado para la Práctica 2 (2026-09-19): carpeta `M7_Modelado e identificacion/Practicas/practica2_ape/` con 8 archivos MATLAB (`velocidad_encoder.m`, `ajustar_ar_arma.m`, `p2_prueba_de_vida.m`, `p2_barrido_estatico.m`, `p2_respuesta_escalon.m`, `p2_modelos_ar_arma.m`, `p2_reto_freno.m`, `p2_avance_proyecto.m`) y `Informe_Practica2_APE_plantilla.docx`. Análisis probado con datos sintéticos; la adquisición no se pudo probar (la myDAQ figura en Windows como no conectada). Decisiones que se apartan del manual: (a) la velocidad se obtiene **contando flancos** del encoder, porque el Listing 3.2 usa `mean(abs(y))*(2*pi*10)` y la media de un tren de pulsos con ciclo de trabajo fijo no depende de la velocidad; (b) muestreo de adquisición de 10 kHz en vez de 1 kHz, porque a 36 ppr una frecuencia de pulsos alta se aliasaría; (c) `readwrite` (entrada y salida sincronizadas) en lugar de `write` + `read` sueltos; (d) `compare` con horizonte explícito (1 y 10 pasos), ya que el valor por defecto simula en lazo libre y un modelo de serie temporal pura decae a la media.

Trabajo derivado para la **Activity no. 1** de `03_parametricModeling.pdf` (2026-09-22): carpeta `M7_Modelado e identificacion/Practicas/Actividad 1 Yule Walker/`, separada en `matlab/actividad1_yulewalker.m` y `julia/actividad1_yulewalker.jl` (cada subcarpeta con su propia copia de `ar.txt`). **Ambos probados contra el `ar.txt` real** (`.m` vía `matlab -batch`; `.jl` el mismo día, tras instalar el usuario Julia 1.13.0 vía VSCode) — seleccionan el mismo orden `p=2` por PACF/Levinson-Durbin y el mismo `φ=[0.898,-0.614]` (la parte determinística coincide exactamente entre lenguajes; el error/MSE difiere por el RNG de cada uno). Informe final en `Informe_Actividad1_YuleWalker.docx` (14 páginas, marco teórico extendido, verificado visualmente antes de entregar). Ver [[ecuaciones-yule-walker]].

Trabajo derivado para la **Activity no. 2** de `03_parametricModeling.pdf` (2026-09-29): carpeta `M7_Modelado e identificacion/Practicas/actividad 2/`, separada en `matlab/actividad2_minimos_cuadrados.m` y `julia/actividad2_minimos_cuadrados.jl` — ajuste polinomial `ŷ(t)=Σθᵢu0(t)ⁱ` de `y0=tan(u0·0.9·π/2)` por mínimos cuadrados, para `n=2,3,5` (resaltados en el enunciado) y un barrido `n=1..8`. **Ambos probados de punta a punta**, coeficientes `θ̂` y ECM idénticos hasta la precisión reportada. En Julia, `Plots.jl` quedó bloqueado por una política de *Windows Smart App Control* nueva en el equipo (no ocurría el 22-sep, durante la Actividad 1) — el usuario reescribió el script para usar solo biblioteca estándar + exportación a CSV, graficado con un script auxiliar en Python (`graficas_actividad2.py`); el cálculo numérico no se vio afectado. Informe final en `Informe_Actividad2_MinimosCuadrados.tex`/`.pdf` (IEEEtran, 3 páginas, verificado visualmente). Ver [[metodo-minimos-cuadrados]].

Trabajo derivado para el **Assignment no. 2** de `03_parametricModeling.pdf`, ítem 3 (2026-10-06): carpeta `M7_Modelado e identificacion/Practicas/Assignment no. 2/` (`matlab/assignment2_valve_LS.m`, `julia/assignment2_valve_LS.jl` + `graficas_assignment2.py`, cada subcarpeta con su copia de `valveProp.csv`). ARX de primer orden por mínimos cuadrados sobre el flujo y la posición de la válvula, con síntesis del escalón de 5 V y de la senoidal (2.5 V, offset 5 V, 0.1 Hz). Parámetros idénticos entre MATLAB y Julia. Para la posición el resultado concuerda con la identificación gráfica del proyecto de la válvula (ganancia ≈1 rad/V, τ≈15 s); el flujo queda mal identificado por su baja excitación y no linealidad. Ver [[metodo-minimos-cuadrados]]. Los ítems 1 y 2 del assignment son los informes de las Actividades 1 y 2, ya hechos.

Trabajo derivado para el **Assignment no. 1** de `02_LTI_systems.pdf` (2026-09-22): carpeta `M7_Modelado e identificacion/Practicas/Assignment no. 1/`, separada en `matlab/assignment1.m` y `julia/assignment1.jl` — 9 problemas (autocorrelación de temperaturas de reactor, simulación AR(2) y ACF para N=70/200/300, propiedades de 2 sistemas, respuesta al escalón de `h[n]=a⁻ⁿu[-n]`, LCCDE de 2° orden, periodicidad de exponenciales complejas, respuesta en frecuencia, y transformadas de Fourier de ventanas rectangular y coseno-realzada). **Ambos probados de punta a punta**, con verificación numérica cerrada-vs-directa en cada problema que lo permite (error ~1e-14/1e-15). Un bug real encontrado y corregido durante la verificación: en el problema 9 (MATLAB) una función anónima `Rfun` capturaba la variable equivocada del scope exterior en vez de usar su propio argumento — daba una diferencia de 5.0 en vez de ~1e-15 hasta corregirlo. Ver [[sistemas-lti-discretos]].

## Material de estudio derivado (español, 2026-09-17)

A partir de las 7 fuentes ya ingeridas arriba, se generaron 7 documentos Word (.docx) en español, como material de estudio detallado y ampliado pedagógicamente — no son traducciones literales de las diapositivas, sino desarrollos completos de cada derivación, con notas "para principiantes", ejemplos resueltos paso a paso, tablas comparativas y enlaces explícitos entre documentos (cada uno referencia en qué sección de los anteriores se apoya). Pensados para quien está construyendo su base en identificación de sistemas desde cero, en paralelo a las páginas de concepto de este wiki (que son más un mapa de referencia rápida que un desarrollo pedagógico completo).

- [`01_Intro_Identificacion_Sistemas_ES.docx`](<../../M7_Modelado e identificacion/01_Intro_Identificacion_Sistemas_ES.docx>) — corresponde a `01_Intro.pdf`.
- [`02_LTI_Systems_ES.docx`](<../../M7_Modelado e identificacion/02_LTI_Systems_ES.docx>) — corresponde a `02_LTI_systems.pdf`.
- [`03_ParametricModeling_ES.docx`](<../../M7_Modelado e identificacion/03_ParametricModeling_ES.docx>) — corresponde a `03_parametricModeling.pdf`.
- [`04_StateSpace_ES.docx`](<../../M7_Modelado e identificacion/04_StateSpace_ES.docx>) — corresponde a `04_StateSpace.pdf`.
- [`05_Kalman_Filter_ES.docx`](<../../M7_Modelado e identificacion/05_Kalman_Filter_ES.docx>) — corresponde a `05_Kalman_Filter.pdf`.
- [`06_Observers_ES.docx`](<../../M7_Modelado e identificacion/06_Observers_ES.docx>) — corresponde a `06_Observers.pdf`.
- [`07_ModelValidation_ES.docx`](<../../M7_Modelado e identificacion/07_ModelValidation_ES.docx>) — corresponde a `07_ModelValidation.pdf`.

Estos 7 archivos están gitignoreados (como todo `.docx` del vault, ver `.gitignore`) — este wiki es el único registro versionado de que existen y de su alcance.

## Fuentes detectadas (aún sin ingerir — bajo valor o no accesibles)

- Ljung — System Identification: Theory for the User; Box/Jenkins/Reinsel/Ljung — Time Series Analysis; Landau — Digital Control Systems (libros de referencia completos — se citan puntualmente desde las páginas de concepto, no se ingieren como libro)
- `airquality.csv`, `SeriesF.txt` (datasets de práctica, ya referenciados indirectamente vía los ejemplos de R/MATLAB de las clases)
- `Calendario Modelado e identificación.html` — guardado roto de una página web dinámica, sin contenido de fechas extraíble; superado por `modelado e identificacion.pdf` (ver arriba), que sí tiene el horario oficial completo
- `lsr_motor_simulink.slx` — modelo de motor en Simulink (RLS), no se puede leer como texto

## Conceptos generados

[[identificacion-de-sistemas]], [[metodo-minimos-cuadrados]], [[identificacion-grafica]], [[modelos-lineales-de-series-temporales]], [[calidad-del-modelo-y-diseno-experimental]], [[procesos-estocasticos-y-ruido-blanco]], [[sistemas-lti-discretos]], [[respuesta-en-frecuencia-y-transformada-fourier]], [[autocorrelacion-y-espectro-de-procesos-estacionarios]], [[sintonia-pid]], [[ecuaciones-yule-walker]], [[minimos-cuadrados-recursivos]], [[senales-de-excitacion-para-identificacion]], [[espacio-de-estados]], [[controlabilidad-y-observabilidad]], [[filtro-de-kalman]], [[observadores-de-estado]], [[validacion-de-modelos]]

## Entidades relacionadas

[[luis-ismael-minchala]], [[proyecto-identificacion-valvula-control]], [[practica-choi2-lti-dsp]]

## Conexión con tesis / enfoque IA+automatización

Módulo núcleo: identificación de sistemas y espacio de estados es la base formal para modelar la dinámica de tráfico de SynchroCity (sombra digital de la tesis), y el filtro de Kalman/observadores son técnicas directamente aplicables a estimación de estado en sistemas de control industrial. Ver [tesis/estado-del-arte.md](../tesis/estado-del-arte.md).

**Conexión con M4**: [[metodo-minimos-cuadrados]] y [[validacion-de-modelos]] (FIT%, validación cruzada, análisis de residuos) son la misma disciplina de "ajustar y validar un modelo a partir de datos" que M4 cubre con vocabulario de ciencia de datos ([[../conceptos/evaluacion-y-despliegue-modelos]], grid search, bagging/boosting). Diferencia clave: M7 asume estructura temporal/dinámica explícita (regresores son valores pasados de la propia señal); M4 generalmente no.

**Conexión con M2**: [[procesos-estocasticos-y-ruido-blanco]] y [[autocorrelacion-y-espectro-de-procesos-estacionarios]] (generadas durante la ingesta de este módulo, pero etiquetadas también como M2 por ser teoría de procesos estocásticos pura) son el prerrequisito directo de todo el ciclo de identificación: un modelo ARX/ARMA es un proceso estocástico de [[../modulos/m2-procesos-estocasticos|M2]] con estructura entrada-salida añadida. Mismo profesor ([[luis-ismael-minchala]]) en ambos módulos.

**Conexión con M3**: [[metodo-minimos-cuadrados|mínimos cuadrados]] es, formalmente, un problema de optimización convexa cuadrática — el terreno de [[../modulos/m3-matematicas-avanzadas|M3]] ([[../conceptos/optimizacion-no-lineal-y-convexa]], KKT). [[minimos-cuadrados-recursivos|RLS]] es la versión secuencial/online del mismo problema que M3 resuelve en forma cerrada.

**Conexión con M6**: el ejemplo de circuito RLC en espacio de estados (`04_StateSpace.pdf`, ver [[espacio-de-estados]]) es un circuito analógico real del tipo que se diseña en [[../modulos/m6-diseno-electronico-sistemas-embebidos|M6]], y el [[proyecto-identificacion-valvula-control|proyecto de la válvula]] identifica y controla un actuador físico — el mismo patrón (planta física + PID) que M6 lleva a nivel de PCB/hardware.

**Conexión con M8** (hardware compartido, no solo temática): el EPC (Entrenador de Planta de Control) de las Prácticas 2-5 del Manual APE es **el mismo banco físico** del laboratorio de [[../modulos/m8-informatica-industrial|M8]] — ver [[../entidades/banco-de-control-ot-lab]], que describe el mismo motor DC + encoder de 36 pulsos/rev usado ahí para el lazo PID de velocidad de ejemplo (coincide exactamente con el encoder de 36 ppr caracterizado en `practica2_ape/velocidad_encoder.m`). M7 identifica y modela esa planta (AR/ARMA, espacio de estados, Kalman); M8 la sitúa en el nivel de campo/control de la [[../conceptos/piramide-cim-y-modelo-purdue|pirámide CIM]] y la conecta a SCADA (Ignition/FUXA) vía Modbus/OPC UA. Candidata fuerte para una nota conjunta si el proyecto final de M7 llega a correr sobre el EPC del banco de M8 en vez de (o además de) el de laboratorio propio.
