# Lección 3 — Quantum circuits

Base: `https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/quantum-circuits/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas se leyeron completas, sin truncamiento reportado. **Ninguna página tiene código de Qiskit** (el código está en las lecciones 1, 2 y 4).

## introducción (`.../introduction`)

Vídeo de John Watrous y diapositivas descargables (no leídos). Anuncia: modelo de circuito, productos internos, ortogonalidad, proyecciones y mediciones proyectivas (que generalizan las de base estándar), teorema de no-clonación e imposibilidad de distinguir con certeza estados no ortogonales.

## circuitos (`.../circuits`)

- **Clásicos:** cables con valores, puertas, sin ciclos; la información fluye de izquierda a derecha (AND, OR, NOT, XOR). La bifurcación de un cable (fan-out) es «gratis» clásicamente, pero hay que contarla como puerta al pasar a circuitos cuánticos.
- **Cuánticos:** cables = qubits, puertas = operaciones; por ahora unitarias y mediciones en base estándar. Los circuitos suelen empezar con todos los qubits en |0⟩, pero se admiten otras entradas.
- Ejemplo de un qubit: H, S, H, T en ese orden (de izquierda a derecha) = la operación T·H·S·H; sobre |0⟩ da (1+i)/2 |0⟩ + (1/√2) |1⟩.
- **Circuito del e-bit:** H en el qubit superior y luego CNOT con el superior de control. Con U = CNOT·(I⊗H): U|00⟩ = Φ⁺, U|01⟩ = Φ⁻, U|10⟩ = Ψ⁺, U|11⟩ = −Ψ⁻ (el signo se puede quitar con un CZ al inicio o un SWAP al final).
- **Convención de Qiskit (la que la Lección 2 aplazó):** el qubit de **arriba** tiene índice 0 y va en la posición **más a la derecha** de la tupla/cadena/producto tensorial; el de abajo tiene el índice mayor y va a la izquierda. Los nombres por defecto son la tupla (q_{n−1}, …, q_0). El curso la llama «una inversión de una convención más común» y «fuente frecuente de confusión», y la sigue al leer diagramas. Remite a la página «Bit-ordering in Qiskit» de la documentación (no leída).
- **Medición:** línea doble de cable clásico; cambia el qubit a su estado posterior y escribe el resultado en el bit clásico al que apunta la flecha. Forma compacta: puerta que consume el qubit y entrega un bit.
- **Símbolos:** cuadrados rotulados para puertas de un qubit; círculo con + para NOT; punto de control relleno para CNOT, Toffoli (CCX) y Fredkin (SWAP controlada); cajas para unitarias arbitrarias y su versión controlada.
- No aparecen: conjuntos universales de puertas, Solovay–Kitaev, Clifford+T, matrices de Pauli.

## productos internos y proyecciones (`.../inner-products-and-projections`)

- Bra = transpuesta conjugada del ket. ⟨ψ|φ⟩ = Σ conj(ψ)·φ. Propiedades: simetría conjugada, lineal en el segundo argumento y conjugado-lineal en el primero, definida positiva, norma ‖ψ‖ = √⟨ψ|ψ⟩, Cauchy–Schwarz.
- **Ortogonal** = producto interno 0. Conjuntos ortogonales y ortonormales; bases ortonormales: la estándar, {|+⟩,|−⟩} y la base de Bell. Un conjunto ortonormal en dimensión n tiene a lo sumo n vectores y se extiende a una base (Gram–Schmidt).
- U es unitaria ⇔ sus filas son ortonormales ⇔ sus columnas son ortonormales; cualquier conjunto ortonormal se completa a una unitaria.
- **Proyección:** Π = Π† (hermítica) y Π² = Π (idempotente); en información cuántica se exigen ambas. Ejemplos: |ψ⟩⟨ψ| y sumas de estos sobre un conjunto ortonormal; toda proyección tiene esa forma.
- **Medición proyectiva:** colección de proyecciones que suman la identidad. El resultado k tiene probabilidad ‖Π_k ψ‖² y el estado posterior es Π_k ψ / ‖Π_k ψ‖. La de base estándar es el caso {|a⟩⟨a|}. Medir un subsistema X = medir {Π_a ⊗ I}.
- Realización: una medición proyectiva se implementa con una unitaria sobre un qubit auxiliar en |0⟩ y una medición estándar de este; el auxiliar guarda una copia del resultado.
- No se tratan las mediciones generales (POVM).

## límites de la información cuántica (`.../limitations-on-quantum-information`)

- **Fase global:** |φ⟩ = α|ψ⟩ con |α| = 1. Mismas probabilidades de medición; cualquier unitaria conserva la relación, así que ninguna operación las distingue. El curso las trata como el mismo estado («una ligera degeneración» de la representación, no una limitación real). Ejemplo: |−⟩ y −|−⟩ son el mismo estado.
- **Fase relativa:** |+⟩ y |−⟩ difieren en fase relativa y se distinguen con certeza (H y medir). Se ilustra con este ejemplo, no se enuncia como teorema general.
- **No-clonación:** para un conjunto clásico Σ con al menos dos elementos, **no existe** un estado φ del sistema Y ni una unitaria U sobre (X, Y) con U(|ψ⟩⊗|φ⟩) = |ψ⟩⊗|ψ⟩ para todo estado ψ de X. Prueba por linealidad: clonar a y b obliga a que (|a⟩+|b⟩)/√2 vaya a (|aa⟩+|bb⟩)/√2, pero clonarlo exige (|a⟩+|b⟩)⊗(|a⟩+|b⟩)/2, que es distinto.
- Observaciones: trata solo la clonación **perfecta**; la aproximada se menciona sin desarrollar. Clonar estados de la base estándar sí funciona (con CNOT); esa misma CNOT no clona |+⟩. Hay un análogo clásico probabilístico con matrices estocásticas.
- **Estados no ortogonales:** con circuitos de unitarias, auxiliares en |0⟩ y una medición estándar del qubit superior, si el circuito da siempre 0 para ψ y siempre 1 para φ, entonces ⟨ψ|φ⟩ = 0. Al revés, los estados ortogonales se distinguen perfectamente con {|φ⟩⟨φ|, I − |φ⟩⟨φ|}.
- No aparecen: esfera de Bloch, matrices de Pauli, observables ni código de Qiskit.
