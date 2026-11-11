---
tipo: entidad
modulo: []
tags: [cuantica, computacion-cuantica, proyecto, qiskit, cirq, pennylane, personal]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-11-11
fuentes: 0
estado: pendiente
---

# Proyecto de computación cuántica (`cuantica/`)

Proyecto nuevo del usuario sobre computación cuántica, en la carpeta `cuantica/` de la raíz del vault. Es un proyecto **personal**, programado en **Qiskit, Cirq y/o PennyLane**. Se versiona en este repo (no está en `.gitignore`).

## Estado

La carpeta se creó el 2026-10-29 y está vacía; todavía no hay fuentes que ingerir. Esta página existe para que el proyecto quede registrado en el wiki y Claude lo reconozca en próximas sesiones. Cuando haya material (código, notas, papers), se ingiere una fuente a la vez como el resto del vault y esta página se amplía: objetivo, alcance, herramientas y resultados.

## Páginas de conceptos asociadas

- [[conceptos/mecanica-cuantica-basica]] (2026-11-11) — qubit, puertas, entrelazamiento, medición; fundamentos sin fuente cruda.
- [[conceptos/programacion-cuantica-circuitos]] (2026-11-11) — modelo de circuito, estado de Bell en Qiskit/Cirq/PennyLane (ejecutado), algoritmos variacionales y parameter-shift.

## Objetivo y alcance (definidos 2026-11-11)

- **Objetivo:** aprender los fundamentos de la computación cuántica con ejercicios graduales. Sin vínculo obligatorio con la tesis.
- **Ejecución:** solo simuladores locales (sin cuentas ni hardware real). Límite práctico ~30 qubits con vector de estado.
- **Frameworks:** Qiskit, Cirq y PennyLane según convenga; la comparación entre ellos es secundaria (ver [[conceptos/programacion-cuantica-circuitos]]).

### Ruta de aprendizaje propuesta (a confirmar con el usuario)

1. Qubit, puertas de un qubit y esfera de Bloch (verificar con vector de estado).
2. Dos qubits: CNOT, estado de Bell, entrelazamiento.
3. Algoritmos pequeños: Deutsch-Jozsa, teleportación, Grover.
4. QFT y estimación de fase; idea de Shor.
5. Variacionales: VQE y QAOA con PennyLane (gradientes).
6. Ruido: simulación con canales de ruido y mitigación básica.

Cada paso sería un script o notebook en `cuantica/` y, al terminarlo, se ingiere como fuente y se enlaza a las páginas de conceptos.

## Avance

- **2026-11-11:** entorno creado en `cuantica/.venv` (ignorado en git; versiones fijadas en `cuantica/requirements.txt`: qiskit 2.6.2, qiskit-aer 0.18.2, cirq-core 1.7.0, pennylane 0.45.1, matplotlib 3.11.2). Paso 1 hecho: `cuantica/01_qubit_bloch.py` verifica con vector de estado exacto las puertas X, H, S, Ry, la fase relativa (|+> vs. |->), la unitariedad (HH = I) y que Rz sobre |0> es fase global. Salida coherente con [[conceptos/mecanica-cuantica-basica]].
- Ejecutar con `cuantica/.venv/Scripts/python cuantica/01_qubit_bloch.py`.
- **2026-11-11, paso 2:** `cuantica/02_bell_entrelazamiento.py` verifica los cuatro estados de Bell (entropía de entrelazamiento 1 bit frente a 0 en el estado producto |+>|+>), las correlaciones de Phi+ (ZZ=+1, XX=+1, YY=−1, ZX=0), la no-señalización (marginales 50/50) y el muestreo (solo 00 y 11, también tras medir en base X). Detalle de endianness: Qiskit etiqueta |q1 q0>; el script reordena a |q0 q1>.
- **2026-11-11, paso 3:** `cuantica/03_algoritmos_pequenos.py`. Deutsch-Jozsa (n=3): P(000)=1 para f constante y 0 para balanceada, con una sola consulta. Teleportación (medición diferida con CX y CZ controladas): fidelidad de Bob 0,5 sin corrección y 1,0 con ella. Grover (n=3, marcado |101>): P(marcado) = 0,125 / 0,781 / 0,945 / 0,330 / 0,012 para k=0..4, idéntico a sin²((2k+1)θ); el óptimo es k=2 y pasarse empeora.
- **2026-11-11, paso 4:** `cuantica/04_qft_fase_shor.py`. QFT implementada a mano: coincide con la matriz DFT (error ≤ 2,3e-15 hasta n=4) con O(n²) puertas. Estimación de fase de P(2πφ): φ=1/4 con t=3 da k=2 con P=1 (fase diádica, exacto); φ=1/3 da picos 0,375 / 0,344 / 0,332 para t=3/5/8 (P≈0,68 en el máximo, error ~2⁻ᵗ). Idea de Shor: los autovalores de U|y>=|7y mod 15> tienen fases 0, 1/4, 1/2, 3/4; las fracciones continuas dan denominadores 4 (orden r=4) o 2 (solo un divisor de r), y gcd(7²±1, 15) = 3 y 5. Solo estructura: no se implementó la aritmética modular reversible.
- **2026-11-11, paso 5:** `cuantica/05_vqe_qaoa_pennylane.py` (PennyLane, simulador exacto). VQE sobre H = −Z0Z1 − 0,5(X0+X1): energía exacta −1,414214; Adam con ansatz RY–CNOT–RY llega a −1,414213 en 150 iteraciones (error 7,7e-8, sin violar el principio variacional) y el gradiente por parameter-shift coincide con backprop (dif. 1,6e-15). QAOA MaxCut en 5 nodos y 6 aristas (óptimo 5 por fuerza bruta): razón de aproximación 0,822 / 0,925 / 0,930 para p=1/2/3 (mejor de 6 arranques), con P(corte óptimo) = 0,415 / 0,707 / 0,719. Con p=3 la mejora es mínima: puede ser un óptimo local o el límite del ansatz; no lo investigué. MaxCut es la forma más simple de QUBO, el puente hacia el control semafórico de SynchroCity (solo hipótesis).
- **2026-11-11, paso 6:** `cuantica/06_ruido_mitigacion.py` (Qiskit Aer, matriz de densidad). Canales de un qubit: el depolarizante λ=0,3 encoge la esfera a 0,7; el de amplitud (T1) lleva |1> hacia |0>; el de fase (T2 puro) reduce x,y a 0,837 y deja z intacto. Decaimiento T1=50 µs: P(1) = exp(−t/T1) coincide con la teoría en 5 tiempos. Con error de 0,02 por CX, la fidelidad con Bell cae de 0,985 (1 CX) a 0,741 (21 CX). Mitigación: ZNE por plegado de CX da <ZZ> = 0,950 sin mitigar y 0,9925 / 0,9997 / 1,0000 con extrapolación lineal / Richardson / exponencial (ideal 1); la corrección de lectura por matriz de calibración baja la fuga a 01+10 de 0,103 a 0,001. Cautela: el ruido simulado es depolarizante puro, que es el mejor caso para ZNE exponencial; en hardware real el ruido no es tan limpio y ZNE amplifica la varianza. La inversión de la matriz de lectura no escala (2ⁿ).

