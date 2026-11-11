---
tipo: entidad
modulo: [M3]
tags: [cuantica, curso, ibm-quantum-learning, algoritmos-cuanticos, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Fundamentals of Quantum Algorithms» (IBM Quantum Learning)

Segundo curso de la serie «Understanding quantum information and computation» (los otros: [[entidades/curso-ibm-basics-of-quantum-information]], [[entidades/curso-ibm-foundations-quantum-error-correction]] y *General formulation*, ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]). Fuente del proyecto [[entidades/proyecto-cuantica]]. Se eligió para respaldar Deutsch–Jozsa, Grover, QPE y Shor, que mis scripts 03 y 04 implementan y cuya ventaja la sección 7 de [[conceptos/mecanica-cuantica-basica]] afirmaba sin fuente.

- Base: <https://quantum.cloud.ibm.com/learning/en/courses/fundamentals-of-quantum-algorithms>
- Prerrequisitos: la portada no lista; remite al curso *Basics* como primero de la serie (inferencia, no requisito declarado).
- Notas por lección: `cuantica/curso-ibm-algoritmos/`.
- Examen en IBM Training; no realizado.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Quantum query algorithms (Deutsch, Deutsch–Jozsa, Bernstein–Vazirani, Simon) | **leída 2026-11-11** |
| 2. Quantum algorithmic foundations (factorización y mcd, coste computacional, simular computación clásica) | **leída 2026-11-11** |
| 3. Phase estimation and factoring (estimación de fase, Shor) | pendiente |
| 4. Grover's algorithm | pendiente |
| Examen | pendiente |

La lectura la hace un subagente (paráfrasis; cinco páginas completas en la Lección 1, circuitos como imágenes no vistas). Los títulos de las lecciones 2 a 4 salen de la tabla de contenidos de la portada.

## Lección 1 — qué dice (paráfrasis)

El modelo de consultas cuenta solo las consultas a f, con la puerta unitaria U_f: |x⟩|y⟩ → |x⟩|y ⊕ f(x)⟩. **Deutsch:** 1 consulta cuántica frente a 2 clásicas, por retroceso de fase. **Deutsch–Jozsa:** 1 consulta frente a 2^{n−1}+1 clásicas deterministas; probabilista con k muestras, error 2^{−k+1}; Bernstein–Vazirani recupera s con el mismo circuito. **Simon:** sin retroceso de fase; las medidas son uniformes sobre {y : y·s = 0}; con n + 10 ejecuciones y eliminación gaussiana en GF(2) se obtiene s con probabilidad > 99,9 %; la cota clásica es exponencial (2^{n/2−1} − 1 consultas para acertar con probabilidad mayor que 1/2). La página advierte que llamar «Bernstein–Vazirani» al algoritmo de Deutsch–Jozsa es confuso. Notas en `cuantica/curso-ibm-algoritmos/leccion-1-quantum-query-algorithms.md`.

## Lección 2 — qué dice (paráfrasis)

Coste = **tamaño del circuito** (número de puertas) para entradas de n bits, con las puertas elementales X, Y, Z, H, S, S†, T, T†, CNOT y la medida (conjunto universal; su prueba no se cubre). Familias de circuitos y uniformidad; polinomial como «eficiente». Costes: suma O(n) (21n − 11 puertas), multiplicación O(n²), mcd por Euclides O(nm), exponenciación modular O(n³), división de prueba O(2^{n/2}), number field sieve 2^{O(n^{1/3}(lg n)^{2/3})} (creído). **La factorización y el mcd se presentan como problemas distintos**: la página no enuncia ninguna reducción. **Toffoli** (CCNOT, construible con H, T, T† y CNOT) simula AND y OR con un qubit de trabajo por puerta; FANOUT con CNOT; el circuito Q de «calcular, copiar y deshacer» da Q(|y⟩|0ᵏ⟩|x⟩) = |y ⊕ f(x)⟩|0ᵏ⟩|x⟩ con O(t) puertas, reutilizando el trabajo. Medida diferida: cada medida intermedia se aplaza con un auxiliar y un CNOT. Sin Qiskit (solo SymPy y `math.gcd`). Notas en `cuantica/curso-ibm-algoritmos/leccion-2-quantum-algorithmic-foundations.md`.

## Verificación por simulación

`cuantica/18_fundamentos_algoritmicos.py` comprueba de la Lección 2: la Toffoli (filas 4 y 8; 15 puertas con H, T, T†, CNOT), AND/OR/FANOUT reversibles, el XOR booleano (7 puertas, profundidad 4), el circuito Q sobre un sumador completo (con basura y trabajo devueltos a 0), la exponenciación modular por cuadrados repetidos, la factorización del número de 46 dígitos y la división de prueba; las fórmulas de coste de la suma son aritmética sobre los conteos del curso y la medida diferida es una comprobación débil. `cuantica/17_algoritmos_consulta.py` comprueba de la Lección 1: las cuatro funciones de Deutsch, Deutsch–Jozsa (n = 1 a 6) y la fórmula de su estado final, el error probabilista 2^{−k+1}, Bernstein–Vazirani, la tabla de Simon del curso (cumple la promesa; p(y) = 1/4 sobre y·s = 0) y el post-procesado en GF(2) (P(nulo = {0, s}) ≥ 1 − 2^{−r}). Las muestras de Simon del post-procesado salen de la distribución ideal, no de un circuito. No se verificó la cota clásica de Simon.

## Qué NO cubre la Lección 1

Ejercicios; Qiskit en introducción, modelo de consultas y Simon; la versión de Qiskit en Deutsch–Jozsa (Deutsch muestra 2.1.1); el *recursive Fourier sampling* (solo se nombra). **Shor y QPE** están en la Lección 3 y **Grover** en la 4, aún sin leer (la Lección 2 solo menciona de pasada a Grover; no trata la reducción de factorización a periodo): hasta entonces siguen sin fuente leída en la sección 7 de [[conceptos/mecanica-cuantica-basica]].
