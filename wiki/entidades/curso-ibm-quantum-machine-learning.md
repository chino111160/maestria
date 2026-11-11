---
tipo: entidad
modulo: [M4, M3]
tags: [cuantica, curso, ibm-quantum-learning, machine-learning, kernels, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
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
| 3. Data encoding | **leída 2026-11-11, parcial**: ~63 % del texto literal; el resto (ZFM, ZZFM, PFM, hardware) solo como resumen sin verificar |
| 4. Quantum kernel methods and SVM | pendiente |
| 5. QVCs and QNNs | pendiente |
| Examen | pendiente |

Lectura por subagente (paráfrasis; completas; vídeos y diagramas AVIF no vistos).

## Lecciones 1 y 2 — qué dicen (paráfrasis)

**Alcance y advertencias.** Datos clásicos con procesador cuántico (régimen CQ). El curso desmonta la explicación de «2ⁿ estados a la vez»: **la alta dimensionalidad de estados entrelazados no es paralelismo exponencial ni basta para más potencia**; los kernels gaussianos ya son de dimensión infinita. La **dequantización** (sustituir el algoritmo cuántico por uno clásico similar, a menudo por el coste de cargar los datos) es un riesgo real. La única prueba de existencia citada es Liu, Arunachalam y Temme (*Nature* 2021), con kernels cuánticos sobre logaritmos discretos; la conclusión es que las ventajas exponenciales aparecen solo en problemas muy específicos y que no se espera ventaja donde lo clásico ya funciona.

**Teoría.** SVM de margen máximo; formas primal f₁ = Θᵀ Φ(x) + b y dual f₂ = Σ αᵢ yᵢ Φᵀ(xᵢ) Φ(x) + b; *kernel trick*; matriz K simétrica semidefinida positiva. Un kernel cuántico estima ⟨ψ|φ⟩ midiendo un circuito y deja la SVM al ordenador clásico. Una QNN es f(x) = ⟨0|U†(x) W† O W U(x)|0⟩; sus no linealidades vienen de la medida; la **re-subida de datos** aumenta la expresividad. Los *Qiskit patterns* tienen 4 pasos (mapear, optimizar, ejecutar, postprocesar). El primer código calcula un elemento de kernel con 7 qubits y 10 000 shots: 0,8199.

Notas completas en `cuantica/curso-ibm-qml/leccion-1-y-2-introduccion-y-repaso.md`.

## Lección 3 — qué dice (paráfrasis; parcial)

Seis codificaciones. **Basis** (P bits → P qubits), **amplitude** (N componentes → ⌈log₂N⌉ qubits, |ψ⟩ = (1/α)Σxᵢ|i⟩; ahorro exponencial de espacio al precio de una preparación costosa, O(N) según la página, que puede anular la ventaja), **angle** (R_Y(x), N qubits, profundidad 1, estado producto), **phase** (H y P(x), N qubits, profundidad 2), **dense angle** (dos características por qubit con R_Y y R_Z, N/2 qubits) y **efficient_su2** (8 parámetros con 2 qubits y reps = 1). De segunda mano, sin verificar contra el texto: ZFM (estado producto), ZZFM (puertas R_ZZ entre pares, con una conjetura de dureza clásica), PFM y la codificación hardware-eficiente. Sin versión de Qiskit. Notas en `cuantica/curso-ibm-qml/leccion-3-data-encoding.md`.

## Verificación por simulación

`cuantica/22_codificacion_datos.py` (lección 3): basis, amplitude (la lista de amplitudes del curso coincide; la preparación exacta cuesta 1, 4, 11, 26 y 57 CX con 2 a 6 qubits), angle, phase, dense, el recuento de parámetros de efficient_su2, y de la parte de segunda mano, que `z_feature_map` da un estado producto y `zz_feature_map` equivale a H, P(2x) y R_ZZ y entrelaza. No se verificó PFM, la dureza clásica ni las profundidades en hardware.

`cuantica/21_qml_fundamentos.py` (lecciones 1 y 2, datos sintéticos): mapeo a 3D, SVM primal = dual (con un perceptrón dual), kernel de `unitary_overlap` = |⟨φ|ψ⟩|², K simétrica semidefinida positiva con diagonal 1, error de muestreo de 10 000 shots (0,0038, así que 0,8199 frente a 0,821 es ruido), colapso de capas lineales, f_QNN = cos(x + w) con un qubit, y re-subida de datos (error cuadrático medio 0,18 con 3 bloques frente a 0,81 con 1). No reproduce el ejemplo de 7 qubits (requiere el CSV del curso) y no verifica ninguna ventaja cuántica.

## Qué NO cubre lo leído

Lecciones 4 y 5 y examen; el 37 % final de la lección 3; versión de Qiskit; instructor; la demostración del resultado de *Nature*; cómo escoger el mapeo de características.