## Pendiente

- Confirmar o ajustar la ruta de aprendizaje y el orden.
- **2026-11-11, paso 7 (opcional):** `cuantica/07_qubo_semaforico.py`, QUBO de coordinación de 8 intersecciones con QAOA frente a clásicos. Resumen y lectura crítica en [[sintesis/qubo-semaforico-qaoa]]: QAOA supera al azar pero el recocido simulado lo supera a él, y la instancia resultó reducible a min-corte (polinomial).
- **2026-11-11, primera fuente externa:** Lección 1 del curso [[entidades/curso-ibm-basics-of-quantum-information]] (IBM Quantum Learning), elegido en lugar de Nielsen & Chuang, que no está en el vault. Respalda los fundamentos de estado, medición, unitariedad y puertas de un qubit; entrelazamiento, Bloch y ruido siguen sin fuente.
- La ruta de seis pasos y el paso 7 están completos. **Curso de IBM leído completo (lecciones 1 a 4, 2026-11-11):** respaldados estado, medición, unitariedad, puertas, entrelazamiento, Bell, CNOT, orden de Qiskit, fase global, no-clonación, teleportación, superdensa y CHSH; el circuito de teleportación de mi script 03 es compatible con el del curso. **Sin respaldo:** esfera de Bloch, hermiticidad de las Pauli, universalidad de {H,T,CNOT}, traza parcial y todo el ruido. **Segundo curso:** Lección 1 de [[entidades/curso-ibm-foundations-quantum-error-correction]] leída (repetición, Shor, discretización de errores); no cubre T1/T2, NISQ ni mitigación; lecciones 2 a 4 pendientes. 
- **2026-11-11, paso 8:** `cuantica/08_correccion_errores.py`. Código de repetición de 3 qubits con circuito de síndrome real (X en q0, q1, q2 dan síndromes 01, 11, 10 y fidelidad 1; Z no se detecta: fidelidad 0,2057 con la entrada usada); código de fase (corrige Z, no X); código de Shor de 9 qubits: |0_L> coincide con (|000>+|111>)^⊗3/(2√2), los 27 errores de un qubit se corrigen, 0 de 36 pares de errores Y se corrigen, dos Z en el mismo bloque no fallan (degenerado) y dos X en el mismo bloque sí. Punto de equilibrio por enumeración exacta: 3 qubits con errores X → 0,5000 y p<0,5 coincide con 3p²−2p³; Shor con errores Y → **0,0323**, idéntico a la fórmula del curso en cada p probado. Cautela: los códigos de 9 qubits usan un decodificador ideal (síndrome por valores esperados de estabilizadores, no por circuitos de ancillas), y no hay ruido de puertas. Primer error mío del script: la tabla de correcciones elegía Y en lugar de Z en el código de fase por compartir síndrome; se acotó el tipo de error por código. **Lección 2 del curso de corrección de errores leída** (estabilizadores): respalda la hermiticidad de las Pauli y los generadores de Shor de mi script; la parte 5 del script 08 comprueba por fuerza bruta [[9,1,3]] (Shor) y [[5,1,3]] (código de 5 qubits). **Lección 3 también leída** (CSS, código toroidal, superficie, color). `cuantica/09_css_toricos.py` (paso 9) la comprueba por fuerza bruta sobre GF(2): Shor [[9,1,3]] y Steane [[7,1,3]] son CSS, el código de 5 qubits [[5,1,3]] no lo es, y el toroidal da [[8,2,2]] (L=2) y [[18,2,3]] (L=3) con 2L²−2 generadores independientes, como dice el curso; sin decodificador (el umbral ≈10 % del curso no se verificó). **Lección 4 también leída: curso de corrección de errores completo.** `cuantica/10_tolerancia_fallos.py` (paso 10) comprueba: propagación de Pauli en CNOT; H, S† y CNOT transversales del código de Steane son lógicos y T^⊗7 no; T por teleportación con T|+> (fidelidad 1 en ambos resultados); y la concatenación del código de Shor en el modelo de capacidad de código (con p₀ = 0,02 el error cae a 9,2e-8 en 5 niveles; con 0,04 crece; en 0,0323 se queda); la cota del curso (Cp)^(2^k−1)p con C = 36 se cumple. No es el teorema del umbral (puertas y síndrome perfectos). **Quedaban sin respaldo** en los dos cursos: universalidad de {H,T,CNOT}, Bloch, T1/T2, NISQ, mitigación y traza parcial; se buscaron fuentes el 2026-11-11 (ver [[entidades/fuentes-nisq-ruido-y-matrices-de-densidad]]): Bloch, matriz de densidad, traza parcial, NISQ y mitigación quedan respaldados (con cobertura parcial de las fuentes); siguen sin fuente T1/T2, universalidad de {H,T,CNOT}, entropía de entrelazamiento y los canales de Kraus. **Paso 11 (2026-11-11):** `cuantica/11_canales_kraus.py` comprueba la lección «Quantum channels» del curso de IBM (Kraus, Choi, Stinespring, transposición no CP, canales parciales); notas en `cuantica/curso-ibm-general/`. **Paso 12:** `cuantica/12_relajacion_t1_t2.py` comprueba T1/T2 contra Krantz et al. 2019 y los Kraus de la doc de Qiskit Aer (y resuelve que `excited_state_population` es la población de |1>). **Paso 13:** `cuantica/13_universalidad.py` comprueba la universalidad aproximada de {H,T,CNOT} (Boykin 1999; Dawson y Nielsen 2005): rotación irracional con cos(λπ) = cos²(π/8), Clifford finito (24) frente a {H,T} que no cierra, error de aproximación que baja con la longitud. **Paso 14:** `cuantica/14_entropia_entrelazamiento.py` comprueba la entropía de entrelazamiento contra Plenio y Virmani 2007 (S(A) = S(B) en puros, log₂ d en el maximalmente entrelazado, 0 en producto, Schmidt, y el contraejemplo de la mezcla clásica). Queda sin fuente a = 1 − e^(−t/T1) (derivación propia) y el amortiguamiento de amplitud/bit-flip en el curso de canales de IBM. Siguen siendo derivación propia, sin fuente, el plegado CX → CX CX CX y el ajuste exponencial «exacto» del paso 6 (ver la ficha de fuentes); las páginas de concepto se repasaron línea por línea el 2026-11-11 (bloque «Repaso final»). **Paso 15:** `cuantica/15_mediciones_povm.py` comprueba la lección «General measurements» del curso de IBM (POVM, Naimark, Helstrom, medición tetraédrica, tomografía); notas en `cuantica/curso-ibm-general/leccion-3-general-measurements.md`. **Paso 16:** `cuantica/16_purificacion_fidelidad.py` comprueba la lección «Purifications and fidelity» (purificación, Schmidt, fidelidad sin cuadrado, Fuchs–van de Graaf, Uhlmann); notas en `cuantica/curso-ibm-general/leccion-4-purifications-and-fidelity.md`. Siguiente tramo posible: decodificador de emparejamiento para el toroidal, o los otros dos cursos de la serie (algoritmos, formulación general de la información cuántica, que trata matrices de densidad).
- Si más adelante se quiere conectar con automatización + IA (M3/M4/M7) o SynchroCity (QUBO/QAOA del control semafórico), se añade como etapa final; hoy es solo una opción.

## Nota sobre versionado

El código y las notas de `cuantica/` se versionan en este repositorio. Ignorar siempre los entornos virtuales (`.venv/`), cachés y resultados pesados (ya cubiertos por `.gitignore`).
