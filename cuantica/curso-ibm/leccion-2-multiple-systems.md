# Lección 2 — Multiple systems

Base: `https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/multiple-systems/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). **La página «quantum-information» llegó truncada:** el último ~17 % (SWAP, que CNOT no es producto de operaciones locales, controladas generales, Fredkin, Toffoli) solo se conoce por un resumen de segunda mano y no se recoge aquí.

## introducción (`.../introduction`)

Varios sistemas se ven como uno compuesto, al que se aplica el marco de la lección 1. Medir algunos sistemas y no todos cambia, en general, el estado de los no medidos. Se anuncian las correlaciones y el entrelazamiento como centrales.

## información clásica (`.../classical-information`)

- Estados clásicos del compuesto = **producto cartesiano** de los conjuntos de cada sistema (n sistemas → n-tuplas; {0,1}¹⁰ tiene 1024 estados).
- Convención de nombres: X₀…X_{n−1}, escritos de derecha a izquierda (X_{n−1},…,X₀); el curso dice que es el orden que usa Qiskit. Las cadenas se ordenan alfabéticamente (la significancia baja de izquierda a derecha).
- Independencia: Pr(a,b) = Pr(a)Pr(b); equivale a que el vector sea un **producto tensorial** de dos vectores de probabilidad (estado producto). (½)|00⟩ + (½)|11⟩ está correlacionado, no es independiente.
- Producto tensorial de vectores (coeficiente de |ab⟩ = αₐβ_b, bilineal, |a⟩⊗|b⟩ = |ab⟩) y de matrices (⟨ac|M⊗N|bd⟩ = ⟨a|M|b⟩⟨c|N|d⟩; multiplicativo; el producto de estocásticas es estocástica).
- **CNOT** clásica: control X, objetivo Y; si X = 1 se aplica NOT a Y. En la base 00, 01, 10, 11: 00→00, 01→01, 10→11, 11→10.
- Medición: la marginal Pr(X=a) = Σ_b Pr(a,b) debe cumplirse; si no, medir Y (quizá lejano) permitiría señalizar más rápido que la luz. La probabilidad condicional Pr(Y=b|X=a) describe el estado posterior.
- Incremento módulo 8 de tres bits como matriz de permutación (suma de productos externos, que no es un producto tensorial).

## información cuántica (`.../quantum-information`, parte leída)

- Estado de un compuesto: vector unitario complejo indexado por el producto cartesiano (para 2 qubits: 00, 01, 10, 11). El curso no escribe «ℂ^(2ⁿ)» explícitamente.
- **Estado producto** = producto tensorial de vectores unitarios (la norma es multiplicativa). Ejemplo: ½(|00⟩ + i|01⟩ − |10⟩ − i|11⟩) = ((|0⟩−|1⟩)/√2)⊗((|0⟩+i|1⟩)/√2).
- **Estado entrelazado** = el que no es producto. Argumento para (|00⟩+|11⟩)/√2: el coeficiente de |01⟩ es cero y los de |00⟩ y |11⟩ no; vale con cualquier par de coeficientes no nulos, p. ej. (3/5)|00⟩ + (4/5)|11⟩. Para vectores puros, entrelazamiento = correlación; para estados mixtos es más complicado (matrices de densidad, otro curso).
- **Bell:** Φ⁺ = (|00⟩+|11⟩)/√2, Φ⁻ = (|00⟩−|11⟩)/√2, Ψ⁺ = (|01⟩+|10⟩)/√2, Ψ⁻ = (|01⟩−|10⟩)/√2; los cuatro entrelazados, forman una base (|00⟩ = (Φ⁺+Φ⁻)/√2). La página no muestra cómo construirlos con puertas.
- GHZ = (|000⟩+|111⟩)/√2; W = (|001⟩+|010⟩+|100⟩)/√3; ninguno es producto. Se mencionan qudits y trits.
- **Medición:** de todos los sistemas, (a,b) con probabilidad |⟨ab|ψ⟩|². **Parcial** del sistema X: probabilidad de `a` = Σ_b |α_ab|²; estado posterior = |a⟩⊗(parte de ψ con X=a, normalizada). El estado colapsa **solo lo necesario**. Ejemplo con ψ = (1/√2)|00⟩ − (1/√6)|01⟩ + (i/√6)|10⟩ + (1/√6)|11⟩: medir X da 0 con prob. 2/3 (estado |0⟩⊗((√3/2)|0⟩ − ½|1⟩)) y 1 con prob. 1/3 (|1⟩⊗((i/√2)|0⟩ + (1/√2)|1⟩)).
- Las marginales no pueden depender de si se midió el otro sistema (no-señalización).
- No hay análogo «marginal» como vector de estado: sumar amplitudes no da un estado válido; hacen falta matrices de densidad. **No se define la traza parcial.**
- Tres o más sistemas: GHZ, medir el primero da 0 o 1 con prob. ½ y deja |000⟩ o |111⟩; W, medir el primero da 0 con prob. 2/3 (queda |0⟩⊗Ψ⁺) o 1 con prob. 1/3 (queda |100⟩).
- Unitarias: cualquier unitaria indexada por el producto cartesiano es válida; unitarias independientes se combinan como producto tensorial (unitario, por (A⊗B)† = A†⊗B† y multiplicatividad).

## implementación en Qiskit (`.../qiskit-implementation`)

- Versión impresa: **2.1.1**.
- API: `Statevector.from_label`, `.tensor`, operador `^`, `Operator.from_label`, `Operator.tensor`, `Operator([[…]])` (para CX), `.evolve`, `Statevector([…])`, `.draw("latex")`, `.measure(qargs)`.
- Etiquetas: "0", "1", "+", "-", "r", "l" (r y l son |+i⟩ y |−i⟩; «left/right» alude al espín, no a la posición del qubit).
- Orden: `zero.tensor(one)` da |01⟩ (el argumento de `tensor` es el factor de la derecha). «Qiskit numera los qubits desde 0, de derecha a izquierda» (el detalle completo se aplaza a la lección siguiente); `measure([0])` mide el qubit más a la derecha.
- CX tiene como control el qubit de la izquierda y como objetivo el de la derecha; aplicada a |+⟩⊗|0⟩ da Φ⁺. El ejemplo es simétrico, así que no revela por sí solo cuál índice es el control.
- Medición parcial del estado W: `measure([0])` → "0" con estado (√2/2)|010⟩ + (√2/2)|100⟩; `measure([0,1])` → "00" con estado |100⟩.
