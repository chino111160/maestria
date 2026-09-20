---
tipo: tesis
tags: [tesis, difusion, poster, presentacion, synchrocity]
fecha_creacion: 2026-09-18
fecha_actualizacion: 2026-09-18
fuentes: 3
estado: activo
---

# Material de difusión de SynchroCity (póster y presentación)

Fuentes crudas: [`poster/poster_sombra_digital.pdf`/`.tex`](<../../tesis/poster/poster_sombra_digital.tex>) (póster A-serie vertical, beamer `I6pd2`, compilado con **XeLaTeX**), [`sombra digital/SynchroCity_Digital_Shadow.pptx`](<../../tesis/sombra digital/SynchroCity_Digital_Shadow.pptx>) (14 diapositivas) y [`poster/SynchroCity_Urban_Digital_Shadow.pptx`](<../../tesis/poster/SynchroCity_Urban_Digital_Shadow.pptx>) (10-jun; no examinada en esta ingesta). Ambos productos derivan de la línea **v3** (no de la v4 vigente) del protocolo ([[protocolo]]) y **no reflejan** las correcciones de [[correcciones-protocolo]].

## Póster ("Sesión de Posters · MCIE Cohorte IV 2026")

Título "Sombra digital para control semafórico". Bloques: taxonomía **Modelo Digital → Sombra Digital → Gemelo Digital** (SD = "nivel de este proyecto", GD = extensión futura); problemática "el espectro de la réplica virtual"; objetivo general ("Diseñar e implementar una SD…" — la corrección #24 lo cambia a "Desarrollar"); arquitectura de fusión bayesiana (`x_fused = f(x_vis, x_ext, x_hist)`, pesos ∝ 1/σ², degradación controlada; tres flujos: servicios externos Google Maps/Waze por colorimetría y eventos *jams*, históricos DGM/EMOV-EP, videovigilancia en borde Jetson Orin Nano con YOLOv8+ByteTrack); co-simulación SUMO/TraCI con línea base "ciclo fijo EMOV-EP", Webster dinámico y RL multiagente (PPO/DQN), métricas retraso/cola/CO₂-NOx **vía HBEFA 3.1**, IC 95 % con 30 réplicas; ruta S1–S3; resultados esperados (retraso ≥20 %, CO₂ ≥10 %, Cuenca-ITS ≥3 000 fotogramas, plataforma en ≥5 intersecciones, artículo Q1/Q2 *Smart Cities* IF=7,6).

**Cuidado**: la "Figura 4 — dashboard de validación" (↓55 % retraso, ↓12,1 % CO₂, MAPE 12,3 %, etc.) es una **ilustración generada** (estilo NotebookLM), no resultados medidos. Igual que las figuras 2–3 y la portada. No citarla como evidencia.

## Presentación `SynchroCity_Digital_Shadow.pptx` (14 diapositivas)

Cada diapositiva es **una imagen completa** (NotebookLM) sin texto editable; el contenido está en las **notas del orador**, que sirven de guion de sustentación:

1. Portada (título, autor, director; artículo a *Smart Cities* IF 7,6 e *IET ITS* IF 2,3).
2–3. Problema: temporización fija + **SCATS** (EMOV-EP) con "miopía" microscópica y **efecto rebote**; sin memoria estacional; "migrar de la videovigilancia unidimensional a una arquitectura holística de fusión de datos".
4. Taxonomía Kritzinger (2018) / Rasheed (2020): la SD como paso previo natural a un gemelo digital.
5. Trabajo previo (Quito, Giannini, Barbecho y Cuesta, 2025 — nótese la lista de autores distinta de la del `.bib`): 1 intersección, tráfico sintético, lazos simulados, HIL cerrado → SynchroCity "5 o más intersecciones reales" con datos heterogéneos.
6. Tabla comparativa (5 dimensiones; única propuesta que cumple todas).
7. Arquitectura macro en 3 módulos. 8. Módulo I visión (Jetson, YOLOv8+ByteTrack, Cuenca-ITS ≥3 000, homografía `cv2.findHomography`, CPE ≤5 %). 9. Módulo II fusión (ETL 1/5 min; Google Maps "solo con fines académicos", Waze for Cities requiere convenio). 10. Fusión bayesiana y degradación controlada. 11. STGCN/DCRNN, nodos = intersecciones instrumentadas, leave-one-out, MAPE ≤15 %. 12. Módulo III SUMO/TraCI, Webster dinámico vs. RL. 13. Cronograma S1–S3, 5 fases ("PRISMA simplificado"). 14. Cierre: ciudades sudamericanas sin inversiones multimillonarias; dataset abierto, plataforma web, código abierto; CO₂ ≥10 %.

Divergencias con la versión corregida: "5 o más intersecciones" (vs. 2 instrumentadas + 5 nodos), "PRISMA simplificado" (vs. PRISMA 2020), IF de *Smart Cities* 7,6 (vs. 6,8), Google Maps/Waze (vs. OSM), `cv2.findHomography` nombrado (vs. lenguaje descriptivo).

> **Nota (2026-09-18)**: el `SynchroCity_Digital_Shadow.pptx` original (con la mención antigua) y las versiones anteriores del `.tex` citadas aquí se retiraron a `reciclaje/` el 18-sep y se restauraron el 19-sep a `tesis/sombra digital/` (siguen siendo versiones anteriores); el PPTX vigente es `SynchroCity_Digital_Shadow_EyC.pptx`.

## Corrección de mención (2026-09-18)

El póster y la portada del PPTX decían "Procesamiento Digital de Señales y Comunicaciones". Póster: se corrigió el `.tex` y se recompiló con XeLaTeX (`poster_sombra_digital.pdf` reemplazado; respaldo del original solo en el scratchpad de la sesión). PPTX: la mención estaba **incrustada en la imagen** de la portada y en las notas; se generó una copia nueva **`SynchroCity_Digital_Shadow_EyC.pptx`** (imagen parcheada a "Maestría en Electrónica y Control" y nota corregida), sin tocar el original. Ver [[bitacora]].

Ver también: [[estado-del-arte]] (`ITS_v1.pdf`, la presentación previa del grupo DEET sobre gemelos digitales).
