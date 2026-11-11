# Lección 1 — Correcting quantum errors

Base: `https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction/correcting-quantum-errors/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas se leyeron completas; los circuitos son imágenes no leídas. Sin código de Qiskit.

## introducción (`.../introduction`)

La información cuántica es muy frágil y debe aislarse del entorno, pero a la vez hay que inicializarla, aplicarle puertas y medirla con precisión; esa tensión llevó a algunos a dudar de que la computación cuántica pudiera funcionar. La corrección de errores cuánticos es la herramienta clave para computadores a gran escala, y el curso es optimista. Anuncia el código de Shor de 9 qubits («el primero») y la discretización de errores. No define canales de ruido ni menciona NISQ.

## códigos de repetición (`.../repetition-codes`)

- **Clásico:** 0→000 y 1→111, decodificado por mayoría; corrige un solo cambio. En un canal binario simétrico con probabilidad de cambio p, el error tras decodificar es 3p² − 2p³, que mejora al caso sin código solo si p < 1/2.
- **Cuántico:** α|0⟩+β|1⟩ → α|000⟩+β|111⟩, con dos qubits auxiliares y dos CNOT. El curso aclara que **no es clonación** (por la no-clonación).
- **Errores de bit (X):** un circuito de paridad con dos auxiliares da un **síndrome** (00, 01, 11, 10) que localiza el qubit volteado **sin colapsar el estado codificado**; se corrige con X en ese qubit.
- **Errores de fase (Z):** el código simple no los detecta; una Z en cualquier qubit equivale a una Z lógica. Para p pequeño, el código incluso empeora la probabilidad de error de fase (3p(1−p)² + p³ > p para 0 < p < 1/2).
- **Código modificado:** con Hadamards tras los CNOT se codifica α|+++⟩+β|−−−⟩, que detecta Z pero ya no X.
- Corregir X, Z o ambas en un qubit implica corregir cualquier error de un qubit (lo desarrolla la página de discretización).

## código de Shor de 9 qubits (`.../shor-code`)

- **Concatenación:** código de fase como código externo y el de bit-flip aplicado a cada uno de los tres qubits como código interno → 9 qubits en tres bloques.
- Estados lógicos: |0⟩ → (|000⟩+|111⟩)^⊗3 / (2√2); |1⟩ igual con signos menos.
- Corrige X bloque a bloque. Los Z se tratan decodificando el código interno, revisando el externo y recodificando; una Z en cualquier qubit de un bloque tiene el mismo efecto, así que solo se identifica el bloque (código **degenerado**). X y Z simultáneos se corrigen por separado porque XZ = −ZX.
- Análisis con errores Y independientes de probabilidad p por qubit: la protección falla con probabilidad 1 − (1−p)⁹ − 9p(1−p)⁸ (dos o más errores). Hay mejora si p está por debajo del punto de equilibrio ≈ **0,0323**. El del código de repetición clásico es 1/2. El curso dice que el código de Shor «no es en realidad muy bueno en términos prácticos».
- No menciona Steane, código de superficie ni el teorema del umbral (ese está en la Lección 4).

## discretización de errores (`.../discretization-of-errors`)

- **Errores unitarios de un qubit:** U = αI + βX + γY + δZ. Medir el síndrome proyecta el error sobre una sola Pauli con probabilidades |α|², |β|², |γ|², |δ|², que suman 1; el estado corregido es un producto ξ ⊗ |ψ⟩⟨ψ| y la aleatoriedad queda en los qubits de síndrome, que se descartan.
- **Errores arbitrarios:** un canal Φ con operadores de Kraus A_j = α_j I + β_j X + γ_j Y + δ_j Z, Φ(σ) = Σ_j A_j σ A_j†. Menciona canales de desfase, despolarizante y de reinicio como ejemplos; los detalles «no se muestran».
- Usa Y = iXZ y matrices de densidad, que **no define** (no enuncia hermiticidad ni traza 1 en palabras).
- Se generaliza a códigos de varios qubits, donde los errores son productos tensoriales de Pauli.
- «Rotación de la esfera de Bloch» aparece solo como imagen informal de un error pequeño de puerta; sin parametrización. No hay T1/T2 ni código de Qiskit.
