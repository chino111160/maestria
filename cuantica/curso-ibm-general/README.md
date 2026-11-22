# Curso IBM Quantum Learning «General formulation of quantum information»

URL: `https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information` (tercer curso de la serie, tras *Basics of quantum information* y *Fundamentals of quantum algorithms*). Cuatro lecciones y examen. Ficha en el wiki: [`wiki/entidades/fuentes-nisq-ruido-y-matrices-de-densidad.md`](../../wiki/entidades/fuentes-nisq-ruido-y-matrices-de-densidad.md) (sección 3 y adendas).

## Estado

El 2026-11-11 las lecciones 2 a 4 se ingirieron por un subagente con un extractor de modelo pequeño (las fórmulas llegaron transcritas, no en LaTeX) y la lección 1 a partir de cuatro de sus cinco páginas. Desde el 2026-11-22 se relee cada lección directamente, una a una, con el navegador integrado (el LaTeX original se puede leer en las etiquetas `annotation` de cada fórmula).

| Lección | Páginas | Nota | Estado |
|---|---|---|---|
| 1. Density matrices | introduction, density-matrix-basics, convex-combinations, bloch-sphere, multiple-systems | [leccion-1-density-matrices.md](leccion-1-density-matrices.md) | releída directa 2026-11-22 |
| 2. Quantum channels | introduction, quantum-channel-basics, representations-of-channels, representation-equivalence | [leccion-2-quantum-channels.md](leccion-2-quantum-channels.md) | leída 2026-11-11 (subagente); releída directa 2026-11-22 |
| 3. General measurements | introduction, formulations-of-measurements, naimark-theorem, discrimination-and-tomography | [leccion-3-general-measurements.md](leccion-3-general-measurements.md) | leída 2026-11-11 (subagente); releída directa 2026-11-22 |
| 4. Purifications and fidelity | introduction, purifications, fidelity | [leccion-4-purifications-and-fidelity.md](leccion-4-purifications-and-fidelity.md) | leída 2026-11-11 (subagente); releída directa 2026-11-22 |

El examen no se realiza (nunca).

## Verificación por simulación

Lección 1 (relectura directa): [`../elementos/48_matrices_de_densidad.py`](../elementos/48_matrices_de_densidad.py). Lección 2 (relectura directa): [`../elementos/49_canales_cuanticos.py`](../elementos/49_canales_cuanticos.py). Lección 3 (relectura directa): [`../elementos/50_mediciones_generales.py`](../elementos/50_mediciones_generales.py). Lección 4 (relectura directa): [`../elementos/51_purificaciones_y_fidelidad.py`](../elementos/51_purificaciones_y_fidelidad.py). Primera lectura: [`../elementos/11_canales_kraus.py`](../elementos/11_canales_kraus.py), [`../elementos/15_mediciones_povm.py`](../elementos/15_mediciones_povm.py) y [`../elementos/16_purificacion_fidelidad.py`](../elementos/16_purificacion_fidelidad.py); también `14_entropia_entrelazamiento.py`.
