---
tipo: entidad
modulo: [M3]
tags: [cuantica, curso, ibm-quantum-learning, correccion-de-errores, ruido, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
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
| 2. The stabilizer formalism (Pauli, observables, repetición revisada, códigos estabilizadores) | **leída 2026-11-11** |
| 3. Quantum code constructions (CSS, código tórico, otras familias) | pendiente |
| 4. Fault-tolerant quantum computing (incluye el teorema del umbral) | pendiente |

La lectura la hizo un subagente (resumen parafraseado, páginas completas; los circuitos son imágenes que no vio). Las URL de las lecciones 2 a 4 salen de la tabla de contenidos de la portada.

## Lección 1 — qué dice (paráfrasis)

- Código de repetición clásico de 3 bits: error tras decodificar 3p² − 2p³, mejor que no codificar solo si p < 1/2.
- Versión cuántica α|000⟩+β|111⟩ (no es clonación); el **síndrome** de paridad localiza un X sin colapsar el estado. Contra Z el código simple no sirve; con Hadamards detecta Z pero no X.
- **Código de Shor** (9 qubits) = concatenación de ambos; degenerado; corrige X y Z por separado. Con errores Y de probabilidad p por qubit, mejora si p < ≈ 0,0323 (el curso lo califica de poco práctico).
- **Discretización:** corregir X, Z y Y basta para cualquier error de un qubit; un canal arbitrario se escribe con operadores de Kraus que son combinaciones de I, X, Y, Z.

## Lección 2 — qué dice (paráfrasis)

Las Pauli son unitarias y hermíticas y anticonmutan entre sí; las observables de Pauli dan ±1 y se miden sin colapsar con un qubit de control. Un código estabilizador de n qubits con r generadores conmutantes tiene k = n − r qubits lógicos; el síndrome queda fijado por conmutación o anticonmutación con cada generador; la distancia d es el peso mínimo de un operador no detectable y no trivial, y se corrigen errores de peso hasta (d−1)/2. Lista los ocho generadores del código de Shor, el de Steane [[7,1,3]], el de 5 qubits y otros. Cliffords = H, S, CNOT (no universales); Gottesman–Knill. Notas en `cuantica/curso-ibm-qec/leccion-2-stabilizer-formalism.md`.

## Verificación por simulación

El script `cuantica/08_correccion_errores.py` reproduce las cifras de la Lección 1: error de 3 bits 3p²−2p³ y equilibrio 1/2, equilibrio del código de Shor ≈ 0,0323 y la fórmula 1−(1−p)⁹−9p(1−p)⁸, y que dos errores Y cualesquiera hacen fallar el código (0 de 36 pares corregidos). Detalle en [[entidades/proyecto-cuantica]].

La parte 5 del mismo script comprueba la Lección 2: con los generadores del curso, Shor da [[9,1,3]] y el código de 5 qubits [[5,1,3]].

## Qué NO cubre la Lección 1

T1/T2, NISQ, mitigación de errores (ZNE, corrección de lectura), la parametrización de la esfera de Bloch, y la definición de matriz de densidad. Contraste con mis páginas en [[conceptos/mecanica-cuantica-basica]], «Lección 1 de corrección de errores».

## Ver también

[[conceptos/mecanica-cuantica-basica]], [[entidades/curso-ibm-basics-of-quantum-information]], [[entidades/proyecto-cuantica]]
