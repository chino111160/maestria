---
tipo: entidad
modulo: [M3]
tags: [cuantica, curso, ibm-quantum-learning, correccion-de-errores, ruido, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Curso «Foundations of Quantum Error Correction» (IBM Quantum Learning)

Cuarto curso de la serie «Understanding quantum information and computation». Segunda fuente web del proyecto [[entidades/proyecto-cuantica]], después de [[entidades/curso-ibm-basics-of-quantum-information]]. Se eligió porque trata el ruido, que seguía sin respaldo en [[conceptos/mecanica-cuantica-basica]] (sección 6). Notas por lección en [`cuantica/curso-ibm-qec/`](../../cuantica/curso-ibm-qec/README.md).

- Base: <https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction>
- Autoría: sin autor en la portada; John Watrous como presentador del vídeo de la Lección 1.
- Examen en IBM Training con insignia; no realizado.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Correcting quantum errors (repetición, Shor de 9 qubits, discretización de errores) | **leída 2026-11-11** |
| 2. The stabilizer formalism (Pauli, observables, repetición revisada, códigos estabilizadores) | **leída 2026-11-11; releída directa 2026-11-22** |
| 3. Quantum code constructions (CSS, código toroidal, superficie, color, gross) | **leída 2026-11-11; releída directa 2026-11-22** |
| 4. Fault-tolerant quantum computing (propagación de errores, puertas transversales, estados mágicos, teorema del umbral) | **leída 2026-11-11; releída directa 2026-11-22** |

La lectura la hizo un subagente (resumen parafraseado, páginas completas; los circuitos son imágenes que no vio). Las URL de las lecciones 2 a 4 salen de la tabla de contenidos de la portada.

## Lección 1 — qué dice (paráfrasis)

- Código de repetición clásico de 3 bits: error tras decodificar 3p² − 2p³, mejor que no codificar solo si p < 1/2.
- Versión cuántica α|000⟩+β|111⟩ (no es clonación); el **síndrome** de paridad localiza un X sin colapsar el estado. Contra Z el código simple no sirve; con Hadamards detecta Z pero no X.
- **Código de Shor** (9 qubits) = concatenación de ambos; degenerado; corrige X y Z por separado. Con errores Y de probabilidad p por qubit, mejora si p < ≈ 0,0323 (el curso lo califica de poco práctico).
- **Discretización:** corregir X, Z y Y basta para cualquier error de un qubit; un canal arbitrario se escribe con operadores de Kraus que son combinaciones de I, X, Y, Z.

## Lección 2 — qué dice (paráfrasis)

Las Pauli son unitarias y hermíticas y anticonmutan entre sí; las observables de Pauli dan ±1 y se miden sin colapsar con un qubit de control. Un código estabilizador de n qubits con r generadores conmutantes tiene k = n − r qubits lógicos; el síndrome queda fijado por conmutación o anticonmutación con cada generador; la distancia d es el peso mínimo de un operador no detectable y no trivial, y se corrigen errores de peso hasta (d−1)/2. Lista los ocho generadores del código de Shor, el de Steane `[[7,1,3]]`, el de 5 qubits y otros. Cliffords = H, S, CNOT (no universales); Gottesman–Knill. Notas en `cuantica/curso-ibm-qec/leccion-2-stabilizer-formalism.md`.

## Lección 3 — qué dice (paráfrasis)

Un código CSS es un estabilizador con generadores solo-X y solo-Z (Steane: 3+3 de peso 4; Shor: seis ZZ y dos X de peso 6); corrige min(j,k) errores porque corrige X y Z por separado. El código toroidal de Kitaev tiene 2L² qubits en las aristas de un toro L×L, generadores de peso 4 por vértice (X) y por cara (Z), 2L² − 2 independientes, parámetros `[[2L², 2, L]]`, operadores lógicos como lazos que rodean el toro, y se decodifica por emparejamiento de peso mínimo con un umbral cercano al 10 %. Superficie plana (1 qubit), superficie rotada, códigos de color (p. ej. `[[19,1,5]]`) y el «código gross» `[[144,12,12]]`. Notas en `cuantica/curso-ibm-qec/leccion-3-quantum-code-constructions.md`.

## Lección 4 — qué dice (paráfrasis)

Modelo de ruido estocástico independiente (línea base; los dispositivos reales tienen correlaciones); «gadgets»; los qubits lógicos nunca se decodifican durante el cálculo. Un CNOT propaga errores (X del control al objetivo, Z al revés). Puertas **transversales**: CNOT entre bloques en cualquier CSS; el código de Steane (y los de color) admite todos los Clifford de forma transversal, con S lógica = S† transversal; T no es transversal en Steane. **Teorema de Eastin–Knill:** con distancia ≥ 2 las puertas transversales no son universales. **T por teleportación de puerta** con el estado mágico T|+> (S de corrección si el resultado es 1) y **destilación** de estados mágicos. Extracción de síndrome tolerante: Shor (estado gato), Steane (solo CSS), Knill (teleportación). **Teorema del umbral:** por debajo de un p_th fijo, un circuito de tamaño N se simula con O(N log^c N) puertas ruidosas; error lógico ≤ C p², p_th = 1/C; concatenar k niveles da (Cp)^(2^k−1) p. Umbral «minúsculo» para Steane con destilación; ≈ 0,1 % a 1 % para códigos de superficie. Sin NISQ, sin mitigación, sin Qiskit. Notas en `cuantica/curso-ibm-qec/leccion-4-fault-tolerant-quantum-computing.md`.

## Verificación por simulación

El script `cuantica/elementos/08_correccion_errores.py` reproduce las cifras de la Lección 1: error de 3 bits 3p²−2p³ y equilibrio 1/2, equilibrio del código de Shor ≈ 0,0323 y la fórmula 1−(1−p)⁹−9p(1−p)⁸, y que dos errores Y cualesquiera hacen fallar el código (0 de 36 pares corregidos). Detalle en [[entidades/proyecto-cuantica]].

El script `cuantica/elementos/09_css_toricos.py` comprueba la Lección 3 por fuerza bruta: Shor y Steane son CSS, el código de 5 qubits **no**, y el toroidal da `[[8,2,2]]` y `[[18,2,3]]` con 2L² − 2 generadores independientes; el decodificador y el umbral del 10 % no se verificaron. El script `cuantica/elementos/10_tolerancia_fallos.py` comprueba la Lección 4: la propagación en CNOT, las puertas transversales de Steane (H, S† como S lógica, CNOT entre bloques; T^⊗7 no es T lógica), la T por teleportación con T|+> (fidelidad 1 en ambos resultados) y la concatenación en el modelo de capacidad de código (puertas perfectas; no es el teorema del umbral). La parte 5 del script 08 comprueba la Lección 2: con los generadores del curso, Shor da `[[9,1,3]]` y el código de 5 qubits `[[5,1,3]]`.

**Relectura directa de la lección 2 (2026-11-22).** `cuantica/elementos/45_formalismo_estabilizador.py` respalda todo lo calculable: conmutación por paridad, observables ±1 de rango 2^(n−1), medida con un control, dimensión 2^(n−r) y proyector como promedio del estabilizador (repetición, 5 qubits, Steane, `[[4,2,2]]`), condición −I, 21 síndromes distintos del Steane, distancia 3, Clifford que conjuga Paulis en Paulis, 4^n/2^r Paulis por síndrome y codificador del Steane con 3 H y 9 CNOT. Matiz: la regla de peso mínimo falla en 147 de 189 errores de peso 2 (d = 3). Sin errores de la página.

**Relectura directa de la lección 3 (2026-11-22).** `cuantica/elementos/46_codigos_css_y_toricos.py` respalda el Hamming `[7,4,3]` y su dual, la compatibilidad CSS y el espacio de código como superposición de u ⊕ D_X, la corrección del Steane contra los 21 errores de un qubit, el toroidal (rango 2L² − 2, k = 2, distancia L = 3 y 4), el criterio de lazos por líneas (1200/1200) y el rotado (9 y 25 qubits, k = 1). Matiz: simulando emparejamiento de peso mínimo para bit-flip las curvas se cruzan en p ≈ 0,10; ese es el umbral solo de X, no el de errores de Pauli con X, Y, Z equiprobables (≈ 0,15 por cuenta, no simulado). Sin errores de la página; no verificado el `[[19,1,5]]` de color.

**Relectura directa de la lección 4 (2026-11-22).** `cuantica/elementos/47_tolerancia_a_fallos.py` respalda la propagación en CNOT, los Paulis transversales del Shor (peso mínimo 3), los Clifford transversales del Steane (H, S† como S lógica, CNOT entre bloques; T^⊗7 no), la T por teleportación con T|+⟩ y la S con S|+⟩, el destilador de 5 qubits (error de salida ≈ 5 ε², aceptación 1/6), la extracción de síndrome de Shor (un fallo toca a lo sumo un dato) y la concatenación (Cp)^(2^k − 1) p. Matices: el destilador de 5 qubits que cita la página destila el estado T-type, no T|+⟩ (para este se usa el de 15 qubits); en la extracción de Steane el ancilla debe ser |+_L⟩ (con |0_L⟩ se revela el estado lógico). Sin errores de la página.

**Curso completo.** Las cuatro lecciones y la página del examen (20 preguntas, 16 aciertos, insignia en Credly; no realizado) están leídas.

## Qué NO cubre la Lección 1

T1/T2, NISQ, mitigación de errores (ZNE, corrección de lectura), la parametrización de la esfera de Bloch, y la definición de matriz de densidad. Contraste con mis páginas en [[conceptos/mecanica-cuantica-basica]], «Lección 1 de corrección de errores».

## Ver también

[[conceptos/mecanica-cuantica-basica]], [[entidades/curso-ibm-basics-of-quantum-information]], [[entidades/proyecto-cuantica]]
