---
tipo: concepto
modulo: [M3]
tags: [cuantica, computacion-cuantica, algebra-lineal, qubit, fundamentos]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 0
estado: activo
---

# Mecánica cuántica básica (lo mínimo para computación cuántica)

Página de fundamentos para el proyecto personal [[entidades/proyecto-cuantica|`cuantica/`]]. **No nace de una fuente cruda del vault** (`fuentes: 0`): es conocimiento general de referencia, escrito al abrir el proyecto. Cuando se ingiera un libro o curso (p. ej. Nielsen & Chuang, o el texto de Qiskit), se citará aquí. La idea central: la computación cuántica es **álgebra lineal sobre números complejos** más una regla probabilística de medición — por eso el puente natural es con M3 (ver `lenear algebra.pdf` y Strang en [[modulos/m3-matematicas-avanzadas]]).

## 1. Los postulados, en lenguaje de ingeniería

| Postulado | Qué dice | Análogo en ingeniería |
|---|---|---|
| **Estado** | Un sistema aislado se describe por un vector unitario en un espacio de Hilbert (espacio vectorial complejo con producto interno). | El vector de estado `x` de [[conceptos/espacio-de-estados]], pero complejo y de norma 1. |
| **Evolución** | El estado cambia por una transformación **unitaria** `U` (`U†U = I`), reversible. | Sistema lineal sin pérdidas; `U` conserva la norma como una rotación. |
| **Medición** | Medir una observable da un resultado aleatorio; la probabilidad es `\|amplitud\|²` y el estado **colapsa** al resultado. | Una salida ruidosa, pero la medición destruye la información no medida. |
| **Composición** | Sistemas compuestos viven en el **producto tensorial** de sus espacios. | La dimensión crece como `2ⁿ`, no `2·n`. |

## 2. El qubit

Un bit clásico es 0 o 1. Un **qubit** es un vector unitario en `ℂ²`:

```
|ψ⟩ = α|0⟩ + β|1⟩,     |α|² + |β|² = 1,     α, β ∈ ℂ
```

- `|0⟩ = [1, 0]ᵀ` y `|1⟩ = [0, 1]ᵀ` son la base computacional. `α` y `β` son **amplitudes** (complejas), no probabilidades.
- **Superposición**: no es "0 y 1 a la vez" en sentido práctico, sino una combinación lineal con amplitudes definidas. Al medir en la base computacional: `P(0) = |α|²`, `P(1) = |β|²`.
- **Fase**: las amplitudes son complejas, así que `α` y `β` llevan fase. La **fase global** es inobservable; la **fase relativa** sí importa y es la que produce la interferencia.
- **Esfera de Bloch**: `|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩`. Cada estado puro de un qubit es un punto de la esfera (θ polar, φ azimutal). Las puertas de un qubit son rotaciones de la esfera.

## 3. Notación de Dirac (bra-ket)

- `|ψ⟩` (ket) = vector columna. `⟨ψ|` (bra) = su transpuesta conjugada (`ψ†`).
- `⟨φ|ψ⟩` = producto interno; `|⟨φ|ψ⟩|²` = probabilidad de hallar `|ψ⟩` en `|φ⟩`.
- `|φ⟩⟨ψ|` = producto externo (matriz). Un proyector sobre `|ψ⟩` es `|ψ⟩⟨ψ|`.
- Base de Hadamard: `|+⟩ = (|0⟩+|1⟩)/√2`, `|−⟩ = (|0⟩−|1⟩)/√2`. Misma probabilidad 50/50 al medir en Z, pero **distinguibles** por su fase relativa.

## 4. Puertas de un qubit (matrices unitarias 2×2)

| Puerta | Matriz | Efecto |
|---|---|---|
| **X** (NOT) | `[[0,1],[1,0]]` | `\|0⟩↔\|1⟩`; rotación π sobre X |
| **Z** | `[[1,0],[0,−1]]` | invierte el signo de `\|1⟩` (cambia fase) |
| **Y** | `[[0,−i],[i,0]]` | rotación π sobre Y |
| **H** (Hadamard) | `(1/√2)[[1,1],[1,−1]]` | `\|0⟩→\|+⟩`, `\|1⟩→\|−⟩`; crea superposición |
| **S**, **T** | `diag(1,i)`, `diag(1,e^{iπ/4})` | fases de π/2 y π/4 |
| **Rx, Ry, Rz(θ)** | `exp(−iθσ/2)` | rotación arbitraria; base de los circuitos **parametrizados** |

