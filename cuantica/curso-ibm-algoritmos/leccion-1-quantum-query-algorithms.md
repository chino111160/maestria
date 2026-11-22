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


## Relectura directa (2026-11-22)

Releí las cinco páginas yo mismo con el navegador integrado (`introduction` ≈ 1 600 caracteres, `query-model-of-computation` ≈ 10 000, `deutsch-algorithm` ≈ 9 900, `deutsch-jozsa-algorithm` ≈ 20 400, `simon-algorithm` ≈ 14 300); el vídeo de Watrous, las diapositivas y los circuitos son imágenes que no veo. El TeX se lee en las etiquetas `annotation`. La primera lectura la hizo un subagente; el resumen anterior se confirma. Añadidos de la relectura:
- Modelo de consulta: la entrada es una función f: Σⁿ → Σᵐ accesible solo por consultas; la eficiencia es el número de consultas (se ignora el coste de construir las puertas de consulta, que «es parte de preparar la entrada»). La puerta cuántica U_f lleva |y⟩|x⟩ a |y ⊕ f(x)⟩|x⟩, es una matriz de permutación (determinista y su propia inversa). Ejemplos: OR, paridad, mínimo y búsqueda única (con promesa); los problemas «contrived» sirven para explorar extremos (Shor nació de Simon).
- Deutsch: la paridad de f(0)f(1) con una consulta (clásicamente hacen falta dos); la implementación de la página usa `x` sobre el qubit inferior, H en todos, la consulta, H en el superior y mide; el efecto de retroceso de fase (phase kickback) sale de U_f(|ψ⟩|a⟩) = (X^{f(a)}|ψ⟩)|a⟩ y X|−⟩ = −|−⟩; aquí se imprime la versión de Qiskit 2.1.1.
- Deutsch–Jozsa: el estado final antes de medir tiene amplitud de 0ⁿ igual a 2⁻ⁿΣ(−1)^{f(x)} (1 en módulo si f es constante, 0 si es balanceada); la salida es el OR de las n medidas; clásicamente una determinista necesita 2^{n−1} + 1 consultas, pero una probabilística con k consultas aleatorias falla con probabilidad 2^{−k+1} (con k = 11, más del 99,9 %). La función de la página con f(00) = f(01) = f(10) = 0 y f(11) = 1 queda fuera de la promesa («don't care»).
- Bernstein–Vazirani: con f(x) = s·x el mismo circuito de Deutsch–Jozsa (sin el OR) da s con una consulta; clásicamente hacen falta n (argumento de información, y n consultas a las cadenas con un solo 1 bastan). La página aclara que se suele llamar «algoritmo de Bernstein–Vazirani» al de Deutsch–Jozsa y que Bernstein y Vazirani definieron además el *recursive Fourier sampling*, el primer problema con ventaja super-polinomial frente a probabilistas.
- Simon: promesa [f(x) = f(y)] ⇔ [x = y ∨ x ⊕ s = y]; s = 0ⁿ equivale a f inyectiva y s ≠ 0ⁿ a f dos-a-uno con pares {w, w ⊕ s}. Sin retroceso de fase (el registro inferior entra en |0⟩); la medida da y uniforme (s = 0ⁿ) o uniforme en {y : y·s = 0} (s ≠ 0ⁿ). Post-procesado: k = n + 10 ejecuciones, matriz M de k × n y núcleo mod 2 por eliminación gaussiana; s está siempre en el núcleo, y con k = n + r el núcleo es exactamente {0ⁿ, s} con probabilidad ≥ 1 − 2^{−r}. Cota clásica: con menos de 2^{n/2−1} − 1 consultas un algoritmo probabilístico falla con probabilidad ≥ 1/2 (solo se da la intuición).

## Verificación por simulación (relectura)

`../elementos/52_algoritmos_de_consulta.py` (NumPy y Qiskit con `Statevector`; 59 comprobaciones, todas correctas a la primera):
- **Respaldado:** (1) U_f es una matriz de permutación, unitaria y su propia inversa para (n, m) = (1,1), (2,1), (2,3), (3,2); 001 ⊕ 101 = 100; con una sola consulta cualquier bit y valor deja compatibles paridades 0 y 1. (2) Deutsch con el código de la página (`deutsch_function`, `compile_circuit`): los circuitos de f₁ a f₄ son exactamente U_f de las tablas de la página y las salidas son 0, 1, 1, 0 con probabilidad 1; los estados intermedios π₂ y π₃ coinciden con las fórmulas de la página; X|−⟩ = −|−⟩ y U_f(|ψ⟩|a⟩) = (X^{f(a)}|ψ⟩)|a⟩ para ψ aleatorio. (3) Deutsch–Jozsa con el `dj_query` de la página (n = 1 a 6, 36 funciones): siempre cumple la promesa (constante o balanceada; salieron 21 constantes y 15 balanceadas, no exactamente mitad y mitad por azar), P(0ⁿ) = 1 si constante y 0 si balanceada; H^{⊗n}|x⟩ = 2^{−n/2} Σ(−1)^{x·y}|y⟩; la función fuera de la promesa da P(00) = 1/4; con 2^{n−1} consultas todas iguales caben una constante y una balanceada (n = 2, 3); el error probabilístico con k aleatorias es 2^{−k+1} con reposición (0,0977 % con k = 11, acierto 99,902 %) y menor sin reposición (0,226 y 0,043 para n = 5, k = 3 y 5). (4) Bernstein–Vazirani con `bv_query` de la página (30 casos hasta n = 6): devuelve s con probabilidad 1; (s·x) ⊕ (y·x) = (s ⊕ y)·x; la suma 2⁻ⁿ Σ(−1)^{z·x} vale 1 solo si z = 0ⁿ; el método clásico de n consultas recupera s. (5) Simon: el ejemplo de la página (s = 011) cumple la promesa y la medida es uniforme en {y : y·011 = 0}; para todos los s (incluido 0ⁿ) con n = 2, 3, 4 las probabilidades de medida son las de la página; la fórmula con preimágenes; m ≠ n también vale; k = n + 10: fallo observado 1 en 3 000 pruebas (cota 2⁻¹⁰ ≈ 0,1 %), con k = n + 2 el 9,3 % y con k = n el 41,5 %; la eliminación de Gauss mod 2 coincide con el núcleo por fuerza bruta en 300 matrices.
- **Matices:** (a) La cota clásica de Simon solo la comprobé como argumento de conteo (colisión más adivinar queda por debajo de 1/2 con menos de 2^{n/2−1} − 1 consultas, n = 4 a 40 pares), no como demostración completa, y la página tampoco la demuestra. (b) La cota 1 − 2^{−r} es un mínimo; empíricamente el fallo con r = 2 fue 9,3 %, bastante por debajo de 25 %. (c) `dj_query` no elige exactamente el 50 % de constantes y balanceadas en cada muestra; es probabilístico.
- **Errores o inexactitudes de la página:** ninguno encontrado en lo calculable.
- **No verificado:** el vídeo y los circuitos como imágenes; que Shor se inspirara en Simon y que el *recursive Fourier sampling* sea el primer ejemplo super-polinomial (afirmaciones históricas); el uso de `AerSimulator` (usé `Statevector`, equivalente para probabilidades) y el entorno con Qiskit 2.1.1 de la página (aquí 2.6.2).
