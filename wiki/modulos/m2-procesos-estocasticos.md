---
tipo: modulo
modulo: [M2]
tags: [probabilidad, procesos-estocasticos, naive-bayes]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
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
- [x] `e-mails/Jupiter_proyectos/` — solo la **Tarea 1** (2026-12-03): enunciado `tarea1.pdf` (5-feb-2026; `tarea1_09022026.pdf` es copia idéntica), informe entregado `Procesos estocásticos_Tarea 1.pdf/docx`, cuaderno sin ejecutar y script de DeepSeek. Verificada en Python: el problema 4 del informe da 0.00126 cuando es 0.0259, y los extra 6 (gran desviación, Cramér) y 7 (Bernoulli) quedaron sin resolver en el informe. Ver [[../entidades/tarea-1-procesos-estocasticos]].

## Fuentes de referencia (no ingeridas en detalle)

- `e-mails/Math--Bertsekas_Tsitsiklis_Introduction_to_probability.pdf` — libro de texto de referencia estándar.
- `e-mails/resumen met estocasticos.docx` — notas propias del estudiante, redundantes con las páginas de concepto ya escritas.
- `e-mails/Jupiter_proyectos/` — **contiene un entorno vendorizado pesado** (por instrucción de CLAUDE.md, no se globbeó completo). La Tarea 1 ya se ingirió (ver arriba); las carpetas `01_BP/`, `02_MH/` y `03_IntroPandas/` siguen sin revisar.
- `respaldo/` (movido a `reciclaje/M2_Procesos Estocasticos/respaldo/` el 2026-09-18) y `vocalIdentification_proyecto_prueba/` — copias de respaldo/prueba del proyecto de vocales. `respaldo/` no aportaba nada sobre la versión principal; `_prueba` sí tiene 12 archivos propios (se dejó en su sitio).
- `Efrain_alvarado.zip` — comprimido, probablemente contiene el mismo proyecto de vocales empaquetado para entrega.

## Conceptos generados

[[fundamentos-de-probabilidad]], [[estadistica-descriptiva-y-momentos]]

Además, 3 páginas generadas durante la ingesta de M7 (mismo profesor, [[luis-ismael-minchala]]) están etiquetadas como teoría de M2 por tratar procesos estocásticos puros, no identificación de sistemas: [[../conceptos/procesos-estocasticos-y-ruido-blanco]], [[../conceptos/autocorrelacion-y-espectro-de-procesos-estacionarios]], [[../conceptos/modelos-lineales-de-series-temporales]] (AR/MA/ARMA como generalización de lo que M2 cubre con variables aleatorias independientes).

## Entidades relacionadas

[[luis-ismael-minchala]] (M7), [[proyecto-identificacion-vocal]], [[proyecto-clasificador-spam-naive-bayes]]

## Conexión con tesis / enfoque IA+automatización

Procesos estocásticos es la base teórica para modelar variables aleatorias en tráfico vehicular (llegadas de vehículos, demanda) — relevante para [tesis/estado-del-arte.md](../tesis/estado-del-arte.md). El teorema de Bayes y Naive Bayes de este módulo conectan directo con el filtro de Kalman de M7 (ver [[filtro-de-kalman]]) — ambos son estimación bayesiana, uno estático (clasificación) y otro dinámico (seguimiento de estado).

**Conexión con M1**: [[fundamentos-de-probabilidad]] y [[estadistica-descriptiva-y-momentos]] son la maquinaria matemática detrás de lo que [[../modulos/m1-sistemas-investigacion|M1]] presenta con vocabulario de metodología de investigación ([[../conceptos/estadistica-descriptiva-e-inferencial]], [[../conceptos/muestreo-y-tamano-de-muestra]]).

**Conexión con M7**: los conceptos de procesos estocásticos puros de este módulo ([[../conceptos/procesos-estocasticos-y-ruido-blanco]], [[../conceptos/autocorrelacion-y-espectro-de-procesos-estacionarios]]) son el prerrequisito directo de la identificación de sistemas de [[../modulos/m7-modelado-identificacion|M7]]: un modelo ARX/ARMA de M7 es, formalmente, un proceso estocástico de M2 al que se le agrega estructura dinámica (entrada-salida) y se le estima por mínimos cuadrados. El profesor es el mismo ([[luis-ismael-minchala]]) y buena parte del vocabulario (ruido blanco, estacionariedad, autocorrelación) se reutiliza sin cambios entre ambos módulos.
