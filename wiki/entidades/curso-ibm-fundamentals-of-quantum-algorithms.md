---
tipo: entidad
modulo: [M3]
tags: [cuantica, curso, ibm-quantum-learning, algoritmos-cuanticos, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Curso «Fundamentals of Quantum Algorithms» (IBM Quantum Learning)

Segundo curso de la serie «Understanding quantum information and computation» (los otros: [[entidades/curso-ibm-basics-of-quantum-information]], [[entidades/curso-ibm-foundations-quantum-error-correction]] y *General formulation*, ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]). Fuente del proyecto [[entidades/proyecto-cuantica]]. Se eligió para respaldar Deutsch–Jozsa, Grover, QPE y Shor, que mis scripts 03 y 04 implementan y cuya ventaja la sección 7 de [[conceptos/mecanica-cuantica-basica]] afirmaba sin fuente.

- Base: <https://quantum.cloud.ibm.com/learning/en/courses/fundamentals-of-quantum-algorithms>
- Prerrequisitos: la portada no lista; remite al curso *Basics* como primero de la serie (inferencia, no requisito declarado).
- Notas por lección: `cuantica/curso-ibm-algoritmos/`.
- Examen en IBM Training; no realizado. Página leída (ver abajo).

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Quantum query algorithms (Deutsch, Deutsch–Jozsa, Bernstein–Vazirani, Simon) | **leída 2026-11-11; releída directa 2026-11-22** |
| 2. Quantum algorithmic foundations (factorización y mcd, coste computacional, simular computación clásica) | **leída 2026-11-11; releída directa 2026-11-22** |
| 3. Phase estimation and factoring (estimación de fase, QFT, Shor) | **leída 2026-11-11** |
| 4. Grover's algorithm | **leída 2026-11-11** |
| Examen | página de instrucciones leída 2026-11-11; examen no realizado |

La lectura la hace un subagente (paráfrasis; cinco páginas completas en la Lección 1, circuitos como imágenes no vistas). Los títulos de las lecciones 2 a 4 salen de la tabla de contenidos de la portada.

## Lección 1 — qué dice (paráfrasis)

El modelo de consultas cuenta solo las consultas a f, con la puerta unitaria U_f: |x⟩|y⟩ → |x⟩|y ⊕ f(x)⟩. **Deutsch:** 1 consulta cuántica frente a 2 clásicas, por retroceso de fase. **Deutsch–Jozsa:** 1 consulta frente a 2^{n−1}+1 clásicas deterministas; probabilista con k muestras, error 2^{−k+1}; Bernstein–Vazirani recupera s con el mismo circuito. **Simon:** sin retroceso de fase; las medidas son uniformes sobre {y : y·s = 0}; con n + 10 ejecuciones y eliminación gaussiana en GF(2) se obtiene s con probabilidad > 99,9 %; la cota clásica es exponencial (2^{n/2−1} − 1 consultas para acertar con probabilidad mayor que 1/2). La página advierte que llamar «Bernstein–Vazirani» al algoritmo de Deutsch–Jozsa es confuso. Notas en `cuantica/curso-ibm-algoritmos/leccion-1-quantum-query-algorithms.md`.

## Lección 2 — qué dice (paráfrasis)

Coste = **tamaño del circuito** (número de puertas) para entradas de n bits, con las puertas elementales X, Y, Z, H, S, S†, T, T†, CNOT y la medida (conjunto universal; su prueba no se cubre). Familias de circuitos y uniformidad; polinomial como «eficiente». Costes: suma O(n) (21n − 11 puertas), multiplicación O(n²), mcd por Euclides O(nm), exponenciación modular O(n³), división de prueba O(2^{n/2}), number field sieve 2^{O(n^{1/3}(lg n)^{2/3})} (creído). **La factorización y el mcd se presentan como problemas distintos**: la página no enuncia ninguna reducción. **Toffoli** (CCNOT, construible con H, T, T† y CNOT) simula AND y OR con un qubit de trabajo por puerta; FANOUT con CNOT; el circuito Q de «calcular, copiar y deshacer» da Q(|y⟩|0ᵏ⟩|x⟩) = |y ⊕ f(x)⟩|0ᵏ⟩|x⟩ con O(t) puertas, reutilizando el trabajo. Medida diferida: cada medida intermedia se aplaza con un auxiliar y un CNOT. Sin Qiskit (solo SymPy y `math.gcd`). Notas en `cuantica/curso-ibm-algoritmos/leccion-2-quantum-algorithmic-foundations.md`.

