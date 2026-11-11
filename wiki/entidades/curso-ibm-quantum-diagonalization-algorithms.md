---
tipo: entidad
modulo: [M4, M3]
tags: [cuantica, curso, ibm-quantum-learning, diagonalizacion, vqe, krylov, sqd, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Quantum diagonalization algorithms» (IBM Quantum Learning)

Curso sobre diagonalización de matrices con computación cuántica: parte de métodos clásicos que motivan los cuánticos, sigue con la implementación en ordenadores reales y discute qué factores determinan el escalado clásico frente al cuántico. Continúa a [[entidades/curso-ibm-variational-algorithm-design]] (el VQE de aquí es el mismo patrón) y se relaciona con [[conceptos/fundamentos-de-optimizacion]].

- Base: <https://quantum.cloud.ibm.com/learning/courses/quantum-diagonalization-algorithms>
- Público declarado: gente con algo de experiencia en computación cuántica; instructor y versión de Qiskit no aparecen en la portada. Prerrequisitos: guía «Get started» y «Basics of Quantum Information» (John Watrous).
- Notas por lección: `cuantica/curso-ibm-diagonalizacion/`.
- Examen en IBM Training con insignia por Credly (se comparten nombre, correo e insignia); no realizado.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Introduction | **leída 2026-11-11** |
| 2. Variational quantum eigensolver | pendiente |
| 3. Quantum Krylov methods | pendiente |
| 4. Sample-based quantum diagonalization | pendiente |
| 5. Implementing SQD | pendiente |
| 6. Sample-based Krylov quantum diagonalization | pendiente |
| Examen | pendiente |

Lectura con el navegador integrado (texto completo de la página).

## Lección 1 — qué dice (paráfrasis)

Muchos problemas son diagonalizaciones de matrices que superan a los métodos exactos clásicos. Dos usos del ordenador cuántico: **VQE** (valores esperados en cuántico, optimización en clásico) y **SQD** (mediciones que identifican subespacios; la diagonalización de la proyección es clásica). El curso promete discutir qué determina el escalado clásico frente al cuántico. Examen: 20 preguntas, mínimo **70 %** (la página de VAD pedía 80 %). Sin código, cifras ni referencias; todo el potencial es afirmación. Notas en `cuantica/curso-ibm-diagonalizacion/leccion-1-introduction.md`.

## Verificación por simulación

`cuantica/elementos/32_sqd_juguete.py` (lección 1): **ilustración propia, no verificación**. En un Ising de 10 qubits, proyectar H sobre los bitstrings muestreados del fundamental exacto es variacional y mejora con más bitstrings, pero depende de lo concentrado que esté el estado: con g = 0,3 bastan 26 bitstrings (error 2e-2); con g = 2 hacen falta 1 005 de 1 024 para error 0,11.

## Qué NO cubre lo leído

Lecciones 2 a 6 y examen; escalado, ventaja y hardware.
