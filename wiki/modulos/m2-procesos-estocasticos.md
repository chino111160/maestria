---
tipo: modulo
modulo: [M2]
tags: [probabilidad, procesos-estocasticos, naive-bayes]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 4
estado: activo
---

# M2 — Procesos Estocásticos

Fuente cruda: [`../../M2_Procesos Estocasticos/`](<../../M2_Procesos Estocasticos/>)

Fundamentos de probabilidad, estadística descriptiva y momentos, hasta llegar a distribuciones conjuntas y correlación. Profesor: [[luis-ismael-minchala]] (el mismo de M7). Dos proyectos aplicados: identificación de vocales y detección de spam con Naive Bayes.

## Fuentes ingeridas

- [x] `e-mails/01_Intro.pdf` (2026-09-16) — teoría de conjuntos, axiomas de probabilidad, independencia, Bayes, conteo, variables aleatorias, distribuciones discretas/continuas básicas. Ver [[fundamentos-de-probabilidad]].
- [x] `e-mails/02_DesDist.pdf` (2026-09-16) — tendencia central, valor esperado, varianza, momentos (skewness/kurtosis), boxplots/KDE/QQ-plots, distribuciones conjuntas/marginales/condicionales, covarianza, gaussiana multivariada. Ver [[estadistica-descriptiva-y-momentos]].
- [x] `vocalIdentification_proyecto/` (2026-09-16) — proyecto de reconocimiento de vocales (MFCC + LDA, 90.9% accuracy). Ver [[proyecto-identificacion-vocal]].
- [x] `e-mails/p1/` + `e-mails/MATLAB/` + `e-mails/Proyecto1_PE_HenryMaldonado_EfraínAlvarado/` (2026-09-16) — detector de spam con Naive Bayes multinomial (98.89% accuracy en la versión grupal completa). Ver [[proyecto-clasificador-spam-naive-bayes]].

## Fuentes de referencia (no ingeridas en detalle)

- `e-mails/Math--Bertsekas_Tsitsiklis_Introduction_to_probability.pdf` — libro de texto de referencia estándar.
- `e-mails/resumen met estocasticos.docx` — notas propias del estudiante, redundantes con las páginas de concepto ya escritas.
- `e-mails/Jupiter_proyectos/` — **contiene un entorno vendorizado pesado** (por instrucción de CLAUDE.md, no se globbeó completo); incluye tareas de clase (`Procesos estocásticos_Tarea 1.pdf/docx`, `Tarea1_Procesos_Estocasticos.ipynb`) que valdría la pena revisar en una ingesta puntual futura si hace falta el detalle.
- `respaldo/` (movido a `reciclaje/M2_Procesos Estocasticos/respaldo/` el 2026-09-18) y `vocalIdentification_proyecto_prueba/` — copias de respaldo/prueba del proyecto de vocales. `respaldo/` no aportaba nada sobre la versión principal; `_prueba` sí tiene 12 archivos propios (se dejó en su sitio).
- `Efrain_alvarado.zip` — comprimido, probablemente contiene el mismo proyecto de vocales empaquetado para entrega.

## Conceptos generados

[[fundamentos-de-probabilidad]], [[estadistica-descriptiva-y-momentos]]

## Entidades relacionadas

[[luis-ismael-minchala]] (M7), [[proyecto-identificacion-vocal]], [[proyecto-clasificador-spam-naive-bayes]]

## Conexión con tesis / enfoque IA+automatización

Procesos estocásticos es la base teórica para modelar variables aleatorias en tráfico vehicular (llegadas de vehículos, demanda) — relevante para [tesis/estado-del-arte.md](../tesis/estado-del-arte.md). El teorema de Bayes y Naive Bayes de este módulo conectan directo con el filtro de Kalman de M7 (ver [[filtro-de-kalman]]) — ambos son estimación bayesiana, uno estático (clasificación) y otro dinámico (seguimiento de estado).
