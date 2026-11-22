# Curso IBM «Tools for quantum advantage» — mis notas por lección

Portada: <https://quantum.cloud.ibm.com/learning/courses/tools-for-quantum-advantage>. Ficha en el wiki: [curso-ibm-tools-for-quantum-advantage](../../wiki/entidades/curso-ibm-tools-for-quantum-advantage.md). Según su portada: explora las herramientas para el camino hacia la ventaja cuántica (supresión, mitigación, detección y corrección de errores); cada método se explica en teoría y se practica con Qiskit; discute en qué escenarios sirve cada uno y cuáles se pueden combinar o entran en conflicto. Instructor, prerrequisitos y versión de Qiskit no aparecen en la portada.

| Lección | Página (slug) | Notas | Estado |
|---|---|---|---|
| 1. Introduction | `introduction` | [leccion-1-introduction.md](leccion-1-introduction.md) | leída 2026-11-22 |
| 2. Noise and errors | `noise-and-errors` | [leccion-2-noise-and-errors.md](leccion-2-noise-and-errors.md) | leída 2026-11-22 |
| 3. Error suppression | `error-suppression` | [leccion-3-error-suppression.md](leccion-3-error-suppression.md) | leída 2026-11-22 |
| 4. Error mitigation | `error-mitigation` | [leccion-4-error-mitigation.md](leccion-4-error-mitigation.md) | leída 2026-11-22 |
| 5. Error correction I | `error-correction-i` | [leccion-5-error-correction-i.md](leccion-5-error-correction-i.md) | leída 2026-11-22 |
| 6. Error correction II | `error-correction-ii` | [leccion-6-error-correction-ii.md](leccion-6-error-correction-ii.md) | leída 2026-11-22 |
| 7. Modern workflows | `modern-workflows` | [leccion-7-modern-workflows.md](leccion-7-modern-workflows.md) | leída 2026-11-22 |
| Examen | `exam` | — | según la portada, el examen y la insignia siguen en desarrollo y las lecciones se publican por etapas; no lo realizo |

Las páginas las leo con el navegador integrado (texto completo, no resumen) y verifico cada afirmación con scripts en [`../elementos/`](../elementos/) (a partir del 38): [`../elementos/38_twirling_ruido.py`](../elementos/38_twirling_ruido.py) (lección 1) y [`../elementos/39_ruido_y_errores.py`](../elementos/39_ruido_y_errores.py) (lección 2) y [`../elementos/40_supresion_de_errores.py`](../elementos/40_supresion_de_errores.py) (lección 3) y [`../elementos/41_mitigacion_de_errores.py`](../elementos/41_mitigacion_de_errores.py) (lección 4) y [`../elementos/42_deteccion_de_errores.py`](../elementos/42_deteccion_de_errores.py) (lección 5) y [`../elementos/43_correccion_de_errores_y_qldpc.py`](../elementos/43_correccion_de_errores_y_qldpc.py) (lección 6) y [`../elementos/44_flujos_modernos.py`](../elementos/44_flujos_modernos.py) (lección 7). Enlaza con [`../curso-ibm-qec/`](../curso-ibm-qec/) (corrección de errores) y [`../curso-ibm-vad/`](../curso-ibm-vad/README.md) (mitigación en VQE).
