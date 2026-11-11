# Lección 2 — The stabilizer formalism

Base: `https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction/stabilizer-formalism/`
Leída 2026-11-11 (resumen de un subagente; paráfrasis). Las cuatro páginas se leyeron completas; los circuitos son imágenes no vistas. **Sin código ni versión de Qiskit.**

## introducción (`.../introduction`)

Solo anuncia: observables de Pauli, el código de repetición como código estabilizador, el código de Shor, y codificación, detección y corrección. Aclara que **no todo código de corrección de errores cuánticos es estabilizador**.

## operaciones y observables de Pauli (`.../pauli-operations-and-observables`)

- Las cuatro matrices I, X, Y, Z son **unitarias y hermíticas** (lo dice el curso). Dos Pauli distintas no triviales **anticonmutan** (XY = −YX, etc.). Productos: XX = YY = ZZ = I; XY = iZ, YZ = iX, ZX = iY; Y equivale a XZ salvo fase.
- «Operación de Pauli» = producto tensorial de Pauli con fase 1; las fases ±1 y ±i aparecen solo en el grupo generado. **Peso** = número de factores no identidad. El grupo generado por X, Y, Z tiene 16 elementos; ⟨X,Z⟩ tiene 8; ⟨X⊗X, Z⊗Z⟩ tiene 4. Los elementos con fase ±i no son hermíticos.
- **Observables:** toda matriz hermítica A define una medición proyectiva cuyos resultados son sus autovalores distintos. Las observables de Pauli dan +1 o −1; para una Pauli no trivial de n qubits cada autoespacio tiene rango 2^(n−1). Medir Z⊗Z sobre un estado de Bell da +1 con certeza y **no colapsa** el estado.
- **Circuito:** medición no destructiva por estimación de fase con un qubit de control (resultado 0 ↔ +1, 1 ↔ −1); basta un control porque U² = I; las puertas controladas solo se necesitan en los factores no identidad. ZZ se reduce a una medición de paridad. (Detalles de puertas sin verificar: son imágenes.)
- Se trabaja con vectores de estado y proyectores; no hay matrices de densidad, ni Clifford ni Gottesman–Knill en esta página.

## código de repetición revisado (`.../repetition-code-revisited`)

- Código de 3 bits α|000⟩+β|111⟩ con generadores ZZI e IZZ (autovalor +1 en los estados del código). Grupo estabilizador {III, ZZI, ZIZ, IZZ}; sustituir un generador por ZIZ da el mismo código.
- Síndromes de un X: izquierda, centro, derecha → (−1,+1), (−1,−1), (+1,−1). Los síndromes parten el espacio de 8 dimensiones en cuatro subespacios de 2; el código es el (+1,+1). De los 64 Pauli de 3 qubits, 16 tienen cada síndrome; XXX actúa como X lógico.
- Que un error conmute o anticonmute con cada generador fija el síndrome, **independientemente del estado codificado**.

## códigos estabilizadores (`.../stabilizer-codes`)

- **Definición:** código de n qubits dado por generadores de Pauli P₁…P_r que (1) conmutan por pares, (2) son un conjunto generador mínimo y (3) no generan −I^⊗n. Espacio del código = autoespacio común +1; estabilizador = grupo generado; síndrome = resultados de medir los generadores (todos +1 = sin error).
- **Dimensión 2^(n−r)**, es decir k = n − r qubits lógicos y r = n − k generadores (demostración con proyectores Π = (I+P)/2 y trazas).
- **Casos de un error E:** (1) proporcional a un elemento del estabilizador: no se detecta y es inofensivo; (2) conmuta con todos los generadores pero no está en el estabilizador: no se detecta y actúa de forma no trivial; (3) anticonmuta con algún generador: se detecta.
- **Distancia d** = peso mínimo de un operador del caso 2; notación [[n, m, d]]. Un código de distancia d corrige errores de peso hasta (d−1)/2: se elige la Pauli de menor peso para cada síndrome (encontrarla es difícil en general). Una corrección C sirve si CE es proporcional a un elemento del estabilizador.
- Ejemplos con generadores: repetición de 3 bits (ZZI, IZZ); versión de fase (XXI, IXX); **Shor de 9 qubits (ocho generadores: seis ZZ y dos X)**; Steane [[7,1,3]] (distancia 3 argumentada explícitamente); código de 5 qubits (XZZXI, IXZZX, XIXZZ, ZXIXZ); un código de Bell (ZZ, XX); uno GHZ (ZZI, IZZ, XXX).
- **Cliffords:** generados por H, S y CNOT; T, Toffoli y Fredkin **no** lo son; los Clifford **no son universales**. Conjugaciones: HXH† = Z, HZH† = X, HYH† = −Y, SXS† = Y, SZS† = Z, SYS† = −X. **Gottesman–Knill:** los circuitos Clifford con medición en base computacional se simulan eficientemente de forma clásica. Todo código estabilizador tiene un codificador Clifford con O(n²/log n) puertas.
- No hay matrices de densidad.

## Verificación por simulación

`../08_correccion_errores.py`, parte 5: con los generadores del curso, Shor da [[9,1,3]] (256 elementos en el grupo), el código de 5 qubits da [[5,1,3]] (16 elementos) y la repetición de 3 qubits contra todos los Pauli da [[3,1,1]].
