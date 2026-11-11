# Lección 2 — Quantum channels (curso «General formulation of quantum information»)

Base: `https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/quantum-channels/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas se leyeron completas, pero el texto llegó por un extractor de modelo pequeño: **las fórmulas son su transcripción, no el LaTeX original**, y los circuitos (SVG) no se vieron. Sin código de Qiskit (solo se menciona su convención de orden).

## introduction
Los cambios de estado físicamente realizables en tiempo discreto se describen con canales: unitarias, circuitos y el ruido. Anuncia tres representaciones equivalentes (Stinespring, Kraus, Choi). Las mediciones como canales se dejan para la lección siguiente.

## quantum-channel-basics
- Canal = mapa **lineal** de matrices de densidad a matrices de densidad, que sigue siendo válido al actuar sobre un sistema y dejar otro intacto: **conserva la traza (TP) y es completamente positivo (CP)**. La **transposición** es positiva pero no CP.
- Los canales forman un conjunto convexo. Unitario: Φ(ρ) = UρU†. Mixed-unitary: Σ pₖ UₖρUₖ†; canales de Pauli: mixed-unitary con matrices de Pauli.
- Ejemplos: **reset** Λ(ρ) = Tr(ρ)|0⟩⟨0|; **dephasing completo** Δ (anula la fuera de diagonal) y **parcial** Δ_ε = (1−ε)Id + εΔ (la fuera de diagonal se multiplica por 1−ε); **despolarizante completo** Ω(ρ) = Tr(ρ) I/2 y **parcial** Ω_ε = (1−ε)ρ + εΩ(ρ). Δ se presenta como la forma extrema de decoherencia.
- Con un par de Bell: aplicar reset a un qubit deja el otro en I/2; aplicar Δ a uno lo vuelve una mezcla clásica ½|00⟩⟨00| + ½|11⟩⟨11|.

## representations-of-channels
- **Stinespring:** añadir un ancilla en |0⟩, aplicar una unitaria, trazar un sistema; Φ(ρ) = Tr_W(U(|0⟩⟨0|⊗ρ)U†). No es única.
- **Kraus:** Φ(ρ) = Σ AₖρAₖ† con **Σ Aₖ†Aₖ = I** (equivale a conservar la traza; la CP sale de la forma). Kraus de los canales: dephasing {|0⟩⟨0|, |1⟩⟨1|} o {I/√2, σ_z/√2}; reset {|0⟩⟨0|, |0⟩⟨1|}; despolarizante {matrices unidad/√2} o {I, σ_x, σ_y, σ_z}/2 (al menos 4 operadores). No da Kraus de los canales parciales.
- **Choi:** J(Φ) = Σ |a⟩⟨b| ⊗ Φ(|a⟩⟨b|); es fiel (dos canales son iguales si y solo si tienen la misma J). J(Δ) = diag(1,0,0,1), J(Ω) = I₄/2, J(Id) con unos en las cuatro esquinas.
- Circuitos de Stinespring: dephasing con CNOT hacia el ancilla y trazar; variante H–CZ–H, que da ½ρ + ½σ_zρσ_z; reset con un SWAP con un ancilla |0⟩.

## representation-equivalence
Demuestra el ciclo: (1) Φ es un canal ⇒ (2) J(Φ) ≥ 0 y Tr_Y J = I ⇒ (3) existe una representación de Kraus con Σ Aₖ†Aₖ = I ⇒ (4) existe una de Stinespring ⇒ (1).

## Qué NO aparece
**Amortiguamiento de amplitud**, **bit-flip** (ni el nombre «phase-flip»), **T1, T2** y «relajación» no aparecen en ninguna de las cuatro páginas. «Decoherencia» solo como concepto asociado al dephasing. El nombre «Jamiołkowski» tampoco.

## Verificación por simulación
`../11_canales_kraus.py` (numpy, matrices exactas) comprueba todo lo anterior: completitud de los cinco conjuntos de Kraus, que las dos representaciones del dephasing y del despolarizante son el mismo canal, las matrices de Choi citadas, que la transposición tiene J con un autovalor −1, los tres circuitos de Stinespring, la reconstrucción de Kraus desde J (2 ⇒ 3), el decaimiento (1−ε) de los canales parciales. Su parte 7 (amortiguamiento de amplitud y T1) es **derivación propia sin fuente**.
