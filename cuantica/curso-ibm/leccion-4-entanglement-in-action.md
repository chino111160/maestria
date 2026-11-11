# Lección 4 — Entanglement in action

Base: `https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cinco páginas y la del examen se leyeron completas, sin truncamiento reportado. Los diagramas de circuitos (imágenes) no los vio el subagente: describe los circuitos por el texto y el código.

## teleportación (`.../quantum-teleportation`)

- Alice tiene A, Bob tiene B, y (A,B) está en Φ⁺ (un e-bit). Alice tiene además un qubit desconocido Q (que puede estar entrelazado con un sistema R). Solo puede enviar bits clásicos.
- Argumento por no-clonación: un mensaje clásico difundido podría ser copiado por un espía, así que la comunicación clásica sola no transmite un qubit.
- **Protocolo:** (1) Alice aplica CNOT (control Q, objetivo A) y luego H sobre Q. (2) Mide A (resultado a) y Q (resultado b) en la base estándar y envía a y b a Bob. (3) Bob aplica X a B si a = 1 y Z si b = 1: a controla X, b controla Z. Tabla: ab = 00 → I, 01 → Z, 10 → X, 11 → ZX.
- Estado tras H: (1/2) de cuatro términos, (α|0⟩+β|1⟩)|00⟩, (α|0⟩−β|1⟩)|01⟩, (α|1⟩+β|0⟩)|10⟩, (α|1⟩−β|0⟩)|11⟩. Cada resultado tiene probabilidad 1/4 con independencia de α y β; tras la corrección B queda siempre en α|0⟩+β|1⟩.
- Los resultados de Alice no llevan información sobre el estado. Q no se clona: la medición lo deja en |b⟩ y el e-bit se «quema» (A deja de estar entrelazado con B); ese es el coste.
- Con Q entrelazado a R (α|0⟩|γ₀⟩ + β|1⟩|γ₁⟩), B y R terminan con esa misma forma para todo resultado: se conservan las correlaciones.
- **Recursos:** un e-bit + dos bits clásicos.
- **No-señalización:** la página **no** enuncia «sin comunicación más rápida que la luz». Dice que «aún no hay comunicación» antes del mensaje clásico y que la aparente dependencia de B respecto a α, β es una ilusión del álgebra. Menciona destilación de entrelazamiento y la teleportación de puertas.

## codificación superdensa (`.../superdense-coding`)

- Se envían dos bits clásicos c, d con un qubit y un e-bit compartido Φ⁺.
- **Codificación (sobre A):** si d = 1, Z; si c = 1, X. Tabla cd: 00 → I, 01 → Z, 10 → X, 11 → XZ; dan Φ⁺, Φ⁻, Ψ⁺, Ψ⁻.
- **Decodificación (Bob):** CNOT (control A, objetivo B), luego H sobre A; se mide B para c y A para d. Φ⁺→00, Φ⁻→01, Ψ⁺→10, Ψ⁻→11 (hasta signo).
- Recursos: un qubit enviado, un e-bit consumido, dos bits recibidos. Cita el teorema de Holevo: sin entrelazamiento compartido, un qubit lleva a lo sumo un bit clásico; el curso lo llama «duplicar» la capacidad.

## juego CHSH (`.../chsh-game`)

- Un árbitro da a Alice un bit x y a Bob un bit y (uniformes e independientes); responden bits a, b sin comunicarse. **Ganan si a ⊕ b = x ∧ y.**
- **Clásico:** ninguna estrategia determinista gana los cuatro casos. Ganar (0,0), (0,1) y (1,0) fuerza b(1) = a(0) = b(0) = a(1), lo que pierde en (1,1). a = b = 0 gana 3 de 4. Las estrategias probabilísticas (con aleatoriedad compartida) no superan a la mejor determinista. Óptimo clásico = **3/4**.
- **Cuántico:** estado compartido Φ⁺; ψ_θ = cos θ |0⟩ + sin θ |1⟩ y U_θ = |0⟩⟨ψ_θ| + |1⟩⟨ψ_{θ+π/2}| (= R_y(−2θ) en su convención). Alice usa U₀ si x = 0 y U_{π/4} si x = 1; Bob usa U_{π/8} si y = 0 y U_{−π/8} si y = 1; ambos miden en la base estándar. Pr(a = b) = cos²(α−β). Probabilidad de ganar en cada pareja de preguntas: (2+√2)/4 = cos²(π/8) ≈ **0,854**.
- **Tsirelson:** el curso llama a (2+√2)/4 la probabilidad óptima de cualquier estrategia cuántica (cualquier estado entrelazado y mediciones) y lo nombra desigualdad de Tsirelson, sin demostrarla.
- CHSH es una prueba de Bell (no existen variables ocultas locales). Menciona el Nobel de Física 2022 (Aspect, Clauser, Zeilinger).

## implementación en Qiskit (`.../qiskit-implementation`)

- Versión impresa: **2.1.1**.
- Importa `QuantumCircuit`, `QuantumRegister`, `ClassicalRegister`, `AerSimulator` (de `qiskit_aer`), `plot_histogram`, `array_to_latex`, `marginal_distribution`, `UGate`. Pensado para notebook (`display`). Control clásico con `with circuito.if_test((registro_o_bit, valor), label=…)`; **no** usa `c_if`, ni primitivas `Sampler/Estimator`, ni backends falsos.
- **Teleportación:** registros Q, A, B (1 qubit cada uno) y a, b (1 bit clásico cada uno): `h(A); cx(A,B)` (e-bit); `cx(Q,A); h(Q)`; `measure(A,a); measure(Q,b)`; `if_test((a,1)): x(B)` y `if_test((b,1)): z(B)`. Prueba: una `UGate` aleatoria sobre Q, el protocolo, y la inversa de esa puerta sobre B; el bit de prueba debe dar 0 con certeza (se filtra con `marginal_distribution`).
- **Superdensa:** versión básica con c = "1", d = "0": `h(0); cx(0,1); z(0) si d; x(0) si c; cx(0,1); h(0); measure_all()` → "10" en 1024 de 1024 disparos. Versión con bits aleatorios generados con un qubit «moneda».
- **CHSH:** el circuito hace `h(0); cx(0,1)`, Alice aplica `ry(0)` o `ry(−π/2)` y Bob `ry(−π/4)` o `ry(π/4)`, y miden. En 1000 partidas: **0,867** cuántica y **0,747** clásica (a = x, b = 1−y).
- El orden de bits en los *counts* **no se explica** en la página (inferencia del subagente, no del curso: el carácter de la izquierda es el bit clásico de mayor índice; aquí es inocuo porque la condición de victoria es simétrica en a y b).

## examen (`.../exam`)

20 preguntas en IBM Training; se necesitan al menos 16 aciertos; si se aprueba se envía una insignia por correo (Credly). Tras dos intentos fallidos se bloquea temporalmente. No lo he hecho; el enlace externo no se leyó.
