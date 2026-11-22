---
tipo: entidad
modulo: [M4, M6]
tags: [cuantica, curso, ibm-quantum-learning, ruido, mitigacion, correccion-de-errores, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Tools for quantum advantage» (IBM Quantum Learning)

Curso sobre las herramientas para obtener resultados útiles con ordenadores cuánticos con ruido: supresión, mitigación, detección y corrección de errores. Cada método se explica y se practica en Qiskit; el curso discute en qué escenarios sirve cada uno y cuáles se pueden usar juntos o chocan. Complementa a [[entidades/curso-ibm-foundations-quantum-error-correction]] (teoría de corrección de errores) y a [[entidades/curso-ibm-variational-algorithm-design]] (donde la mitigación aparece de pasada).

- Base: <https://quantum.cloud.ibm.com/learning/courses/tools-for-quantum-advantage>
- Instructor, prerrequisitos y versión de Qiskit: no aparecen en la portada.
- Notas por lección: `cuantica/curso-ibm-ventaja/`.
- Examen: según la portada, el examen y la insignia están en desarrollo y las lecciones se publican por etapas; no lo realizo.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Introduction | **leída 2026-11-22** |
| 2. Noise and errors | **leída 2026-11-22** |
| 3. Error suppression | **leída 2026-11-22** |
| 4. Error mitigation | **leída 2026-11-22** |
| 5. Error correction I | **leída 2026-11-22** |
| 6. Error correction II | **leída 2026-11-22** |
| 7. Modern workflows | **leída 2026-11-22** |
| Examen | portada leída 2026-11-11; no realizado |

Lectura con el navegador integrado (texto completo de la página). ## Lección 1 — qué dice (paráfrasis)

Define la ventaja cuántica (salida verificable y separación cuántica en eficiencia, coste o precisión) y presenta cuatro familias de herramientas en un continuo hacia la tolerancia a fallos: supresión, mitigación, detección y corrección; con fronteras difusas (detección con descarte de disparos; el twirling de Pauli como «adaptación del ruido»). Dice que las técnicas se pueden combinar. Es conceptual, sin código ni cifras. Notas en `cuantica/curso-ibm-ventaja/leccion-1-introduction.md`.

## Verificación por simulación

`cuantica/elementos/38_twirling_ruido.py` (lección 1; un qubit, NumPy): solo la afirmación sobre el twirling es comprobable y **se respalda** — tras el twirling la matriz chi de un error coherente queda diagonal (probabilidades 0,99/0,01), con la misma fidelidad de proceso; la infidelidad crece como n² sin twirling (0,71 con n = 20) y casi linealmente con él (0,048). **Matiz:** el twirling no mejora el canal, solo cambia cómo se acumula; en el amortiguamiento de amplitud pierde el sesgo hacia |0⟩ (0,8 → 0,9). No verificable: la definición de ventaja, el continuo de técnicas y la combinación entre ellas.

## Lección 2 — qué dice (paráfrasis)

Distingue ruido, error e incertidumbre estadística; fuentes de ruido (térmico, diafonía, puertas imperfectas, ruido de lectura); experimentos de relajación T1 y de acumulación de error coherente en ibm_boston con modelo de Aer; clasificación SPAM, coherente e incoherente; matrices de densidad, canales CPTP y Kraus (relajación, desfase, Pauli); errores coherentes como unitarios; ECR, propagación de errores y Shaded Lightcones. Notas en `cuantica/curso-ibm-ventaja/leccion-2-noise-and-errors.md`.

## Verificación por simulación (lección 2)

`cuantica/elementos/39_ruido_y_errores.py`: **errores de la página** — (1) el canal de desfase con p = 1 − e^{−t/T2} da una coherencia ½(2e^{−t/T2} − 1) que se vuelve negativa (el desfase real da ½e^{−t/T2}); (2) el texto compara 0,392 y «60 puertas» con los números de la propia página, que dan 3920 puertas = 0,97 T1 y 0,3776; (3) contradice la regla del CNOT al decir que en ECR los Z del objetivo no se propagan al control; (4) dice que el ZZ no se cancela con el eco porque conmuta, pero la X de eco anticonmuta con ZZ. **Respaldado:** el modelo T1 de Aer, las Kraus de relajación, la sobrerrotación coherente (⟨Z⟩ = cos(0,05 d), negativo desde d ≈ 31; el estocástico apenas baja) y las reglas del CNOT. Matices físicos: 10⁻²⁴ J ↔ 72 mK, un transmon real de 5 GHz ↔ 240 mK y ≈ 20 µeV. No verificado: hardware y fórmulas rotas por la extracción.

## Lección 3 — qué dice (paráfrasis)

Supresión y adaptación del ruido: desacoplamiento dinámico (XX para desfase puro, XY4/XY8 en general; solo para reposos largos) con un experimento de Ramsey de 10 qubits en ibm_fez, y twirling de Pauli de las puertas de dos qubits (pares CX, GHZ sin mejora, circuito RTZ). Dice que el twirling remodela el ruido coherente en estocástico, no lo reduce. Notas en `cuantica/curso-ibm-ventaja/leccion-3-error-suppression.md`.

## Verificación por simulación (lección 3)

`cuantica/elementos/40_supresion_de_errores.py`: **errores de la página** — (1) la explicación de por qué el twirling empeora el GHZ es inconsistente: el twirling de Pauli de un error ZZ solo da {I, ZZ} (sin X, Y), y con el modelo de la página la fidelidad del GHZ es 1,0000 con y sin twirling; (2) «el primer retardo equivale a unas 100 puertas» es en realidad 20; «más de un 20 % mejor» solo desde el tercer punto (12; 14; 20; 29; 41 %); (3) la tabla «DD(XY4)» imprime los datos de XX; (4) la «profundidad de dos qubits» 15 cuenta las barreras (son 10 CZ). **Respaldado:** XX refocaliza el ruido estático en Z, XY4 deja el estado invariante, XX no cubre el ruido en X (0,87 de media frente a 0,998 de XY4), los 16 twirls del CNOT son exactos y el twirling frena la acumulación coherente (⟨X⟩ de −0,42 a +0,82 en 5 capas). No verificado: hardware y el ajuste de juguete a los datos de la página (no concluyente).

## Lección 4 — qué dice (paráfrasis)

Mitigación de errores a posteriori: M3 y TREX para la lectura, ZNE (plegado de puertas, PEA) y PEC (cuasi-probabilidades, coste γ² exponencial en la profundidad), con experimentos en ibm_fez (GHZ, RX(7π/8) en 20 qubits, Hamiltoniano tipo Ising de 6 y 30 qubits) y un ejemplo a mano de PEC con un canal despolarizante. Dice que ZNE y PEC son alternativas, no capas, y que DD interfiere con ambas. Notas en `cuantica/curso-ibm-ventaja/leccion-4-error-mitigation.md`.

## Verificación por simulación (lección 4)

`cuantica/elementos/41_mitigacion_de_errores.py`: **respaldado** — el ejercicio de TREX (⟨Z⟩ 0,09 → 0 con twirling), el ajuste lineal de ZNE (0,959), el «26 %» del M3, el PEC a mano (α = 1,1875, β = −0,0625, γ = 1,375; Monte Carlo 0,499 frente a 0,5) y los valores ideales 0,66514 y 0,71818. **Errores de la página** — (1) el «2,9 % más cerca» y «0,4 % del ideal» de TREX en 20 qubits no salen de sus datos (4,2 puntos; error relativo 5,67 % → 1,09 %), y el qubit que empeora es el 3, no el 16; (2) los comentarios «Clifford» etiquetan rotaciones que no lo son y «RZ(π/8) ≈ T» es falso (T = RZ(π/4)); (3) el PEC «a mano» usa la ⟨Z⟩ ideal como calibración, pero α y β salen solo de p (circular); (4) el twirling de medida por sí solo deja el valor amortiguado en 0,89 del ideal: hace falta la calibración de TREX. No verificado: hardware, las sobrecargas «≈ 5» y «≈ 60» y el ejemplo de Bell de M3 (no repetido).

## Lección 5 — qué dice (paráfrasis)

Detección de errores con post-selección: simetría sobre la cadena medida (GHZ), código `[[4,2,2]]` con síndromes al final, checks de Pauli coherentes (CPC) y códigos espacio-temporales con `qiskit-paulice`, con experimentos en ibm_marrakesh (GHZ de 10 qubits, Bell lógico, carga Clifford de 20 qubits con 10 estabilizadores). Idea: descartar los disparos que fallan un check en vez de corregir, a cambio de menos disparos. Notas en `cuantica/curso-ibm-ventaja/leccion-5-error-correction-i.md`.

## Verificación por simulación (lección 5)

`cuantica/elementos/42_deteccion_de_errores.py`: **respaldado exactamente** — el espacio de código y la tabla de síndromes del `[[4,2,2]]`, la carga de 20 qubits (220 puertas, profundidad 18, 48 CZ), L = −IIIIIIIIIIIYZZIIIIII, el circuito CPC (232 puertas, profundidad 28), 6 de 60 errores detectados a mitad de circuito (2w/3n), la red por la derecha con 1104 CZ (23 veces la carga) y las tablas de hardware en lo aritmético. **Inexactitudes de la página** — (1) los 679 falsos aceptados del `[[4,2,2]]` no pueden venir en su mayoría de errores de peso 2 indetectables (XX, YY, ZZ; 18 de 54), que dejan la paridad par, mientras que el 92,8 % tiene paridad impar (lectura o X tras el check ZZZZ); (2) «cerca de R: qubit 9, 10» cuando R = Z₈Z₉. Matices: techo de Hellinger 0,9092 frente a 0,9071; la ganancia por sobrecarga de la escalera P1 a P9 tiene su máximo en P4. No verificado: hardware, `qiskit-paulice`, «236×» y «10×».

## Lección 6 — qué dice (paráfrasis)

Cuándo es la corrección con decodificación la herramienta adecuada: código de repetición, código de superficie y cota BPT, códigos qLDPC bivariate-bicycle (gross `[[144,12,12]]` con 288 físicos frente a ≈ 2900 de la superficie), computación universal (inyección de T, destilación 15 a 1), decodificadores (emparejamiento, BP + OSD, Relay-BP), hoja de ruta modular de IBM y el marco de ventaja de Lanes et al. con un modelo esquemático del punto de cruce. Notas en `cuantica/curso-ibm-ventaja/leccion-6-error-correction-ii.md`.

## Verificación por simulación (lección 6)

`cuantica/elementos/43_correccion_de_errores_y_qldpc.py`: **respaldado** — la repetición (síndromes, cruce en p = 1/2), el ajuste de superficie (d = 21, 881 qubits), la tabla k d²/n, la construcción BB con sus polinomios (H_X H_Zᵀ = 0, k = 12, filas de peso 6, columnas de peso 3), las distancias exactas 6 de `[[72,12,6]]` y del toroidal de 144 (el gross: d ≥ 7, el 12 queda citado), la inyección de T (m = 0 → T, m = 1 → T† y S lo corrige) y el 35 del 15 a 1. **Inexactitudes menores** — la tabla de búsqueda mezcla X + Z (gross) con «por tipo» (el resto); el ejemplo de destilación usa un error crudo de 10⁻² mientras que la parte 2 usa 10⁻³; 288 frente a 2892 compara d = 12 con d = 11 (con d = 12 serían 3444). No verificado: simulación circuital del artículo BB, hoja de ruta y fechas, resultados de 2026 que cita.

## Lección 7 — qué dice (paráfrasis)

Visión general (sin código) de las herramientas modernas: modelo de ejecución dirigida (Samplomatic define recetas por cajas del circuito y Executor las ejecuta), mapeadores de optimización y fermiónico, fórmulas multiproducto, AQC-Tensor, transpilación, retropropagación de operadores, absorción de ruido propagado (PNA), corte de circuitos, conos de luz sombreados (SLC) y NoiseLearnerV3. Notas en `cuantica/curso-ibm-ventaja/leccion-7-modern-workflows.md`.

## Verificación por simulación (lección 7)

`cuantica/elementos/44_flujos_modernos.py`: **respaldado** — Z₅ retropropagado por la escalera de CNOT es ZZZZZZ y mantiene el valor esperado, ningún error de Pauli fuera del cono de luz cambia la medida, y las MPF de 2.º orden dan más precisión con circuitos más cortos (error 0,0037 con profundidad 4 frente a 0,041 del Trotter simple). **Inexactitudes** — (1) un canal no unitario tipo T1 en un qubit tras la última puerta no puede afectar a la medida de otro qubit (no señalización; con un par de Bell las marginales no cambian), así que no es una excepción al cono de luz, como dice la página; (2) las etapas de transpilación van en Qiskit como layout, routing, translation (la página pone traducción antes del enrutamiento). Omite el sobremuestreo del corte de circuitos. No verificado: Samplomatic, Executor, NoiseLearnerV3, SLC, PNA y AQC-Tensor (no instalados).

## Qué NO cubre lo leído

Solo el examen (en desarrollo, no realizado) y las partes plegadas, respuestas ocultas, vídeos y figuras de cada lección; cifras de tasas de error, costes de muestreo y criterios para escoger entre técnicas, y cualquier ejecución en hardware.
