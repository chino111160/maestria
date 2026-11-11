---
tipo: entidad
modulo: [M3]
tags: [cuantica, curso, ibm-quantum-learning, qiskit, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Basics of quantum information» (IBM Quantum Learning)

Primer curso de la serie «Understanding quantum information and computation» de IBM Quantum Learning. Es la **primera fuente externa** del proyecto [[entidades/proyecto-cuantica]]; sustituye a Nielsen & Chuang, que no está en el vault. Es una fuente **web, no un archivo local**, así que se cita por URL. Se ingiere una lección a la vez.

- Base: <https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information>
- Autoría: la portada no nombra autor; John Watrous aparece solo como presentador del vídeo de la Lección 1.
- Requisitos que declara: álgebra lineal básica, números complejos, conjuntos y funciones.
- Versión de Qiskit que muestra el curso: **2.2.3** (mis scripts usan 2.6.2).
- Serie relacionada: *Fundamentals of quantum algorithms*, *General formulation of quantum information*, *Foundations of quantum error correction*.

Notas por lección en carpeta propia: [`cuantica/curso-ibm/`](../../cuantica/curso-ibm/README.md) (paráfrasis, versionada).

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Single systems (introducción, información clásica, información cuántica, implementación en Qiskit) | **leída 2026-11-11** |
| 2. Multiple systems (introducción, información clásica, información cuántica, implementación en Qiskit) | **leída 2026-11-11** (la página «Quantum information» llegó truncada: falta ~17 %, con SWAP, controladas, Fredkin y Toffoli) |
| 3. Quantum circuits (circuitos, productos internos y proyecciones, límites de la información cuántica) | **leída 2026-11-11** (sin código de Qiskit) |
| 4. Entanglement in action (teleportación, codificación superdensa, juego CHSH, Qiskit) | **leída 2026-11-11** |

Las cuatro lecciones están leídas (más la página del examen: 20 preguntas, 16 aciertos para la insignia; no lo he hecho). La lectura fue hecha por un subagente que devolvió un resumen parafraseado; yo no vi las páginas directamente.

## Lección 1 — qué dice (paráfrasis)

- **Clásico:** un sistema tiene un conjunto finito de estados Σ; un bit es Σ={0,1}. Un estado probabilístico es un vector de probabilidades. Medir revela el estado y la descripción pasa a |a⟩; el curso lo presenta como actualización de *conocimiento*, no del sistema. Operaciones: funciones (matrices con un solo 1 por columna) y matrices estocásticas (columnas que suman 1).
- **Dirac:** |a⟩ ket, ⟨a| bra, ⟨a|b⟩ = 1 si a=b y 0 si no; |b⟩⟨a| es una matriz unitaria elemental. El curso aclara que la notación no es exclusiva de la información cuántica.
- **Estado cuántico:** vector columna complejo con Σ|αₖ|² = 1 (norma euclídea 1). «Superposición» y «combinación lineal» se tratan como esencialmente sinónimos; el curso no usa la fórmula «0 y 1 a la vez».
- **Medición (solo en base estándar en esta lección):** la probabilidad del resultado `a` es |⟨a|ψ⟩|² (regla de Born).
- **Operaciones:** matrices unitarias (U U† = U† U = I), que son exactamente las que llevan vectores unitarios a vectores unitarios. La medición no se trata como operación unitaria.
- **Puertas de un qubit:** Pauli I, X, Y, Z (X = NOT o «bit flip», Z = «phase flip»); Hadamard H, con H|0⟩=|+⟩, H|1⟩=|−⟩ y su uso para distinguir |+⟩ de |−⟩; fase P_θ = diag(1, e^{iθ}) con S = P_{π/2}, T = P_{π/4}, Z = P_π; y R = HSH, con R² = X («raíz cuadrada de NOT»).
- **Qiskit (versión 2.2.3):** `Statevector` (con `.is_valid()`, `.measure()` que devuelve resultado y estado posterior, `.sample_counts()`, `.evolve()`), `Operator`, `QuantumCircuit` de 1 qubit. Tras medir, el estado posterior es el vector de la base observado «hasta una fase global».

## Lección 2 — qué dice (paráfrasis)

Producto cartesiano de estados clásicos; producto tensorial de vectores y matrices; estado producto frente a entrelazado (no producto); estados de Bell, GHZ y W; CNOT; medición parcial con colapso «solo hasta donde hace falta»; marginales que no pueden depender de medir el otro sistema (no-señalización); unitarias independientes como producto tensorial. Qiskit: `Statevector.tensor` y `^`, `Operator.tensor`, `measure(qargs)`; los qubits se numeran desde 0 de derecha a izquierda; versión mostrada 2.1.1. Detalle de contraste en [[conceptos/mecanica-cuantica-basica]], «Lección 2».

## Lección 3 — qué dice (paráfrasis)

Modelo de circuito y convención completa de Qiskit (qubit 0 arriba y a la derecha); circuito del e-bit y su unitaria; productos internos, ortogonalidad, proyecciones hermíticas e idempotentes y mediciones proyectivas; fase global frente a fase relativa; **teorema de no-clonación** (solo perfecta, con unitarias) e imposibilidad de distinguir con certeza estados no ortogonales. Notas completas en `cuantica/curso-ibm/leccion-3-quantum-circuits.md`; contraste en [[conceptos/mecanica-cuantica-basica]], «Lección 3».

## Lección 4 — qué dice (paráfrasis)

Teleportación (e-bit + 2 bits clásicos; correcciones X^a y Z^b), codificación superdensa (2 bits con 1 qubit y 1 e-bit; cita Holevo), juego CHSH (3/4 clásico frente a cos²(π/8) ≈ 0,854 cuántico, cota de Tsirelson) y su implementación con Qiskit 2.1.1 (`if_test`, `AerSimulator`; 0,867 cuántico frente a 0,747 clásico en 1000 partidas). Notas en `cuantica/curso-ibm/leccion-4-entanglement-in-action.md`; contraste en [[conceptos/mecanica-cuantica-basica]], «Lección 4».

## Qué NO cubre la Lección 1

Esfera de Bloch, matrices de densidad y estados mixtos, hermiticidad de las Pauli, no-clonación y decoherencia/T1/T2. La Lección 2 no cubre ninguno de ellos y la 3 cubre solo la no-clonación; la esfera de Bloch, la hermiticidad de las Pauli, la universalidad y el ruido siguen sin respaldo tras las lecciones 1 a 3. Esas afirmaciones de mis páginas **siguen sin respaldo de esta fuente**; ver [[conceptos/mecanica-cuantica-basica]] (sección «Fuentes y verificación»).

## Ver también

[[conceptos/mecanica-cuantica-basica]], [[conceptos/programacion-cuantica-circuitos]], [[entidades/proyecto-cuantica]]
