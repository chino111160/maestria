# Curso IBM «Quantum diagonalization algorithms» — mis notas por lección

Portada: <https://quantum.cloud.ibm.com/learning/courses/quantum-diagonalization-algorithms>. Ficha en el wiki: [curso-ibm-quantum-diagonalization-algorithms](../../wiki/entidades/curso-ibm-quantum-diagonalization-algorithms.md). Público: gente con algo de experiencia en computación cuántica que quiere usarla para diagonalizar matrices; incluye métodos clásicos de contexto, implementaciones en ordenadores reales y mucha discusión sobre qué determina el escalado clásico frente al cuántico. Instructor y versión de Qiskit: no aparecen en la portada.

| Lección | Página (slug) | Notas | Estado |
|---|---|---|---|
| 1. Introduction | `introduction` | [leccion-1-introduction.md](leccion-1-introduction.md) | leída 2026-11-11 |
| 2. Variational quantum eigensolver | `vqe` | [leccion-2-vqe.md](leccion-2-vqe.md) | leída 2026-11-11 |
| 3. Quantum Krylov methods | `krylov` | [leccion-3-krylov.md](leccion-3-krylov.md) | leída 2026-11-11 |
| 4. Sample-based quantum diagonalization | `sqd-overview` | [leccion-4-sqd-overview.md](leccion-4-sqd-overview.md) | leída 2026-11-11 |
| 5. Implementing SQD | `sqd-implementation` | [leccion-5-sqd-implementation.md](leccion-5-sqd-implementation.md) | leída 2026-11-11 |
| 6. Sample-based Krylov quantum diagonalization | `skqd` | [leccion-6-skqd.md](leccion-6-skqd.md) | leída 2026-11-11 |
| Examen | `exam` | — | página leída 2026-11-11 (20 preguntas, 16 para aprobar, dos intentos); no realizado; insignia por Credly (se comparten nombre, correo e insignia) |

Las páginas las leo con el navegador integrado (texto completo, no resumen). Prerrequisitos que recomienda: el entorno local según la guía «Get started» y el curso «Basics of Quantum Information» de John Watrous. Verificación: [`../elementos/32_sqd_juguete.py`](../elementos/32_sqd_juguete.py) (lección 1, ilustración propia) y [`../elementos/33_vqe_diagonalizacion.py`](../elementos/33_vqe_diagonalizacion.py) (lección 2) y [`../elementos/34_krylov_cuantico.py`](../elementos/34_krylov_cuantico.py) (lección 3) y [`../elementos/35_sqd_vision_general.py`](../elementos/35_sqd_vision_general.py) (lección 4) y [`../elementos/36_sqd_implementacion.py`](../elementos/36_sqd_implementacion.py) (lección 5) y [`../elementos/37_skqd.py`](../elementos/37_skqd.py) (lección 6). Enlaza con [`../curso-ibm-vad/`](../curso-ibm-vad/README.md) (VQE como algoritmo variacional).
