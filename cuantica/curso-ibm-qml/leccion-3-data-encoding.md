# Lección 3 — Data encoding (curso «Quantum machine learning»)

Base: `https://quantum.cloud.ibm.com/learning/courses/quantum-machine-learning/data-encoding`. Leída 2026-11-11 (subagente; paráfrasis).

**Cobertura parcial.** La página tiene 63 103 caracteres y solo llegaron literales los primeros 39 902 (~63 %), hasta la mitad de la sección del feature map Z. El resto (ZFM, ZZFM, PFM, codificación hardware-eficiente, referencias) llegó solo como resumen generado, **sin verificar contra el texto**, y se marca abajo como «de segunda mano». Reintentar da el mismo corte. No se vieron circuitos, gráficas de Bloch ni los `draw("mpl")`. Sin vídeos. **Versión de Qiskit: no aparece.**

## Texto literal
- **Notación:** X = {x^(j)}; Φ(x) frente a U(x); normalización min-max frente a normalización cuántica.
- **Basis:** P bits → P qubits en un estado de base; cada característica ocupa su grupo. (5, 7, 0) con 4 bits por valor → |0101 0111 0000⟩ (12 qubits); solo puertas X. No declara coste de puertas.
- **Amplitude:** vector de N componentes normalizado → n ≥ log₂N qubits, |ψ⟩ = (1/α) Σ xᵢ|i⟩, α² = Σ xᵢ², con relleno de ceros. (4, 8, 5) → (4|00⟩ + 8|01⟩ + 5|10⟩ + 0|11⟩)/√105. El texto dice que la preparación es O(N) y que en CNOT es «exponencial» (ahorro exponencial de espacio al precio de un aumento exponencial de tiempo); puede bajar a O(log N) en casos concretos; el coste de carga puede anular la ventaja.
- **Angle:** R_Y(x_k)|0⟩ = cos(x_k/2)|0⟩ + sin(x_k/2)|1⟩; N características en N qubits; estado producto; profundidad típica 1 antes de transpilar; conviene escalar a (0, 2π]; la variante con R_X da una fase relativa compleja; algunas referencias usan sin(x) en vez de sin(x/2).
- **Phase:** P(φ) = e^{iφ/2} R_Z(φ), |x_k⟩ = (|0⟩ + e^{ix_k}|1⟩)/√2 tras H; N qubits; profundidad 2 con la capa de H; |0⟩ es autoestado de P, así que hace falta H antes. Se usa en ZFM y ZZFM.
- **Dense angle:** dos características por qubit, R_Y(θ) y R_Z(φ): |x_k, x_l⟩ = cos(x_k/2)|0⟩ + e^{ix_l} sin(x_k/2)|1⟩; N/2 qubits.
- **efficient_su2:** con reps = 1 y 2 qubits codifica 8 parámetros; con 3 qubits, 12 características (0,1 a 1,2).
- **Preguntas de comprobación y respuestas:** (4, 8, 5) en basis → 0100 1000 0101 (12 qubits); (9, 8, 6, 2, 9, 2) en amplitude → 3 qubits, α = √270; 5 características en angle → 5 qubits; 8 en phase → 8; 6 en dense → 3; codificar (0, π/4, π/2) con RY; comparación amplitude frente a basis (orden preservado y codificación densa, frente a coste). Salidas numéricas del texto: [0,5477225575051662, 0,48686449556014766, 0,36514837167011077, 0,12171612389003691, 0,5477225575051662, 0,12171612389003691, 0, 0]; un ejemplo de 15 valores → 4 qubits con relleno a 16.

## De segunda mano (resumen, sin verificar)
- **ZFM:** una repetición es (⊗ₖ P(xₖ)) H^{⊗N}; Qiskit mapea β a P(2β); estado producto, simulable clásicamente.
- **ZZFM:** añade R_ZZ(θ) entre pares con θ = 2(π − x_q)(π − x_p); entrelazamiento lineal, circular o completo; conjetura de dureza clásica (solo nombrada).
- **PFM:** U(x) = exp(i Σ_S φ_S(x) Π σᵢ), φ_S = xᵢ si S = {i} y Π(π − x_j) si |S| ≥ 2; α por defecto 2 en [0, 4]; ejemplo `paulis=["Y","XX"]`; galería de 18 PFM.
- **Hardware:** puertas de N qubits no nativas, SWAP para qubits no acoplados, conjunto nativo CZ/ID/RZ/SX/X en `ibm_torino`; la profundidad lógica puede ser menor que la transpilada; PFM y ZZFM tienen más puertas de dos qubits que efficient_su2 y ZFM.

## Qué NO aparece
Versiones de las librerías; profundidades numéricas de ZFM, ZZFM y PFM; las salidas de esos bloques (son imágenes); la lista completa de referencias; criterios para escoger entre codificaciones; el efecto de la codificación sobre el rendimiento del clasificador.

## Verificación por simulación
`../22_codificacion_datos.py` (Qiskit 2.6.2): basis (4, 8, 5) → |0100 1000 0101⟩ en 12 qubits; amplitude: (9, 8, 6, 2, 9, 2) da α = √270 = 16,431677 y **la lista de amplitudes coincide con la del curso**, n = ⌈log₂N⌉ (3→2, 6→3, 15→4, 1000→10) y la preparación exacta con `initialize` transpilada a {cx, u} usa 1, 4, 11, 26 y 57 CX para 2 a 6 qubits (crece como 2ⁿ, o sea lineal en N; es el recuento de la síntesis genérica de Qiskit, no un mínimo ni una fórmula del curso); angle: RY(x)|0⟩ = cos(x/2)|0⟩ + sin(x/2)|1⟩, 5 características en 5 qubits con profundidad 1 y estado producto; phase: H y P(x) dan (|0⟩ + e^{ix}|1⟩)/√2, P(φ) = e^{iφ/2} R_Z(φ) y P(φ)|0⟩ = |0⟩; dense: RY(a) y RZ(b) dan cos(a/2)|0⟩ + e^{ib} sin(a/2)|1⟩ salvo fase global; recuentos 5→5, 8→8, dense 6→3; efficient_su2 con reps = 1: 8 parámetros con 2 qubits y 12 con 3. **Del resumen de segunda mano, sí se comprobó** que `z_feature_map` equivale a H y P(2x) y da un estado producto (entropía 4,7e-15), y que `zz_feature_map` equivale a H, P(2x) y R_ZZ(2(π − x₀)(π − x₁)) salvo fase global y entrelaza (entropía 0,3022); tras transpilar a {cx, rz, sx, x} la profundidad fue 3 (ZFM) y 6 (ZZFM) para 2 qubits. **No se verificó:** PFM y su galería, la conjetura de dureza clásica, las profundidades en `ibm_torino`, ni el coste «exponencial» de amplitude más allá de los 2 a 6 qubits probados.
