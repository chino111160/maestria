# Lección 4 — Quantum kernel methods (curso «Quantum machine learning»)

Base: `https://quantum.cloud.ibm.com/learning/courses/quantum-machine-learning/quantum-kernel-methods` (39 490 caracteres; sin señal de truncado, el subagente la tomó por literal). Leída 2026-11-11; paráfrasis. Imágenes e histogramas no vistos. **Sin versiones de Qiskit, qiskit-ibm-runtime ni scikit-learn** (solo fechas de ejecución en comentarios).

## Secciones
1. Introducción: flujo de cuatro pasos (Qiskit patterns).
2. Un elemento de la matriz de kernel: dos puntos de 10 características, backend real.
3. Matriz de kernel completa: 128 filas, 14 características, 90 de entrenamiento y 30 de prueba, simulador de vector de estado.
4. Escalado a más características y qubits: 42 características, un elemento, backend real.
5. Escalado y trabajo futuro: ruido y lectura; referencia a Thanasilp et al.
6. Resumen y lectura recomendada (Liu, Arunachalam y Temme, 2021).

## Definiciones
- Mapa Φ: x ∈ ℝᵈ → Φ(x) ∈ ℝᵈ′ (normalmente d′ > d); **kernel K(x, y) = ⟨Φ(x)|Φ(y)⟩**. Estados |ψ(xᵢ)⟩ = Φ(xᵢ)|0⟩^{⊗N}; elemento ⟨0|^{⊗N} Φ†(xⱼ) Φ(xᵢ) |0⟩^{⊗N}.
- **Lo que se mide:** P₀ = |⟨0|^{⊗N} Φ†(xⱼ) Φ(xᵢ) |0⟩^{⊗N}|², probabilidad de que todos los qubits den 0 tras aplicar Φ(xᵢ) y Φ(xⱼ)†; con `unitary_overlap`. Es el kernel salvo el cuadrado del módulo. Con mitigación de errores las probabilidades pueden no sumar 1 (cuasiprobabilidades).
- Matriz de entrenamiento 90 × 90, simétrica, diagonal fijada a 1, solo se calcula la mitad superior; matriz de prueba 30 × 90. SVM: `SVC(kernel="precomputed")`, `fit(kernel_matrix, labels)`, `score(test_matrix, test_labels)`.
- **No aparecen:** `FidelityQuantumKernel`, `QSVC`, kernels proyectados, la fórmula dual de la SVM, la palabra «fidelity».

## Resultados que da la página (no reproducidos)
- 10 características, `z_feature_map`: profundidad 9; backend `ibm_brisbane`, transpilado a nivel 3: profundidad 10 y profundidad de dos qubits 1; 10 000 shots, procesador Eagle: **P(|0…0⟩) = 0,6525**; con `zz_feature_map` (lineal, reps = 1): **0,0015**.
- Matriz completa con `StatevectorSampler` y 10 000 shots; SVC precalculado: **exactitud de prueba 1,0**.
- 42 características con `zz_feature_map` en 21 qubits: profundidad 251 y de dos qubits 165; el texto dice que más de 100 de dos qubits antes de transpilar es inviable. Mapa personalizado de 17 pares: 19 transpilaciones (el texto dice 20), profundidades de 60 a 77, de dos qubits 13 en todas; se elige la de profundidad 60; en `ibm_osaka` con dynamical decoupling y twirling: **0,0138**.
- **Reglas orientativas:** profundidad de dos qubits transpilada de 10 o menos no da problemas; 50 a 60 es el estado del arte y pide mitigación avanzada; entre ambos depende.
- **Preguntas:** 10 qubits → 2¹⁰ = 1024 estados; error del 10 % por qubit con kernel real 1 → 0,90¹⁰ ≈ 35 %; por qué vigilar la profundidad: el error se acumula y baja la probabilidad de medir el estado cero.
- **Ruido:** con error p por bit, P(todo 0) = (1 − p)^N; menos fiable al crecer N; cita a Thanasilp, Wang, Cerezo y Holmes (*Nature Communications*, 2024). **No usa el término «concentración de kernels».**
- **Ventaja:** el 100 % de exactitud **no implica ventaja**; los kernels clásicos probablemente resolverían este problema; falta caracterizar qué datos se benefician.
- **Inconsistencias del propio texto:** «6-qubit example» para 14 características (son 7 qubits, a 2 características por qubit); «20 veces» frente a `range(1, 20)` (19); «say 10» características en un sitio y 14 en otro; la salida «depth = 61» es la de la última transpilación, no la elegida.

## Qué NO aparece
Versiones; QSVC y FidelityQuantumKernel; kernels proyectados; la fórmula dual; discusión formal de concentración; un criterio para escoger el mapa; una comparación con un kernel clásico.

## Verificación por simulación
`../23_kernels_cuanticos.py` (**datos sintéticos**; no descargué el CSV): P(0…0) del circuito de solapamiento = |⟨ψ|ψ′⟩|² (0,3842681169 en ambos); 2¹⁰ = 1024 y 0,90¹⁰ = 0,3487; con error p por bit, la probabilidad de leer todo 0 coincide con (1 − p)^N en Monte Carlo (N = 3, 7, 10, 21: 0,7282, 0,4778, 0,3489, 0,3411 frente a 0,7290, 0,4783, 0,3487, 0,3406); calcular solo la mitad superior con la diagonal a 1 reproduce la matriz completa 90 × 90, simétrica y semidefinida positiva (menor autovalor −2,9e-15), y la de prueba es 30 × 90. **`scikit-learn` no está en `.venv` y no lo instalé**: como sustituto de `SVC` usé regresión ridge con el kernel precalculado, que no es lo mismo que una SVM; sobre una etiqueta sintética que inventé, el kernel cuántico da 0,733 de exactitud de prueba y uno gaussiano 0,800 a 0,833, **sin ninguna conclusión general** (una tarea, una semilla). **Observación propia, no del curso:** con puntos al azar uniformes en [0, 2π]ⁿ, el kernel medio de `zz_feature_map` (lineal, 1 repetición) cae de 0,240 con 2 qubits a 0,0002 con 12, siguiendo aproximadamente 2⁻ⁿ (40 pares por punto; ruido de muestreo alto). **No verificado:** todo resultado en hardware real (0,6525; 0,0015; 0,0138), las profundidades 9, 10, 251, 165 y 60, y el score 1,0 del curso.
