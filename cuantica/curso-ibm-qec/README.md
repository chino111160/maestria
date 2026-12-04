# Curso IBM Quantum Learning — «Foundations of Quantum Error Correction»

Notas propias (paráfrasis, no copia del texto) del cuarto curso de la serie «Understanding quantum information and computation». Segundo curso de la serie que se ingiere; el primero está en [`../curso-ibm/`](../curso-ibm/README.md).

- Curso: <https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction>
- Autoría: la portada no nombra autor; John Watrous aparece como presentador del vídeo de la Lección 1.
- Requisitos: no hay sección explícita; la portada remite a los tres cursos previos de la serie (Basics of quantum information, Fundamentals of quantum algorithms, General formulation of quantum information).
- Examen: en IBM Training, con insignia en Credly (no realizado).

## Estado

| Lección | Páginas | Notas | Estado |
|---|---|---|---|
| 1. Correcting quantum errors | introduction, repetition-codes, shor-code, discretization-of-errors | [leccion-1-correcting-quantum-errors.md](leccion-1-correcting-quantum-errors.md) | leída 2026-11-11 |
| 2. The stabilizer formalism | introduction, pauli-operations-and-observables, repetition-code-revisited, stabilizer-codes | [leccion-2-stabilizer-formalism.md](leccion-2-stabilizer-formalism.md) | leída 2026-11-11; releída directa 2026-11-22 |
| 3. Quantum code constructions | introduction, css-codes, toric-code, other-code-families | [leccion-3-quantum-code-constructions.md](leccion-3-quantum-code-constructions.md) | leída 2026-11-11; releída directa 2026-11-22 |
| 4. Fault-tolerant quantum computing | introduction, approach-to-fault-tolerance, controlling-error-propagation, threshold-theorem | [leccion-4-fault-tolerant-quantum-computing.md](leccion-4-fault-tolerant-quantum-computing.md) | leída 2026-11-11; releída directa 2026-11-22 |

URL base de cada lección: `https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction/<carpeta>/<página>` con carpetas `correcting-quantum-errors`, `stabilizer-formalism`, `quantum-code-constructions` y `fault-tolerant-quantum-computing`. Se leyeron las cuatro lecciones y la página del examen (20 preguntas, 16 aciertos para la insignia; no realizado).

## Límites

Las páginas las leyó un subagente que devolvió un resumen parafraseado; no las vi directamente. Los circuitos de este curso son imágenes SVG que el subagente no pudo ver (solo el texto alternativo). La Lección 1 **no tiene código de Qiskit**.

Verificación por simulación: cifras de las lecciones 1 y 2 en [`../08_correccion_errores.py`](../elementos/08_correccion_errores.py), de la Lección 2 (relectura directa) en [`../elementos/45_formalismo_estabilizador.py`](../elementos/45_formalismo_estabilizador.py), de la Lección 3 en [`../09_css_toricos.py`](../elementos/09_css_toricos.py) y, en la relectura directa, [`../elementos/46_codigos_css_y_toricos.py`](../elementos/46_codigos_css_y_toricos.py) y de la Lección 4 en [`../10_tolerancia_fallos.py`](../elementos/10_tolerancia_fallos.py) y, en la relectura directa, [`../elementos/47_tolerancia_a_fallos.py`](../elementos/47_tolerancia_a_fallos.py).

Ficha en el wiki: [`wiki/entidades/curso-ibm-foundations-quantum-error-correction.md`](../../wiki/entidades/curso-ibm-foundations-quantum-error-correction.md).
