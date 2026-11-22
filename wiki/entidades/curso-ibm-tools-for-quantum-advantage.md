---
tipo: entidad
modulo: [M4, M6]
tags: [cuantica, curso, ibm-quantum-learning, ruido, mitigacion, correccion-de-errores, fuente-web]
fecha_creacion: 2026-11-11
fecha_actualizacion: 2026-11-11
fuentes: 1
estado: activo
---

# Curso «Tools for quantum advantage» (IBM Quantum Learning)

Curso sobre las herramientas para obtener resultados útiles con ordenadores cuánticos con ruido: supresión, mitigación, detección y corrección de errores. Cada método se explica y se practica en Qiskit; el curso discute en qué escenarios sirve cada uno y cuáles se pueden usar juntos o chocan. Complementa a [[entidades/curso-ibm-foundations-quantum-error-correction]] (teoría de corrección de errores) y a [[entidades/curso-ibm-variational-algorithm-design]] (donde la mitigación aparece de pasada).

- Base: <https://quantum.cloud.ibm.com/learning/courses/tools-for-quantum-advantage>
- Instructor, prerrequisitos y versión de Qiskit: no aparecen en la portada.
- Notas por lección: `cuantica/curso-ibm-ventaja/`.
- Examen: según la portada, el examen y la insignia están en desarrollo y las lecciones se publican por etapas; no lo realizo.

## Estado de ingestión

| Lección | Estado |
|---|---|
| 1. Introduction | **leída 2026-11-22** |
| 2. Noise and errors | pendiente |
| 3. Error suppression | pendiente |
| 4. Error mitigation | pendiente |
| 5. Error correction I | pendiente |
| 6. Error correction II | pendiente |
| 7. Modern workflows | pendiente |
| Examen | portada leída 2026-11-11; no realizado |

Lectura con el navegador integrado (texto completo de la página). ## Lección 1 — qué dice (paráfrasis)

Define la ventaja cuántica (salida verificable y separación cuántica en eficiencia, coste o precisión) y presenta cuatro familias de herramientas en un continuo hacia la tolerancia a fallos: supresión, mitigación, detección y corrección; con fronteras difusas (detección con descarte de disparos; el twirling de Pauli como «adaptación del ruido»). Dice que las técnicas se pueden combinar. Es conceptual, sin código ni cifras. Notas en `cuantica/curso-ibm-ventaja/leccion-1-introduction.md`.

## Verificación por simulación

`cuantica/elementos/38_twirling_ruido.py` (lección 1; un qubit, NumPy): solo la afirmación sobre el twirling es comprobable y **se respalda** — tras el twirling la matriz chi de un error coherente queda diagonal (probabilidades 0,99/0,01), con la misma fidelidad de proceso; la infidelidad crece como n² sin twirling (0,71 con n = 20) y casi linealmente con él (0,048). **Matiz:** el twirling no mejora el canal, solo cambia cómo se acumula; en el amortiguamiento de amplitud pierde el sesgo hacia |0⟩ (0,8 → 0,9). No verificable: la definición de ventaja, el continuo de técnicas y la combinación entre ellas.

## Qué NO cubre lo leído

Lecciones 2 a 7 y el examen; cifras de tasas de error, costes de muestreo y criterios para escoger entre técnicas.
