---
tipo: entidad
modulo: [M4, M3]
tags: [cuantica, curso, ibm-quantum-learning, diagonalizacion, vqe, krylov, sqd, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Quantum diagonalization algorithms» (IBM Quantum Learning)

Curso sobre diagonalización de matrices con computación cuántica: parte de métodos clásicos que motivan los cuánticos, sigue con la implementación en ordenadores reales y discute qué factores determinan el escalado clásico frente al cuántico. Continúa a [[entidades/curso-ibm-variational-algorithm-design]] (el VQE de aquí es el mismo patrón) y se relaciona con [[conceptos/fundamentos-de-optimizacion]].

- Base: <https://quantum.cloud.ibm.com/learning/courses/quantum-diagonalization-algorithms>
- Público declarado: gente con algo de experiencia en computación cuántica; instructor y versión de Qiskit no aparecen en la portada. Prerrequisitos: guía «Get started» y «Basics of Quantum Information» (John Watrous).
- Notas por lección: `cuantica/curso-ibm-diagonalizacion/`.
- Examen en IBM Training con insignia por Credly (se comparten nombre, correo e insignia); no realizado. Según su página: 20 preguntas, mínimo 16 correctas (80 %), dos intentos antes del bloqueo temporal, encuesta posterior al curso.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Introduction | **leída 2026-11-11** |
| 2. Variational quantum eigensolver | **leída 2026-11-11** |
| 3. Quantum Krylov methods | **leída 2026-11-11** |
| 4. Sample-based quantum diagonalization | **leída 2026-11-11** |
| 5. Implementing SQD | **leída 2026-11-11** |
| 6. Sample-based Krylov quantum diagonalization | **leída 2026-11-11** |
| Examen | página leída 2026-11-11; no realizado |

Lectura con el navegador integrado (texto completo de la página).

## Lección 1 — qué dice (paráfrasis)

Muchos problemas son diagonalizaciones de matrices que superan a los métodos exactos clásicos. Dos usos del ordenador cuántico: **VQE** (valores esperados en cuántico, optimización en clásico) y **SQD** (mediciones que identifican subespacios; la diagonalización de la proyección es clásica). El curso promete discutir qué determina el escalado clásico frente al cuántico. Examen: 20 preguntas, mínimo **70 %** (la página de VAD pedía 80 %). Sin código, cifras ni referencias; todo el potencial es afirmación. Notas en `cuantica/curso-ibm-diagonalizacion/leccion-1-introduction.md`.

## Lección 2 — qué dice (paráfrasis)

VQE = hamiltoniano + ansatz + Estimator + optimizador clásico; se apoya en el principio variacional. El Estimator mide grupos de Paulis que conmutan qubit a qubit; el coste pasa de depender de la dimensión (O(N²) por iteración) a depender de la precisión y del número de grupos. Ejemplo de 2 qubits en hardware (COBYLA, 10 000 disparos, 50 iteraciones) que termina en −0,533 frente a −0,7029. Fortalezas (hardware actual, circuitos someros) y debilidades (heurístico, mediciones, ruido, barren plateaus). Compara con ADAPT-VQE, QPE (O(1/ε) frente a O(1/ε²) de VQE), Krylov, SQD, SKQD y QSCI. Notas en `cuantica/curso-ibm-diagonalizacion/leccion-2-vqe.md`.

## Lección 3 — qué dice (paráfrasis)

Subespacio de Krylov K_r = span{v, Av, …}, Arnoldi, proyección y diagonalización; justificado por el descenso por gradiente; en clásico gana a la diagonalización completa a partir de cierta dimensión. **KQD:** subespacio unitario generado por U = e^{−iH dt} con Trotter, H̃ y S por test de Hadamard (versión «eficiente» que supone que |0…0⟩ es autoestado), problema de autovalores generalizado con umbral. Ejemplo de hardware: Heisenberg anisotrópico de 10 qubits, subespacio de dimensión 4, energías 10; 5,93; 4,41; 3,92 frente a un «exacto» de 2,39. Coste: shots × G_CP × r². Notas en `cuantica/curso-ibm-diagonalizacion/leccion-3-krylov.md`.

## Lección 4 — qué dice (paráfrasis)

SQD = proyectar H sobre el subespacio generado por bitstrings muestreados y diagonalizar en clásico. Tres casos con una H de 8 × 8 (soporte completo, incompleto, completo más sobrantes), por qué no basta el muestreo uniforme (2³² estados), dependencia de la dispersión de la función de onda y comparación con VQE (un solo circuito, cota superior, tolerancia al ruido). Notas en `cuantica/curso-ibm-diagonalizacion/leccion-4-sqd-overview.md`.

## Lección 5 — qué dice (paráfrasis)

SQD para el N₂ (6-31g, 32 qubits) con el patrón Qiskit de cuatro pasos: ansatz LUCJ inicializado con CCSD, transpilación para heavy-hex, 10 000 shots en un QPU, recuperación de configuraciones autoconsistente y proyección/diagonalización por lotes con `qiskit-addon-sqd`. Resultado: error de 24 mHa, sin precisión química. Notas en `cuantica/curso-ibm-diagonalizacion/leccion-5-sqd-implementation.md`.

## Lección 6 — qué dice (paráfrasis)

SKQD: se muestrean los circuitos de Krylov unitario (Néel + e^{−iH k dt}, Lie-Trotter de 6 pasos) de una cadena XXZ antiferromagnética de 22 espines, se seleccionan los bitstrings con 11 unos y se proyecta H sobre el subespacio acumulado; con r = 5 y 100 000 shots por circuito en un QPU la energía converge hacia −23,934184. Notas en `cuantica/curso-ibm-diagonalizacion/leccion-6-skqd.md`.

## Verificación por simulación

`cuantica/elementos/37_skqd.py` (lección 6; vector de estado de 22 qubits sin ruido): **un número que no coincide** — la energía «exacta» de la página (−23,934184) no es la del fundamental del modelo (−23,936013; el primer excitado es −23,934933). **Respaldado:** convergencia con r (error 0,108; 0,042; 0,015; 0,0065 para r = 2 a 5, subespacio de 6303 estados), el fundamental es disperso (Néel tiene solapamiento 0,306), un subespacio aleatorio de igual dimensión no mejora a Néel, un dt demasiado pequeño empeora (0,094 con dt = 0,05). **Matiz:** dt = 0,15 sobrepasa π/‖H‖ (0,131; 0,089 con la suma de coeficientes) pese al consejo de la página, sin perjudicar en la versión muestreada (dt = 0,3 da 0,0042). En mi simulación sin ruido no se ejercita la selección posterior. No verificado: hardware, cifras de la gráfica y ventaja.

`cuantica/elementos/36_sqd_implementacion.py` (lección 5; PySCF, ffsim y `qiskit-addon-sqd` no instalados, no se reprodujo el N₂): **un error de la página** — el subespacio no está generado por «máx. 500 vectores» sino que es el producto de cadenas α por β únicas (dimensiones 147² a 796² ≈ 6×10⁵, el 3 % de la dimensión FCI de 19 millones). **Matiz:** el SQD de la página (24 mHa) queda peor que el CCSD que inicializa el ansatz (6,85 mHa), cosa que no menciona. Respaldado: la aritmética de orbitales/qubits y el ejemplo a mano de recuperación. Réplica propia en un Hubbard de 7 sitios: el error lo domina el tamaño del subespacio; la recuperación no mostró mejora clara (una semilla, modelo pequeño).

`cuantica/elementos/35_sqd_vision_general.py` (lección 4): **respaldado** el 8 × 8 (−0,5357; −0,2111), la H ancha (−1,4267 frente a −2,2081) y la cota superior (0 violaciones en 15 067 proyecciones aleatorias). **Matices:** (1) la «tolerancia al ruido» solo vale si el subespacio contiene todo el soporte del fundamental; con soporte parcial el vector extra recibe amplitud no nula (0,066) y la energía sube; (2) «sin varianza» es cierto dado el subespacio, pero el subespacio es aleatorio: en un Ising de 10 qubits la desviación del error es 0,067 con 50 muestras; (3) la dimensión 65 780 × 65 780 del N₂ coincide con C(26, 5), el número de determinantes por espín, no con la dimensión completa de H (≈ 4,3 × 10⁹); es una inferencia mía. No verificado: 2951 términos de Pauli y 1187 grupos del N₂, ni el número de shots de VQE.

`cuantica/elementos/34_krylov_cuantico.py` (lección 3): **errores de fondo en el ejemplo de hardware.** (1) Con J_X ≠ J_Y, |0…0⟩ no es autoestado de H (‖H|0⟩ − E|0⟩‖ = 6), así que el Hadamard eficiente de la página da matrices H̃ y S distintas de las verdaderas (diferencia 2,15 en H̃ frente a una evolución Trotter directa; con J = (2, 2, 2) coinciden). (2) El «exacto» 2,3915 es el mínimo del bloque de una excitación, no el fundamental de H, que es −35,108; el KQD ideal con evolución exacta ya da 0,54 con d = 4. (3) La cota del Apéndice II omite dt y no se cumple (β = 0,84 frente a 0,26 con δ = 0,5, dt = 0,1745, d = 5). (4) La matriz de prueba no es semidefinida positiva como pide la definición. Respaldado: el ejemplo a mano, el argumento del descenso, el dt = 0,1745 y la ventaja de tiempo a n ≳ 110 en una pasada. No hardware, mitigación ni ventaja.

`cuantica/elementos/33_vqe_diagonalizacion.py` (lección 2): **un error de la página** — `efficient_su2` con 4 qubits y 3 repeticiones tiene 32 parámetros, no 16 (los 16 son de 2 qubits). Respaldado: los dos hamiltonianos y sus energías fundamentales (−1,14598 y −0,70293), 4 parámetros del ansatz, principio variacional, error de muestreo ∝ 1/√M. El H₂ de 4 qubits necesita 5 grupos qubit a qubit (2 con conmutación general); el ejercicio de agrupación de la página tiene mínimo 5. **El −0,533 de hardware no es ruido de disparo** (con 10 000 disparos simulados la energía final es −0,702). No hardware ni los demás métodos.

`cuantica/elementos/32_sqd_juguete.py` (lección 1): **ilustración propia, no verificación**. En un Ising de 10 qubits, proyectar H sobre los bitstrings muestreados del fundamental exacto es variacional y mejora con más bitstrings, pero depende de lo concentrado que esté el estado: con g = 0,3 bastan 26 bitstrings (error 2e-2); con g = 2 hacen falta 1 005 de 1 024 para error 0,11.

## Qué NO cubre lo leído

El examen (solo leí su página de entrada, no las preguntas); escalado, ventaja y hardware.
