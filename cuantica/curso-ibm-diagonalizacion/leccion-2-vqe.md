# Lección 2 — Variational quantum eigensolver (curso «Quantum diagonalization algorithms»)

Base: `https://quantum.cloud.ibm.com/learning/courses/quantum-diagonalization-algorithms/vqe`. Leída 2026-11-11 con el navegador integrado (43 758 caracteres de texto, con código y salidas de texto; las imágenes de salida no se vieron; hay un vídeo introductorio que no se vio; paráfrasis mía). Incluye preguntas de comprobación con respuestas ocultas que no abrí. Versión de Qiskit: no aparece en el texto.

## Contenido
- **Qué es VQE:** cuatro componentes: operador (hamiltoniano), ansatz (circuito parametrizado, a veces con estado de referencia como Hartree-Fock), Estimator y optimizador clásico. La página avisa de que VQE por sí solo «probablemente no basta» para cálculos a escala de utilidad, pero es el arquetipo híbrido y la base de métodos más avanzados.
- **Hamiltoniano de ejemplo:** H₂ de 4 qubits (Jordan-Wigner, 15 términos de Pauli, matriz 16 × 16), energía fundamental −1,1459778 hartrees; destaca que ZZII e YYYY no conmutan.
- **Estimator:** H se descompone en grupos de términos que se miden a la vez; el Estimator supone **conmutación qubit a qubit**; el coste depende del número de grupos (G_CP) y de la precisión; fórmulas de error propagado (σ ∝ √(Σ c_α² σ_α²/M)).
- **Principio variacional** (E_var ≥ E₀) como ejercicio.
- **Flujo clásico frente a cuántico:** el paso caro clásico es ⟨ψ|H|ψ⟩ con O(N²) multiplicaciones por iteración (matriz densa N × N); en el flujo cuántico se cambia a «precisión requerida × número de Paulis no conmutantes»; útil para matrices dispersas o con pocos grupos (espines); menos para química (cientos a millones de cadenas de Pauli). Ambos tipos de optimizadores sufren mínimos locales y barren plateaus.
- **Ejemplo en hardware** (`ibm_torino`, 2 qubits): H = 0,3980 YZ − 0,3980 ZI − 0,0113 ZZ + 0,1810 XX con energía fundamental −0,7029; `efficient_su2` con (h, rz, y), entrelazamiento circular, reps=1 (4 parámetros); COBYLA con 10 000 disparos y `maxiter` 50; terminó con 39 evaluaciones en **−0,533** (QPU 13 min 20 s), lejos del objetivo; no lo comenta.
- **Fortalezas y debilidades:** compatible con hardware actual, circuitos poco profundos, versatilidad; frente a heurístico, muchos parámetros, mucha medición, ruido, barren plateaus.
- **Relaciones con otros métodos:** ADAPT-VQE (ansatz adaptativo), **QPE** (precisión ε con profundidad O(1/ε) frente a O(1/ε²) muestras de VQE; exige tolerancia a fallos), Krylov (KQD, vía Trotterización), SQD (muestrear, proyectar, diagonalizar), SKQD (Krylov + SQD) y QSCI. Sin cifras comparativas.

## Qué NO aparece
Un resultado numérico que compare métodos; ADAPT-VQE o QSCI en código; el número de iteraciones real frente al tamaño; la explicación del −0,533 de hardware.

## Verificación por simulación
`../elementos/33_vqe_diagonalizacion.py` (Qiskit 2.6.2, exacto y con ruido de disparo simulado):
- **Respaldado:** H₂ de 4 qubits: matriz 16 × 16 y energía fundamental −1,1459778448 (igual que la página); la de 2 qubits con YZ: −0,702930 (igual; `IZ` en lugar de `YZ` daría −0,805, así que `YZ` no es errata); `efficient_su2(2, h/rz/y, circular, reps=1)` tiene 4 parámetros y alcanza −0,702793 (brecha 1,4e-4 con 30 inicios); el principio variacional se cumple con 100 000 estados al azar (el menor ⟨H⟩ es −0,713 frente a E₀ = −1,146).
- **Agrupación:** el Hamiltoniano de 4 qubits necesita **5 grupos** qubit a qubit (tamaños 2, 1, 1, 1, 10) pero solo **2** si se admite conmutación general (con circuitos de medición más profundos); en el ejercicio de la página (10 cadenas de Pauli), el mínimo con conmutación qubit a qubit es **5** grupos, por búsqueda exhaustiva (no abrí la respuesta de la página).
- **Un error de la página:** «un problema similar con 4 qubits y 3 repeticiones de `efficient_su2` da 16 parámetros». Para 4 qubits son **32**; los 16 corresponden a 2 qubits.
- **Escalado en disparos:** error × √M es constante (0,811) de M = 10² a 10⁵, o sea M ∝ 1/ε², como dice la página para VQE; el O(1/ε) de QPE no se simuló.
- **El resultado de hardware (−0,533) no se debe al ruido de disparo:** con 10 000 disparos simulados, COBYLA con 50 iteraciones termina con energía exacta −0,7023 de media (mejor −0,7028, peor −0,6995, 20 inicios). El resto del error en hardware será ruido del dispositivo y poca convergencia; la página no lo analiza.
- **No verificado:** nada en hardware, las afirmaciones sobre ADAPT-VQE, QPE, KQD, SQD y QSCI, ni cuánto cuesta realmente el flujo clásico frente al cuántico.