## Lección 3 — qué dice (paráfrasis)

**QPE:** dada U y un autovector |ψ⟩ con U|ψ⟩ = e^{2πiθ}|ψ⟩, m qubits de control con controlled-U^{2^k} y QFT⁻¹ dan una aproximación de θ; si θ = y/2^m la medida es exacta, y en general **p_y ≥ 4/π² ≈ 0,405** para la mejor aproximante y **p_y ≤ 1/4** si el error es ≥ 2^{−m}; repetir y tomar el más frecuente baja el error exponencialmente. **QFT:** circuito recursivo de m² puertas (H, fases controladas y SWAP). **Shor:** la factorización se reduce a la búsqueda de orden de a módulo N con M_a|x⟩ = |ax mod N⟩, cuyos autovectores ψ_j tienen autovalor e^{2πij/r}; como |1⟩ = (1/√r) Σ ψ_k, la QPE da k/r con k uniforme; las **fracciones continuas** recuperan el denominador (m = 2 lg N + 1) y el **mcm** de varias muestras da r; con r par se obtienen factores con mcd(a^{r/2} − 1, N). Coste **O(n³)**. Para N impar compuesto y no potencia de primo, un a al azar no falla con probabilidad ≥ 1/2 (afirmada, sin demostración completa). Sin Qiskit. Notas en `cuantica/curso-ibm-algoritmos/leccion-3-phase-estimation-and-factoring.md`.

## Lección 4 — qué dice (paráfrasis)

G = H^{⊗n} Z_OR H^{⊗n} Z_f = (2|u⟩⟨u| − I) Z_f, con una consulta por iteración (phase kickback). Con sin θ = √(|A₁|/N), G rota 2θ en el plano de |A₀⟩ y |A₁⟩ y G^t|u⟩ = cos((2t+1)θ)|A₀⟩ + sin((2t+1)θ)|A₁⟩. **t = ⌊π/(4θ)⌋**: con una solución, ≈ (π/4)√N y p ≥ 1 − 1/N; con s soluciones, O(√(N/s)) y p ≥ 1 − s/N y p ≥ s/N; usar el t de una solución cuando hay varias hunde el éxito. Con s desconocido: t uniforme en 1..⌊π√N/4⌋ (> 40 %) o T creciente (⌈5T/4⌉ sí, duplicar no, según la página), O(√(N/s)) si hay solución y O(√N) para concluir que no. **Óptimo asintóticamente** en el modelo de consultas (Ω(√N), afirmado sin demostración); generaliza a la amplificación de amplitud. La introducción advierte de que difícilmente será práctica pronto. Sin Qiskit. Notas en `cuantica/curso-ibm-algoritmos/leccion-4-grover-algorithm.md`.

## Página del examen (leída 2026-11-11)

Leída completa por un subagente, sin iniciar sesión ni abrir el examen. Solo trae instrucciones: **20 preguntas, mínimo 16 aciertos**; se realiza en IBM Training (enlace a *fundamentals-of-quantum-algorithms-badge-quiz*); tras no aprobar en **dos intentos** el examen se bloquea temporalmente (no dice cuántos intentos hay en total ni cuánto dura el bloqueo); insignia digital IBM de nivel **intermedio** (la del curso *General formulation* era *foundational*) emitida vía Credly al correo registrado, para lo cual IBM comparte con Credly nombre, correo e insignia. **No indica** límite de tiempo, temas cubiertos, costo, idioma ni supervisión. Puede no estar disponible por mantenimiento. No realizado: compartir nombre y correo con terceros lo decide el usuario.

## Verificación por simulación

`cuantica/elementos/20_grover.py` comprueba de la Lección 4: la estructura de G y su rotación de 2θ, la tabla de p(N,1) y las cotas, el caso s = 4 con ambos valores de t, el éxito medio con t uniforme (mínimo 0,4522) y un circuito de 3 qubits (P = 0,945312 como la tabla). **No reproduce** que duplicar T falle y no verifica la cota inferior. 

