# Lección 3 — General measurements (curso «General formulation of quantum information»)

Base: `https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/general-measurements/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas se leyeron sin fallos ni aviso de truncamiento, pero el texto llegó por un extractor: **las fórmulas son su transcripción**. Sin código de Qiskit.

## introduction
En el curso básico solo se vieron mediciones proyectivas; esta lección las generaliza. Presenta dos tareas: **discriminación de estados** y **tomografía** (muchas copias independientes de un estado desconocido).

## formulations-of-measurements
- Dos descripciones equivalentes: colecciones de matrices (una por resultado) o canales cuya salida es un estado clásico (matriz diagonal). Solo resultados finitos. Destructivas (solo resultado) frente a no destructivas (con estado posterior).
- Proyectiva: {Π_a} con ΣΠ_a = I; probabilidad ‖Π_a ψ‖² o Tr(Π_a ρ).
- **General (POVM):** {P_a} semidefinidas positivas con ΣP_a = I; p(a) = Tr(P_a ρ). Es una distribución porque Tr(QR) ≥ 0 si Q, R son semidefinidas positivas. Las proyecciones son un caso particular.
- Ejemplos: base estándar (proyectiva); P₀ = [[2/3, 1/3],[1/3, 1/3]], P₁ = [[1/3, −1/3],[−1/3, 2/3]] (autovalores 1/2 ± √5/6; con |+⟩ dan 5/6 y 1/6); **tetraédrica** con P_a = |φ_a⟩⟨φ_a|/2 sobre los vértices de un tetraedro de la esfera de Bloch.
- Como canal: Φ(ρ) = Σ_a Tr(P_a ρ)|a⟩⟨a|, con Kraus P_a = Σ_k A_k†|a⟩⟨a|A_k.
- **Mediciones parciales:** sobre un sistema conjunto, p(a) = Tr((P_a⊗I)ρ), y el estado de Z condicionado es σ_a = Tr_X((P_a⊗I)ρ)/p(a) (estado clásico-cuántico).

## naimark-theorem
Toda medición general se implementa añadiendo un auxiliar Y en |0⟩, aplicando una unitaria U sobre (Y, X) y **midiendo Y** en la base estándar (como Stinespring, pero el auxiliar se mide en vez de descartarse). Demostración: U con √P_a en la primera columna de bloques (ortonormal porque ΣP_a = I), completada con Gram–Schmidt. El estado posterior es √P_a ρ √P_a / Tr(P_a ρ), con libertad de aplicar unitarias V_a distintas por resultado. Versión con Kraus: Σ A_a†A_a = I, p(a) = Tr(A_a†A_a ρ). Los «instrumentos cuánticos» se nombran sin describir. El texto extraído no usa la palabra «dilatación».

## discrimination-and-tomography
- **Discriminación de dos estados** (probabilidades p y 1−p): el óptimo usa la descomposición espectral de pρ₀ − (1−p)ρ₁, con Π₀ sobre autovalores ≥ 0; **probabilidad de acierto = 1/2 + (1/2)‖pρ₀ − (1−p)ρ₁‖₁** (Helstrom–Holevo). Para tres o más estados no hay forma cerrada: se plantea un SDP, con la condición de optimalidad de Holevo–Yuen–Kennedy–Lax (Q_a = Σ_b p_b ρ_b P_b − p_a ρ_a ≥ 0 para todo a). Con los cuatro estados tetraédricos y probabilidades uniformes, la medición tetraédrica acierta con 1/2 y es óptima (Q_a = (I − |φ_a⟩⟨φ_a|)/4).
- **Tomografía de qubit:** con N copias, o se mide cada una por separado o se mide conjuntamente (mejor en principio, difícil). Por Paulis: tres grupos de copias, ρ̃ = (I + α_xX + α_yY + α_zZ)/2. Por la medición tetraédrica: ρ = Σ_a (3Tr(P_aρ) − 1/2)|φ_a⟩⟨φ_a|, con n_a/N ≈ Tr(P_aρ). Ambos estimadores son hermíticos y de traza 1 pero **pueden no ser semidefinidos positivos**; se redondea poniendo a cero los autovalores negativos y renormalizando. Convergencia por ley de grandes números; se nombra Hoeffding.

## Qué NO aparece
Código de Qiskit; ejemplos numéricos de tomografía con datos; cotas explícitas de N; definición formal de instrumentos cuánticos; ejercicios.

## Verificación por simulación
`../15_mediciones_povm.py`: autovalores y probabilidades del ejemplo no proyectivo; suma = I y |⟨φ_a|φ_b⟩|² = 1/3 en la tetraédrica; Naimark (unitaria construida a partir de √P_a; medir el auxiliar reproduce Tr(P_aρ) en ambos ejemplos); estado posterior y Kraus; Helstrom (200 casos al azar: la probabilidad de acierto con los proyectores de D coincide con la fórmula y ninguna POVM aleatoria de dos resultados la supera); medición tetraédrica con acierto 1/2 y Q_a ≥ 0; fórmula de reconstrucción exacta; error de tomografía ≈ 1/√N; con N = 30 y el estado |0⟩ el estimador tetraédrico no es semidefinido positivo en 186 de 200 casos.