Las puertas de Pauli (`X, Y, Z`) y la identidad forman una base de las matrices 2×2. Además de unitarias, las Pauli son **hermíticas** (`A = A†`): las observables son matrices hermíticas y sus autovalores reales (±1 en las Pauli) son los resultados posibles de la medición.

## 5. Varios qubits y entrelazamiento

- Dos qubits viven en `ℂ⁴` (`|00⟩, |01⟩, |10⟩, |11⟩`); `n` qubits en `ℂ^{2ⁿ}`. Este crecimiento exponencial es a la vez el atractivo y la razón por la que simularlos clásicamente es costoso (≈ 30 qubits ya exigen GB de RAM).
- **Estado producto**: `|ψ⟩⊗|φ⟩`, se puede factorizar. **Entrelazado**: no se puede.
- **CNOT** (puerta de 2 qubits): invierte el objetivo si el control es `|1⟩`. Con H + CNOT se obtiene un **estado de Bell**:

```
|0⟩|0⟩ --H(q0)--> (|00⟩+|10⟩)/√2 --CNOT(q0→q1)--> (|00⟩+|11⟩)/√2 = |Φ⁺⟩
```

Medir un qubit del par fija el resultado del otro (correlación perfecta), sin que eso permita comunicar información más rápido que la luz. Es el recurso que usan teleportación cuántica, codificación superdensa y la mayoría de algoritmos.
- Un conjunto universal habitual: `{H, T, CNOT}` (aproxima cualquier unitaria con la precisión deseada).

## 6. Medición, ruido y decoherencia

- La medición proyecta el estado y es **irreversible**; por eso se repite el circuito miles de veces (**shots**) para estimar probabilidades. El error estadístico escala como `1/√shots`.
- **Teorema de no-clonación**: no existe una operación que copie un estado cuántico desconocido. Distinto de lo clásico, donde copiar un bit es trivial.
- **Decoherencia**: la interacción con el entorno degrada la superposición y la fase. Se caracteriza con tiempos `T1` (relajación de amplitud) y `T2` (pérdida de fase). Hoy los dispositivos son **NISQ** (*Noisy Intermediate-Scale Quantum*): decenas a cientos de qubits ruidosos, sin corrección de errores completa.
- Estados mixtos: cuando hay ruido o ignorancia se usa la **matriz de densidad** `ρ` (hermítica, traza 1) en vez de un ket. Los simuladores con ruido trabajan con `ρ`.

## 7. Qué resultados "se ganan" y cuáles no

- Hay ventajas probadas o fuertemente sospechadas en: factorización (Shor), búsqueda no estructurada (Grover, ganancia cuadrática `√N`), simulación de sistemas cuánticos, ciertos problemas de álgebra lineal.
- **No** es un acelerador general: la mayoría de tareas de control, procesamiento de señales o aprendizaje automático actuales no tienen ventaja cuántica demostrada. En el estado NISQ actual, esto es sobre todo investigación y aprendizaje.

## Conexiones con la maestría

- **M3 (álgebra lineal, optimización):** todo lo anterior es álgebra lineal compleja; la teoría de autovalores y [[conceptos/fundamentos-de-optimizacion|optimización]] reaparecen en VQE y QAOA.
- **M7 / [[conceptos/espacio-de-estados]]:** evolución unitaria = sistema lineal conservativo. Los observables hermíticos recuerdan a la salida `y = Cx`, pero con medición probabilística y colapso. Hay un puente de control: el **control cuántico** (pulsos que llevan un qubit a un estado deseado) es un problema de control óptimo.
- **M4 (ciencia de datos):** el **aprendizaje automático cuántico** usa circuitos parametrizados entrenados por gradiente; es el terreno de PennyLane.
- **Tesis / SynchroCity:** la optimización del control semafórico se puede escribir como problema combinatorio (QUBO / Ising) y atacarlo con QAOA o annealing cuántico — hipótesis de exploración, sin ventaja demostrada hoy. Ver [[conceptos/programacion-entera-y-modelado-logico]] y [[conceptos/algoritmos-metaheuristicos-optimizacion]] como baselines clásicos.

## Próximos pasos del proyecto

1. Página de **programación cuántica**: modelo de circuito, y la misma idea (estado de Bell) en Qiskit, Cirq y PennyLane.
2. Fijar el objetivo del proyecto con el usuario (ver "Pendiente de definir" en [[entidades/proyecto-cuantica]]).
3. Elegir una primera fuente para ingerir y reemplazar `fuentes: 0` por citas verificables.
