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


## Relectura directa (2026-11-22)

Releí las cuatro páginas yo mismo con el navegador integrado (`introduction` ≈ 1 900 caracteres, `quantum-channel-basics` ≈ 17 700, `representations-of-channels` ≈ 22 300, `representation-equivalence` ≈ 16 700); el vídeo de Watrous, las diapositivas y los circuitos son imágenes que no veo. El texto extraído desordena las matrices, pero el TeX original se lee en las etiquetas `annotation`. El resumen anterior se confirma, incluido lo que **no** aparece: ninguna de las cuatro páginas menciona amortiguamiento de amplitud, bit-flip, T1/T2 ni «Jamiołkowski». Añadidos de la relectura:
- La linealidad se presenta como un **axioma** justificado por consistencia con las mezclas (Φ(pρ + (1−p)σ) = pΦ(ρ) + (1−p)Φ(σ), con extensión única a todas las matrices); la CP se define pidiendo que (Id_Z ⊗ Φ)(ρ) sea densidad para todo Z, y la transposición es el ejemplo de lineal que mapea densidades a densidades pero no es CP. Los canales unitarios, las mezclas convexas (mixed-unitary, Pauli) y el reset sobre la mitad de un Bell («resetear A no afecta a B»: B seguía siendo I/2).
- Stinespring en la forma Φ(ρ) = Tr_G(U(|0⟩⟨0|_W ⊗ ρ)U†) con (W, X) y (G, Y) del mismo tamaño y la convención de Qiskit (X a la derecha); la forma «isométrica» habitual es A = U(|0⟩ ⊗ I).
- Kraus: N ≤ nm. Choi: Tr_Y J = I y J ≥ 0, J/n es el estado que sale de aplicar Φ a la mitad de un par máximamente entrelazado, J(Id) **no** es la identidad.
- La demostración del ciclo 1 ⇒ 2 ⇒ 3 ⇒ 4 ⇒ 1: de J a Kraus por la descomposición J = Σ|ψₖ⟩⟨ψₖ| y la vectorización (apilar columnas) A_k = Σ_a |φ_{k,a}⟩⟨a|, con la identidad (Σ Aₖ†Aₖ)^T = Tr_Y J; de Kraus a Stinespring llenando una unitaria por bloques (primeras n columnas dadas por los Aₖ, el resto por Gram-Schmidt) con W de mN/n estados (N múltiplo de n/mcd(n, m)); y de Stinespring a canal porque añadir un ancilla, aplicar una unitaria, trazar y componer son canales.

## Verificación por simulación (relectura)

`../elementos/49_canales_cuanticos.py` (NumPy):
- **Respaldado:** (1) La transposición aplicada a la mitad de un Bell da autovalor mínimo −0,5 (no es CP) mientras que sola lleva densidades a densidades; el canal unitario, el reset sobre A de un Bell (|0⟩⟨0| ⊗ I/2 con B intacto en I/2), el dephasing sobre B de un Bell (½(|00⟩⟨00| + |11⟩⟨11|)), Δ_ε multiplicando los fuera de la diagonal por 1 − ε y la convexidad de los canales (J PSD y Tr_Y J = I). (2) Los tres circuitos de Stinespring: dephasing con CNOT (X control, W objetivo) y traza de W, dephasing con H sobre W, CZ y traza (= (ρ + ZρZ)/2) y reset con SWAP; la forma isométrica A = U(|0⟩ ⊗ I) cumple A†A = I. (3) Los seis conjuntos de Kraus de la página (dephasing en dos formas, reset, despolarizante en dos formas, unitario) reproducen el canal y cumplen Σ A†A = I; el rango de Kraus (= rango de la Choi) de Ω es 4 (no se puede con 3), el de Δ y del reset es 2. (4) Las Choi de Δ (Σ|a⟩⟨a| ⊗ |a⟩⟨a|), Ω (I ⊗ I/2), reset (I ⊗ |0⟩⟨0|) y la identidad (2|Φ⁺⟩⟨Φ⁺|, no la identidad), el estado de Choi (Id ⊗ Φ)(Bell) = J/n, la fidelidad (dos Kraus del dephasing dan la misma J), que la transposición tiene J = SWAP con autovalor −1 y que Φ(ρ) = Tr_X[(ρᵀ ⊗ I) J]. (5) La demostración para tres canales aleatorios (X = 2, Y = 2, N = 3; X = 2, Y = 3, N = 4; X = 3, Y = 2, N = 5): J es PSD con Tr_Y J = I; los Kraus recuperados de J por vectorización reproducen el canal y cumplen Σ A†A = I y (Σ A†A)ᵀ = Tr_Y J; la unitaria completada por Gram-Schmidt con W de mN/n estados (4, 9 y 4) reproduce el canal; un Stinespring aleatorio es un canal válido y la composición de dos canales también.
- **Matices:** (a) el número mínimo de operadores de Kraus es el rango de la Choi; la cota nm de la página vale pero no es ajustada (Δ y el reset necesitan 2, no 4). (b) La página dice que «la forma de Stinespring que usamos pide (W, X) y (G, Y) del mismo tamaño»; en el paso Kraus → Stinespring eso obliga a rellenar con Kraus nulos hasta que n divida a mN, cosa que ella misma explica.
- **Errores o inexactitudes de la página:** ninguno encontrado en lo calculable.
- **No verificado:** el vídeo, los circuitos como imágenes y los apartados teóricos (la extensión de la linealidad a todas las matrices como axioma).
