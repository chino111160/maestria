# Lección 1 — Single systems

Base: `https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/single-systems/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis).

## introducción (`.../introduction`)

La información cuántica modela la información en sistemas cuánticos abstraída de los detalles físicos. La lección trata vectores de estado con entradas complejas, mediciones que extraen información clásica y operaciones unitarias, siempre sobre **un** sistema aislado.

## información clásica (`.../classical-information`)

- Un sistema tiene un conjunto finito y no vacío de estados clásicos Σ; un bit es Σ = {0,1}.
- Estado probabilístico = vector de probabilidades (entradas no negativas que suman 1). Ejemplo: 3/4 |0⟩ + 1/4 |1⟩.
- Medir revela el estado y la descripción pasa a |a⟩. El curso lo presenta como actualización de *conocimiento*, no del sistema.
- Operaciones deterministas: funciones f: Σ→Σ, con una matriz que tiene un solo 1 por columna. Probabilísticas: matrices estocásticas (columnas que suman 1). La composición es producto de matrices y el orden importa.
- Notación de Dirac: |a⟩ ket, ⟨a| bra, ⟨a|b⟩ = 1 si a = b y 0 si no, |b⟩⟨a| matriz elemental. El curso aclara que no es exclusiva de lo cuántico.

## información cuántica (`.../quantum-information`)

- **Estado:** vector columna complejo con Σ|αₖ|² = 1 (norma euclídea 1). Ejemplos: |0⟩, |1⟩, |+⟩ = (|0⟩+|1⟩)/√2, |−⟩ = (|0⟩−|1⟩)/√2, (1+2i)/3 |0⟩ − 2/3 |1⟩.
- «Superposición» y «combinación lineal» son esencialmente sinónimos; el curso no dice «0 y 1 a la vez».
- ⟨ψ| es la transpuesta conjugada de |ψ⟩ (el conjugado hace falta para los productos internos, que se aplazan).
- **Medición** (solo en base estándar aquí): el resultado `a` ocurre con probabilidad |⟨a|ψ⟩|² (regla de Born). Las mediciones generales se aplazan.
- **Unitaria:** U U† = U† U = I; son exactamente las aplicaciones que envían vectores unitarios a vectores unitarios. Son las operaciones permitidas; la medición no se trata como operación aquí.
- **Puertas de un qubit:**
  - Pauli: I, X = [[0,1],[1,0]] (bit flip / NOT), Y = [[0,−i],[i,0]], Z = [[1,0],[0,−1]] (phase flip). Aviso del curso: las letras X, Y, Z se usan también para otras cosas.
  - Hadamard H = (1/√2)[[1,1],[1,−1]]: |0⟩→|+⟩, |1⟩→|−⟩, |+⟩→|0⟩, |−⟩→|1⟩. Sirve para distinguir |+⟩ de |−⟩ con certeza (H y medir).
  - Fase P_θ = diag(1, e^{iθ}); S = P_{π/2}, T = P_{π/4}, I = P₀, Z = P_π.
  - R = HSH, con R² = X («raíz cuadrada de NOT»).
  - También aparecen una permutación de 3 estados (suma módulo 3) y la matriz 4×4 de la transformada cuántica de Fourier.
- No aparecen: esfera de Bloch, matrices de densidad, estados mixtos, hermiticidad.

## implementación en Qiskit (`.../qiskit-implementation`)

- Versión impresa por el curso: **2.2.3** (recomienda mostrar siempre la versión antes del código).
- API: `Statevector` (`.draw`, `.is_valid()`, `.measure()` que devuelve resultado y estado posterior, `.sample_counts(n)`, `.evolve()`), `Operator` (desde matriz, `Operator.from_circuit`), `QuantumCircuit(1)` con `.h .t .s .y`, `plot_histogram`, `array_to_latex`.
- Tras medir (1+2i)/3 |0⟩ − 2/3 |1⟩, el estado posterior es (1+2i)/√5 |0⟩ o −|1⟩, «equivalentes hasta una fase global» (detalle aplazado a la lección de circuitos).
- El orden de bits no se trata aquí.
