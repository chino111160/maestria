---
tipo: tesis
tags: [tesis, bitacora, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
estado: activo
---

# Bitácora de avance de tesis

Registro narrado del avance real de la tesis (distinto de [log.md](../log.md), que registra actividad del wiki). Formato libre, orden cronológico descendente (lo más reciente arriba).

**Nota**: las entradas hasta ahora son **reconstruidas** a partir de fechas de modificación de archivos y contenido de `tesis/` — no son un relato en primera persona del usuario. Reemplazar/ampliar con las entradas reales conforme el usuario las dicte.

---

## [2026-07] Formalización del protocolo — pivote de "Gemelo Digital" a "Sombra Digital"

El repositorio `tesis-gemelos-digitales-cuenca-master/` (borrador del 10 de junio de 2026) enmarcaba el proyecto como un **Gemelo Digital bidireccional** ("Gemelos digitales para movilidad urbana sostenible — Control semafórico adaptativo mediante visión por computadora y fusión de datos heterogéneos").

A partir del 3 de julio de 2026 (`sombra_digital.tex`), el proyecto se reformula explícitamente como **Sombra Digital (SD)** — sincronización estrictamente **unidireccional** (físico→virtual), distinción tomada de la taxonomía de Kritzinger et al. (2018): modelo digital (sin intercambio) / sombra digital (unidireccional) / gemelo digital (bidireccional con lazo de actuación). El nombre del sistema se fija como **SynchroCity**.

Entre el 20 y el 23 de julio de 2026 el documento pasa por varias rondas de corrección (`sombra_digital_corregido.tex` → `actualizado_corregido.pdf` → `actualizado_v2.pdf` → `actualizado_v3.pdf`, la versión más reciente), incorporando limitaciones declaradas explícitas (homografía plana en terreno con pendiente, dependencia de Google Maps sujeta a ToS, HBEFA 3.1 calibrado para flota europea) y una jerarquía de validación explícita entre fuentes de datos.

**El documento formal ("Denuncia del Tema de Tesis") queda firmado por estudiante y director el 13 de julio de 2026.** Ver contenido completo en [[protocolo]].

## [2026-07] Aplicación de los algoritmos de M5 como estudios de factibilidad

En paralelo a la formalización del protocolo, cada assignment del curso M5 (Redes Complejas) se reutiliza como pieza de avance real de la tesis: Dijkstra, Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means, Louvain y Percolación se aplican directamente a componentes de la arquitectura SynchroCity (enrutamiento, clasificación de congestión, degradación controlada). Ver detalle completo en [[../entidades/synchrocity-algoritmos-m5]].

## [2026-06] Borrador inicial como Gemelo Digital

Primer borrador completo de tesis (`tesis-gemelos-digitales-cuenca-master/main.tex`, compilado 10 de junio de 2026) bajo el marco de Gemelo Digital, con estructura clásica de 5 capítulos (introducción, marco teórico, metodología, resultados, conclusiones). Superado por el pivote a Sombra Digital de julio 2026, pero conservado en el vault como antecedente directo del framing actual.

## Pendiente de ingesta

- `sombra digital/informe_correcciones.pdf`/`.tex` (22 jul 2026) y `correcciones_ggg.pdf` — detalle de las correcciones solicitadas por el comité/director, aún no examinadas línea por línea.
- `poster/poster_sombra_digital.pdf`/`.tex` y `SynchroCity_Digital_Shadow.pptx` — material de difusión, no ingerido.
- Los 9 papers de referencia en `tesis/` — mapeados a la revisión de literatura en [[estado-del-arte]], pero no leídos en su totalidad (solo primera página/metadatos para confirmar autoría y relación con el protocolo).
