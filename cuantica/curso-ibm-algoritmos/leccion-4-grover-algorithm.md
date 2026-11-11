# Lección 4 — Grover's algorithm (curso «Fundamentals of quantum algorithms»)

Base: `https://quantum.cloud.ibm.com/learning/courses/fundamentals-of-quantum-algorithms/grover-algorithm/` (la ruta con `/en/` y `grovers-algorithm` da 404).
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Seis páginas completas, sin truncar. **Sin código de Qiskit**: solo fórmulas y circuitos en SVG que no se vieron. Vídeo y diapositivas no leídos.

## introduction
Mejora **cuadrática** en búsqueda no estructurada (de orden N a orden √N). Aplicable a problemas que no parecen búsquedas. Advierte que difícilmente será práctica pronto, porque el hardware clásico va muy por delante, y recuerda que la FFT o los ordenamientos rápidos también mejoran casi cuadráticamente sobre lo ingenuo.

## unstructured-search
f: {0,1}ⁿ → {0,1} arbitraria, N = 2ⁿ. **Search:** devolver x con f(x) = 1 o «no solution» (no es problema de promesa). Clásico: N evaluaciones deterministas, O(N) también con azar. Grover: O(√N) evaluaciones en superposición. Modelo U_f|a⟩|x⟩ = |a ⊕ f(x)⟩|x⟩, construible desde un circuito booleano con auxiliares devueltos a |0⟩. Variantes: *unique search* (promesa de una solución) y *OR* (solo decidir si existe).

## grover-algorithm-description
**Z_f|x⟩ = (−1)^{f(x)}|x⟩**, con una consulta por *phase kickback* (auxiliar en |−⟩). **Z_OR** deja |0ⁿ⟩ y cambia de signo el resto, sin consultas. Algoritmo: H^{⊗n}; t veces **G = H^{⊗n} Z_OR H^{⊗n} Z_f**; medir. t es el número de consultas y se elige después. Para Search: ejecutar, comprobar f(x); si es 0, repetir con otro t o concluir «no solution».

## analysis
A₀ = {f = 0}, A₁ = {f = 1}; |A₀⟩, |A₁⟩ uniformes sobre cada uno (ambos no vacíos); |u⟩ = H^{⊗n}|0ⁿ⟩ = √(|A₀|/N)|A₀⟩ + √(|A₁|/N)|A₁⟩. Z_OR = 2|0ⁿ⟩⟨0ⁿ| − I y H^{⊗n}Z_OR H^{⊗n} = 2|u⟩⟨u| − I. Con **sin θ = √(|A₁|/N)**: |u⟩ = cos θ|A₀⟩ + sin θ|A₁⟩ y G rota 2θ en el plano real que generan, luego **G^t|u⟩ = cos((2t+1)θ)|A₀⟩ + sin((2t+1)θ)|A₁⟩**. Geométricamente, G son dos reflexiones. Sustituir f por ¬f cambia Z_f por −Z_f y no afecta al algoritmo. Si f es constante, G|u⟩ = ±|u⟩ y cualquier t da una cadena al azar.

## number-of-iterations
- Probabilidad de éxito sin²((2t+1)θ); se busca (2t+1)θ ≈ π/2; se elige **t = ⌊π/(4θ)⌋** (redondear a la baja también vale y ahorra una consulta).
- **Una solución:** θ ≈ 1/√N, t = ⌊(π/4)√N⌋. Tabla: p(2,1) = 0,5; p(4,1) = 1; p(8,1) = 0,9453125; p(16,1) = 0,96131897; p(1024,1) ≈ 0,99946; p(65536,1) ≈ 0,99999 (no monótona). **p(N,1) ≥ 1 − 1/N**, y ≥ 1/2 ya sirve; con m ejecuciones y comprobación, fallo ≤ 2^{−m}.
- **s soluciones:** si se usa el t de una solución con s = 4, el éxito cae (0,5 con N = 8; 0,25 con N = 16; 0,0000473 con N = 65536) porque el estado pasa de largo. Con t = ⌊π/(4θ)⌋ para el θ correcto vuelve a ser alto (0,9453125 con N = 32; 0,9999997811 con N = 65536). **p(N,s) ≥ 1 − s/N** y **p(N,s) ≥ s/N** (nunca peor que el azar). Consultas: t ≤ (π/4)√(N/s) → **O(√(N/s))**.
- **s desconocido:** t uniforme en {1..⌊π√N/4⌋} encuentra solución, si existe, con probabilidad > 40 %. Método refinado: t aleatorio en {1..T} con T creciendo exponencialmente y tope; halla solución con **O(√(N/s))** consultas y concluye que no hay con **O(√N)**; **T ← ⌈5T/4⌉ funciona, duplicar T no** (según la página).

## concluding-remarks
Grover es **asintóticamente óptimo** en el modelo de consultas: ninguna cuántica resuelve Search (ni Unique search) en el peor caso con menos de O(√N); probado de varias maneras y conocido antes de Grover. La composición de dos reflexiones se generaliza a la **amplificación de amplitud**, que acelera cuadráticamente a otro algoritmo; se usa a menudo como subrutina.

## Qué NO aparece
Código de Qiskit y salidas; la demostración de la cota inferior Ω(√N) (se afirma); el análisis que muestra por qué duplicar T falla; la implementación de Z_f para una f concreta en puertas; la amplificación de amplitud más allá de nombrarla; ejercicios.

## Verificación por simulación
`../20_grover.py` (numpy y Statevector de Qiskit): H^{⊗n}Z_OR H^{⊗n} = 2|u⟩⟨u| − I; |u⟩ = cos θ|A₀⟩ + sin θ|A₁⟩; G^t|u⟩ sigue la fórmula del curso para t = 0..6 y G restringida al plano es la rotación de 2θ; la tabla de p(N,1) coincide con los valores del curso (6 casos); p(N,1) ≥ 1 − 1/N y ≥ 1/2 para N = 2¹..2²⁰; con s = 4 salen 0,5, 0,25, 0,0000473 con el t de una solución y 0,9453125 y 0,9999997811 con el correcto; p ≥ 1 − s/N y p ≥ s/N para s ∈ {1, 2, 4, 7}; t ≤ (π/4)√(N/s); t uniforme en 1..⌊π√N/4⌋ da un éxito medio mínimo observado de 0,4522 (> 0,4); y un circuito de 3 qubits con 2 iteraciones (oráculo con Toffoli) da P(5) = 0,945312, igual que la matriz y la tabla. **Comprobaciones débiles o ausentes:** en el esquema de T creciente, mi simulación da un número medio de consultas del orden de √(N/s) para ambas reglas (T ← ⌈5T/4⌉ y T ← 2T), así que **no reproduce** que duplicar T falle (el curso lo afirma; no es una contradicción, la afirmación puede referirse a la demostración y mi parametrización es propia); no se verifica la cota inferior Ω(√N) ni que O(√(N/s)) sea el orden exacto más allá de los tamaños probados.
