---
tipo: entidad
modulo: [M4, M3]
tags: [cuantica, curso, ibm-quantum-learning, machine-learning, kernels, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Curso «Quantum Machine Learning» (IBM Quantum Learning)

Curso de IBM Quantum Learning sobre cómo encaja la computación cuántica en los flujos de ML: codificación de datos, kernels cuánticos y circuitos variacionales. Fuente del proyecto [[entidades/proyecto-cuantica]]; es el curso más cercano a la línea de automatización e IA del vault (ver [[conceptos/modelos-de-clasificacion-y-regresion]] y [[conceptos/ciencia-de-datos-crisp-dm]] para el ML clásico de M4) y a los scripts de QAOA/QUBO.

- Base: <https://quantum.cloud.ibm.com/learning/courses/quantum-machine-learning>
- Instructor y versión de Qiskit: no aparecen en la portada. Prerrequisito: «cierta familiaridad» con ML clásico (declarada por la página).
- Notas por lección: `cuantica/curso-ibm-qml/`.
- Examen en IBM Training: 20 preguntas, mínimo 70 %, dos envíos, insignia por Credly; sin costo (ficha pública de IBM Training). No realizado.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Introduction | **leída 2026-11-11** |
| 2. Classical machine learning review | **leída 2026-11-11** |
| 3. Data encoding | **leída 2026-11-11, completa** (el 37 % final, con ZFM, ZZFM, PFM y hardware, se leyó con el navegador integrado) |
| 4. Quantum kernel methods and SVM | **leída 2026-11-11** |
| 5. QVCs and QNNs | **leída 2026-11-11** (completa, vía navegador integrado) |
| Examen | pendiente |

Lectura por subagente (paráfrasis; completas; vídeos y diagramas AVIF no vistos).

## Lecciones 1 y 2 — qué dicen (paráfrasis)

**Alcance y advertencias.** Datos clásicos con procesador cuántico (régimen CQ). El curso desmonta la explicación de «2ⁿ estados a la vez»: **la alta dimensionalidad de estados entrelazados no es paralelismo exponencial ni basta para más potencia**; los kernels gaussianos ya son de dimensión infinita. La **dequantización** (sustituir el algoritmo cuántico por uno clásico similar, a menudo por el coste de cargar los datos) es un riesgo real. La única prueba de existencia citada es Liu, Arunachalam y Temme (*Nature* 2021), con kernels cuánticos sobre logaritmos discretos; la conclusión es que las ventajas exponenciales aparecen solo en problemas muy específicos y que no se espera ventaja donde lo clásico ya funciona.

**Teoría.** SVM de margen máximo; formas primal f₁ = Θᵀ Φ(x) + b y dual f₂ = Σ αᵢ yᵢ Φᵀ(xᵢ) Φ(x) + b; *kernel trick*; matriz K simétrica semidefinida positiva. Un kernel cuántico estima ⟨ψ|φ⟩ midiendo un circuito y deja la SVM al ordenador clásico. Una QNN es f(x) = ⟨0|U†(x) W† O W U(x)|0⟩; sus no linealidades vienen de la medida; la **re-subida de datos** aumenta la expresividad. Los *Qiskit patterns* tienen 4 pasos (mapear, optimizar, ejecutar, postprocesar). El primer código calcula un elemento de kernel con 7 qubits y 10 000 shots: 0,8199.

Notas completas en `cuantica/curso-ibm-qml/leccion-1-y-2-introduccion-y-repaso.md`.

## Lección 3 — qué dice (paráfrasis)

Seis codificaciones. **Basis** (P bits → P qubits), **amplitude** (N componentes → ⌈log₂N⌉ qubits, |ψ⟩ = (1/α)Σxᵢ|i⟩; ahorro exponencial de espacio al precio de una preparación costosa, O(N) según la página, que puede anular la ventaja), **angle** (R_Y(x), N qubits, profundidad 1, estado producto), **phase** (H y P(x), N qubits, profundidad 2), **dense angle** (dos características por qubit con R_Y y R_Z, N/2 qubits) y **efficient_su2** (8 parámetros con 2 qubits y reps = 1). **ZFM** (estado producto, simulable clásicamente), **ZZFM** (R_ZZ entre pares con φ = 2(π − x_q)(π − x_p); se conjetura costoso clásicamente), **PFM** (exp(i Σ φ_S P), α = 2 por defecto) y la **codificación hardware-eficiente** (el ZZFM es de segundo orden, un orden N exigiría puertas de N qubits no nativas; entrelazamiento lineal en vez de `full`). Sin versión de Qiskit (la celda final no muestra su salida). Notas en `cuantica/curso-ibm-qml/leccion-3-data-encoding.md`.

## Lección 4 — qué dice (paráfrasis)

El kernel K(x, y) = ⟨Φ(x)|Φ(y)⟩ se estima con un circuito de solapamiento: se aplica Φ(xᵢ) y Φ(xⱼ)† y se mide la **probabilidad de todos 0, que es el kernel al cuadrado**. Se calcula la mitad superior de la matriz (90 × 90, diagonal 1) y la de prueba (30 × 90), y una `SVC(kernel="precomputed")` clasifica: el curso da exactitud de prueba 1,0 en un simulador con un dataset de 14 características. En hardware con 10 características da P = 0,6525 (z_feature_map) y 0,0015 (zz_feature_map); con 42 características y 21 qubits la profundidad de dos qubits es 165 (inviable) y con un mapa personalizado baja a 13, con 0,0138 en `ibm_osaka`. Reglas: profundidad de dos qubits ≤ 10 sin problemas, 50 a 60 es el estado del arte. **El ruido hace caer la lectura como (1 − p)^N.** La página dice explícitamente que el 100 % de exactitud no implica ventaja y que un kernel clásico probablemente lo resolvería. Sin versiones de Qiskit; no usa QSVC ni kernels proyectados. Notas en `cuantica/curso-ibm-qml/leccion-4-quantum-kernel-methods.md`.

## Lección 5 — qué dice (paráfrasis)

Clasificador binario de imágenes de 8 píxeles (línea horizontal o vertical sobre ruido): f_θ(x) = ⟨0|U†(x) W†(θ) Z^{⊗8} W(θ) U(x)|0⟩ con `z_feature_map` y un ansatz de RY, CX y RX; pérdida MSE y COBYLA con 100 iteraciones. El **ansatz 1** (CX solo en la fila superior) da **60 % de exactitud** en entrenamiento y en prueba; el **ansatz 2** (CX también en la inferior, misma profundidad) da **100 %** en ambos. Escalado a 6 × 6 = 36 qubits: 72 parámetros, profundidad 11 y de dos qubits 5; transpilado a `ibm_brisbane`, de dos qubits 10 en las 9 pruebas; entrenamiento en hardware con solo 10 imágenes y 20 iteraciones, **sin dar exactitud**. La página advierte que con estos datos no se espera ventaja cuántica, describe los barren plateaus (sin medirlos) y sugiere reducir los 72 parámetros. Sin versiones de Qiskit ni preguntas de comprobación. Notas en `cuantica/curso-ibm-qml/leccion-5-qvc-qnn.md`.

## Verificación por simulación

`cuantica/elementos/24_qvc_qnn.py` (lección 5): reproduce el ejemplo de 8 qubits con un simulador propio. Ansatz 1: exactitud de prueba media 0,623 en 5 semillas (curso: 60 %); ansatz 2: 0,973 (curso: 100 %); profundidades de 8 y de 36 qubits y 72 parámetros iguales a los del curso. El reparto de datos y las semillas **no** son los del curso (falta `scikit-learn`). Una regla clásica de una línea clasifica las 200 imágenes al 100 %. No verifica las profundidades transpiladas ni nada de hardware ni los barren plateaus.

`cuantica/elementos/23_kernels_cuanticos.py` (lección 4, datos sintéticos): P₀ = kernel, el 35 % de la pregunta del curso (0,90¹⁰ = 0,3487), (1 − p)^N en Monte Carlo, la matriz por mitades y las formas 90 × 90 y 30 × 90. `scikit-learn` no está en `.venv`: se usó ridge con kernel precalculado, no SVC. Observación propia, no del curso: el kernel medio entre puntos al azar cae como ≈ 2⁻ⁿ. No se verifica nada de hardware real.

`cuantica/elementos/22_codificacion_datos.py` (lección 3): basis, amplitude (la lista de amplitudes del curso coincide; la preparación exacta cuesta 1, 4, 11, 26 y 57 CX con 2 a 6 qubits), angle, phase, dense, el recuento de parámetros de efficient_su2, y que `z_feature_map` da un estado producto, `zz_feature_map` equivale a H, P(2x) y R_ZZ y entrelaza, R_ZZ es máximamente entrelazante en π/2, **`pauli_feature_map` es H y un producto de exponenciales exp(−i (α/2) φ_S P) (no exp(i Σ …): la fórmula de la página es esquemática)** y los CX de ZZ y Pauli-XX crecen como n(n−1) frente a n−1 de efficient_su2 y 0 de ZFM. No se verificó la dureza clásica, el conjunto nativo ni las profundidades en hardware.

`cuantica/elementos/21_qml_fundamentos.py` (lecciones 1 y 2, datos sintéticos): mapeo a 3D, SVM primal = dual (con un perceptrón dual), kernel de `unitary_overlap` = |⟨φ|ψ⟩|², K simétrica semidefinida positiva con diagonal 1, error de muestreo de 10 000 shots (0,0038, así que 0,8199 frente a 0,821 es ruido), colapso de capas lineales, f_QNN = cos(x + w) con un qubit, y re-subida de datos (error cuadrático medio 0,18 con 3 bloques frente a 0,81 con 1). No reproduce el ejemplo de 7 qubits (requiere el CSV del curso) y no verifica ninguna ventaja cuántica.

## Qué NO cubre lo leído

Examen; versión de Qiskit; instructor; la demostración del resultado de *Nature*; cómo escoger el mapeo de características.