`cuantica/elementos/19_fase_y_shor.py` comprueba de la Lección 3: la QFT y su circuito de m² puertas o menos, la distribución de QPE y sus dos cotas (mínimo observado 0,4059 ≥ 4/π²; máximo 0,0741 ≤ 1/4), M_a para N = 21 con sus autovectores, el ejemplo r = 6 con m = 5 y m = 4, las fracciones continuas con el mcm de los denominadores, y la fracción de a que no fallan (≥ 0,56 en N impares compuestos no potencia de primo hasta 400; N = 9 da 2/7). La QPE se calcula con álgebra exacta, no con controlled-M_a compilada. `cuantica/elementos/18_fundamentos_algoritmicos.py` comprueba de la Lección 2: la Toffoli (filas 4 y 8; 15 puertas con H, T, T†, CNOT), AND/OR/FANOUT reversibles, el XOR booleano (7 puertas, profundidad 4), el circuito Q sobre un sumador completo (con basura y trabajo devueltos a 0), la exponenciación modular por cuadrados repetidos, la factorización del número de 46 dígitos y la división de prueba; las fórmulas de coste de la suma son aritmética sobre los conteos del curso y la medida diferida es una comprobación débil. `cuantica/elementos/17_algoritmos_consulta.py` comprueba de la Lección 1: las cuatro funciones de Deutsch, Deutsch–Jozsa (n = 1 a 6) y la fórmula de su estado final, el error probabilista 2^{−k+1}, Bernstein–Vazirani, la tabla de Simon del curso (cumple la promesa; p(y) = 1/4 sobre y·s = 0) y el post-procesado en GF(2) (P(nulo = {0, s}) ≥ 1 − 2^{−r}). Las muestras de Simon del post-procesado salen de la distribución ideal, no de un circuito. No se verificó la cota clásica de Simon.

## Relectura directa de la Lección 1 (2026-11-22)

`cuantica/elementos/52_algoritmos_de_consulta.py` (59 comprobaciones, con los fragmentos de Qiskit de la página ejecutados con `Statevector`) respalda la puerta de consulta como permutación, Deutsch (los cuatro circuitos y los estados intermedios), Deutsch–Jozsa (36 funciones aleatorias con el `dj_query` de la página; error probabilístico 2^{−k+1}), Bernstein–Vazirani (el mismo circuito da s), Simon (el ejemplo s = 011, probabilidades uniformes en {y : y·s = 0} para todo s con n = 2 a 4, post-procesado por Gauss mod 2: fallo 1/3 000 con k = n + 10) y un argumento de conteo coherente con la cota clásica de Simon. Sin errores de la página. Pendiente: relectura de las lecciones 2 a 4.

## Relectura directa de la Lección 2 (2026-11-22)

`cuantica/elementos/53_fundamentos_algoritmicos.py` (52 comprobaciones) respalda los números de la página (RSA1024 de 309 cifras y 1024 bits, RSA250 = p·q con p, q primos, `factorint` de 46 cifras, gcd = RSA1024), las codificaciones, los circuitos booleanos (XOR 7 puertas y profundidad 4, semisumador 10, sumador completo 21, sumador de n bits 21n − 11, y con XOR elemental 9n − 5 y 5n − 3), la potenciación modular por cuadrados repetidos, la medición diferida, la Toffoli y las puertas AND, OR y FANOUT, la construcción de Q con limpieza de basura (usable como puerta de consulta en Deutsch–Jozsa) y U|x⟩ = |f(x)⟩ para permutaciones aleatorias con Q_f, SWAP y Q_{f⁻¹}. Sin errores de la página. Pendiente: relectura de las lecciones 3 y 4.

## Qué NO cubre la Lección 1

Ejercicios; Qiskit en introducción, modelo de consultas y Simon; la versión de Qiskit en Deutsch–Jozsa (Deutsch muestra 2.1.1); el *recursive Fourier sampling* (solo se nombra). **Shor y QPE** se cubren en la Lección 3 (leída); **Grover** se cubre en la Lección 4 (leída). Solo queda el examen del curso. La reducción de factorización a búsqueda de orden no aparece en la Lección 2; está en la 3.
