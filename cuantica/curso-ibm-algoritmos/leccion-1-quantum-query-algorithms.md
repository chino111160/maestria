# Lección 1 — Quantum query algorithms (curso «Fundamentals of quantum algorithms»)

Base: `https://quantum.cloud.ibm.com/learning/en/courses/fundamentals-of-quantum-algorithms/quantum-query-algorithms/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cinco páginas llegaron completas, sin truncar; los circuitos son imágenes que no se vieron (se reconstruyen con el código y el texto). Vídeo y diapositivas enlazados no leídos. Qiskit **2.1.1** en la página de Deutsch.

## introduction
El modelo de consultas como marco para desarrollar ideas algorítmicas cuánticas; anuncia Deutsch, Deutsch–Jozsa y Simon (este último da una ventaja más robusta).

## query-model-of-computation
- Entrada: f: Σⁿ → Σᵐ (Σ = {0,1}); el algoritmo consulta x y obtiene f(x); **se cuenta el número de consultas**, con coste unitario, sin contar el resto.
- Ejemplos de problemas: OR, paridad, mínimo, búsqueda única con promesa.
- La consulta clásica no es unitaria en general; la **puerta de consulta unitaria** es **U_f: |x⟩|y⟩ → |x⟩|y ⊕ f(x)⟩**: determinista, su propia inversa, matriz de permutación (por tanto unitaria).
- Circuito clásico de paridad para f: Σ → Σ: 2 consultas.

## deutsch-algorithm
- f: {0,1} → {0,1}; salida 0 si constante, 1 si balanceada. Cuatro funciones: f₁ constante 0, f₂ identidad, f₃ negación, f₄ constante 1.
- Clásico determinista: 2 consultas. **Cuántico: 1**, correcto con probabilidad 1.
- Circuito (orden de Qiskit): estado inicial |1⟩|0⟩; H⊗H → |−⟩|+⟩; U_f → (−1)^{f(0)} |−⟩ (|0⟩ + (−1)^{f(0)⊕f(1)}|1⟩)/√2 (**retroceso de fase**: U_f sobre |−⟩|a⟩ da (−1)^{f(a)}|−⟩|a⟩); H en el qubit superior y medir: 0 si constante, 1 si balanceada.
- Código: `deutsch_function(case)`, `compile_circuit`, `deutsch_algorithm` con `AerSimulator().run(qc, shots=1, memory=True)`; salida para el caso 3: `balanced`.

## deutsch-jozsa-algorithm
- f: {0,1}ⁿ → {0,1} con la promesa de ser constante o balanceada. Mismo circuito con n qubits de entrada y un objetivo; **post-procesado clásico: OR de los n bits** (todo 0 ⇒ constante).
- Análisis: H^{⊗n}|x⟩ = 2^{−n/2} Σ_y (−1)^{x·y}|y⟩; estado final |−⟩ ⊗ 2^{−n} Σ_x Σ_y (−1)^{f(x)+x·y}|y⟩; P(0ⁿ) = |2^{−n} Σ_x (−1)^{f(x)}|² = 1 si constante, 0 si balanceada.
- Consultas: cuántico **1**; clásico determinista **2^{n−1}+1** en el peor caso; clásico probabilista con k cadenas aleatorias: error 2^{−k+1} (con k = 11, acierto > 99,9 %).
- **Bernstein–Vazirani:** f(x) = s·x, salida s, el mismo circuito sin el OR, 1 consulta frente a n clásicas. La página dice que llamar «Bernstein–Vazirani» al algoritmo de Deutsch–Jozsa es confuso; nombra el *recursive Fourier sampling* (ventaja superpolinómica frente a probabilistas) sin desarrollarlo.
- Código: `dj_query` (oráculo aleatorio; salida `balanced`), `dj_algorithm`, `bv_query("1011")` → `'1011'`. En esa página no se muestra la versión de Qiskit.

## simon-algorithm
- Promesa: existe s con f(x) = f(y) ⇔ x = y o x ⊕ s = y. Salida: s. Si s = 0ⁿ, f es inyectiva; si no, 2 a 1 con pares {w, w⊕s}. Ejemplo: f: Σ³ → Σ⁵ con s = 011 y tabla de 8 valores.
- Circuito: H en los n superiores, los m inferiores en |0⟩ entran a U_f, H en los superiores, medir los superiores. **Sin retroceso de fase.** p(y) = 2^{−2n} Σ_{z∈rango(f)} |Σ_{x∈f^{−1}(z)} (−1)^{x·y}|². Si s = 0ⁿ, p uniforme; si s ≠ 0ⁿ, **p(y) = 2^{−(n−1)} si y·s = 0 y 0 si y·s = 1**.
- Post-procesado: con k = n + 10 ejecuciones se recupera s con probabilidad > 99,9 % resolviendo M v = 0 (mod 2) con eliminación gaussiana; con k = n + r, el espacio nulo es solo {0ⁿ, s} con probabilidad ≥ 1 − 2^{−r}.
- Consultas: cuántico lineal en n; **clásico probabilista: con menos de 2^{n/2−1} − 1 consultas falla con probabilidad ≥ 1/2** (ventaja exponencial); la técnica inspiró a Shor. Sin código en esta página.

## Qué NO aparece
Ejercicios en las cinco páginas; código en introducción, modelo de consultas y Simon; versión de Qiskit en Deutsch–Jozsa; análisis probabilista de Deutsch (n = 1); las imágenes de los circuitos.

## Verificación por simulación
`../17_algoritmos_consulta.py` (numpy, vector de estado exacto): las cuatro funciones de Deutsch (P(0) = 1, 0, 0, 1); Deutsch–Jozsa para n = 1 a 6 (P(0ⁿ) = 1 en constantes y 0 en balanceadas al azar), la fórmula del estado final del curso para n = 3, y 2^{n−1}+1; error probabilista 2^{−k+1} (observado 0,00075 frente a 0,00098 teórico con 20 000 simulaciones); Bernstein–Vazirani para cuatro cadenas s; la tabla de Simon del curso cumple la promesa y p(y) es 1/4 sobre y·s = 0; y el post-procesado en GF(2) con n = 4 (P(nulo = {0, s}) simulada 0,81 / 0,90 / 0,97 / 0,993 / 1,000 para r = 1, 2, 4, 6, 10, siempre por encima de la cota 1 − 2^{−r}; con k = n + 10, s recuperado en 2999 de 3000). Las muestras de Simon del apartado 5 se generan de la distribución ideal verificada en el apartado 4, no de un circuito completo para n = 4. **No se verificó** la cota clásica 2^{n/2−1} − 1 de Simon.
