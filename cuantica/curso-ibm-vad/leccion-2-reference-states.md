# Lección 2 — Reference states (curso «Variational algorithm design»)

Base: `https://quantum.cloud.ibm.com/learning/courses/variational-algorithm-design/reference-states`. Leída 2026-11-11 con el navegador integrado (4 529 caracteres de texto de la página, con las fórmulas en LaTeX; paráfrasis mía). Trae 5 celdas de código; **las imágenes de salida (diagramas de circuito) no se vieron**; sin versiones de librerías; sin preguntas de comprobación.

## Contenido
- **Estado de referencia:** el punto de partida fijo del problema, normalmente |0⟩, pero configurable para codificar mejor el problema; se prepara con un unitario **no parametrizado** U_R tal que |ρ⟩ = U_R|0⟩. La página dice que con una conjetura o un dato de una solución óptima conocida «el algoritmo variacional probablemente converge más rápido» (no lo demuestra ni lo mide).
- **Por defecto:** |0⟩^{⊗n}, con U_R ≡ I; válido en muchos casos.
- **Clásico:** |001⟩ desde |000⟩ con una X en el qubit 0 (orden de Qiskit: el qubit 0 es el bit menos significativo). Código: `QuantumCircuit(3)`, `x(0)`.
- **Cuántico** (superposición o entrelazamiento): (|100⟩ + |111⟩)/√2 con H en el qubit 0, CNOT de 0 a 1 y X en el qubit 2. La página escribe U_R ≡ X₂ CNOT₀₁ H₀ |000⟩, es decir, incluye el estado en la definición del operador (errata de notación).
- **Plantillas:** `TwoLocal(2, "rx", "cz", entanglement="linear", reps=1)` con los parámetros ligados a [π/2, π/3, π/3, π/2]; se tratan con detalle en la lección siguiente.
- **Específicos de la aplicación:** en un clasificador variacional, el mapa de características `zz_feature_map(feature_dimension=2, reps=2)` con data = [0,1, 0,2] ligada.
- **Resumen:** cuatro tipos (por defecto, clásico, cuántico, específico de la aplicación); la referencia es un punto de partida **fijo** y el ansatz añade la forma variacional.

## Qué NO aparece
Cómo elegir la referencia ni cuánta ayuda da (ninguna comparación numérica); versiones de librerías; las salidas; el estado Hartree-Fock u otras referencias de química (no se nombran en esta página); la advertencia de que `TwoLocal` esté o no obsoleto.

## Verificación por simulación
`../26_estados_de_referencia.py` (Qiskit 2.6.2; **suprimí los avisos de deprecación sin mirarlos**, así que no sé si `TwoLocal` lo está en esta versión, aunque funcionó): |000⟩ y X₀|000⟩ = |001⟩; H₀, CNOT₀₁ y X₂ dan (|100⟩ + |111⟩)/√2 exactamente; `TwoLocal` con 4 parámetros y los valores del curso coincide con rx, rx, cz, rx, rx a mano (solapamiento 1,000000000000); `zz_feature_map(2, reps=2)` con [0,1, 0,2] coincide con dos repeticiones de H, P(2x) y R_ZZ(2(π − x₀)(π − x₁)), y queda con 0 parámetros libres, es decir, fija. **Sobre «converge más rápido»:** con el hamiltoniano de 2 qubits de la lección 1 y un ansatz fijo de 4 parámetros, partir de |10⟩ (la base de menor energía, −1,2) usa de media 108 evaluaciones de COBYLA frente a 137 desde |00⟩ (la de mayor energía, +1,2), con 117 desde |01⟩ y 115 desde |11⟩; **las cuatro referencias alcanzan el fundamental (−1,678521) en el 100 % de 20 inicios**. Es una señal débil a favor de la afirmación de la página (una diferencia del orden de 20 %, un problema de 2 qubits, una semilla y un optimizador), no una prueba. **No se verificó** nada con primitivas de IBM ni con problemas grandes.
