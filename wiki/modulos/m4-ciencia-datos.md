---
tipo: modulo
modulo: [M4]
tags: [ciencia-de-datos, machine-learning, estadistica, crisp-dm, altair-ai-studio]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-04
fuentes: 17
estado: completo
---

# M4 — Ciencia de Datos

Fuente cruda: [`../../M4_Ciencia de Datos/`](<../../M4_Ciencia de Datos/>)

Curso del profesor [[../entidades/mauricio-espinoza|Mauricio Espinoza Mejía]], estructurado en 6 bloques (17 lecturas, ~510 páginas) siguiendo estrictamente **CRISP-DM** aplicado a un único caso de estudio recurrente: consumo eléctrico doméstico (dataset UCI *Individual Household Electric Power Consumption*). Todas las prácticas se ejecutan en **Altair AI Studio** (antes RapidMiner). Este módulo es la base metodológica de ML/estadística del enfoque del usuario en automatización + IA.

## Fuentes ingeridas

- [x] `1. Introducción.pdf`, `2. Herramientas para Ciencia de Datos.pdf` — Big Data, roles, KDD/SEMMA/CRISP-DM, terminología Altair AI Studio → [[../conceptos/ciencia-de-datos-crisp-dm]]
- [x] `3a-c. Estadistica Descriptiva para Ciencia de Datos - parte1-3.pdf` — comprensión del negocio y de los datos (fases 1-2 CRISP-DM), tipos de datos, muestreo, visualización → [[../conceptos/ciencia-de-datos-crisp-dm]]
- [x] `4a-e. Preprocesamiento Datos - parte1-5.pdf` — preparación de datos (fase 3): selección, limpieza, construcción, integración, formato (discretización/normalización/estandarización) → [[../conceptos/preprocesamiento-de-datos-crisp-dm]]
- [x] `5a. Modelos Clasificación - parte1 (Arboles Decision).pdf`, `5d. ...parte4 (Vecinos cercanos Knn).pdf`, `5f. Regresion Lineal.pdf`, `5g. Regresion Logistica.pdf`, `5h. Agrupamiento.pdf` — modelado (fase 4): árboles de decisión (Gini/entropía/ratio de ganancia), KNN, regresión lineal/logística, K-means → [[../conceptos/modelos-de-clasificacion-y-regresion]]
- [x] `6a. Evaluación y Despligue.pdf`, `6b. Evaluación y Despligue de Datos.pdf` — evaluación (fase 5): optimización de parámetros, métodos de conjunto (bagging, boosting/AdaBoost, voto) → [[../conceptos/evaluacion-y-despliegue-modelos]]
- [x] Procesos `.rmp` entregados (`Practica-8a`, `proceso 6a/7b`, `Prueba 1/*`; `proceso 7a` era idéntico a `6a` y está en `reciclaje/` desde el 2026-12-04) y respuestas docx (`Practica 6/7 respuestas`, `Taller 2c`, `taller n4`, `taller 21 de abril`, `Examen-Practica CCDD`) → [[../entidades/practicas-rapidminer-consumo-electrico]]

## Fuentes de referencia (no ingeridas en detalle)

- Libros de texto de referencia: *Data Science* (Kelleher, Tierney), *Data Mining: Concepts and Techniques* 3rd Ed. (Han, Kamber, Pei), *Data Science: Concepts and Practice* 2nd Ed., *Exploring Data with RapidMiner* (Chisholm) — bibliografía de apoyo, no examinados página por página.
- `Enunciado Practica-1.pdf` a `-18.pdf`, `Enunciado Prueba-1/2.pdf`, `Enunciado Examen-Práctica.pdf` — 18+ enunciados de práctica; catalogados como serie única (todos sobre el mismo caso de estudio de consumo eléctrico), no transcritos individualmente — ver resumen de lo efectivamente resuelto en [[../entidades/practicas-rapidminer-consumo-electrico]].
- Datasets: `Household_Power_Cleaned.csv/txt`, `household_power_consumption(2)/` (la copia de `tarifas_mensuales.csv` que había en `household_power_consumption(1)/` está en `reciclaje/` desde el 2026-12-04), `DatosCreditos.xlsx`+diccionario, `census.csv`, `Prueba-1-Datos.csv`, `tarifas_mensuales.csv`.
- El repositorio externo **"Ciencia Datos 2026"** (`AltairRapidMiner/AI Studio/Repositories/Ciencia Datos 2026`, fuera del vault) contiene el conjunto completo de procesos `.rmp` que son los entregables de estos enunciados — mencionado aquí como referencia cruzada, no ingerido (vive fuera de `maestria/`).

## Conceptos generados

- [[../conceptos/ciencia-de-datos-crisp-dm]] — CRISP-DM/KDD/SEMMA, Big Data, Altair AI Studio, comprensión de negocio/datos, muestreo
- [[../conceptos/preprocesamiento-de-datos-crisp-dm]] — las 5 actividades de preparación de datos, discretización, normalización/estandarización
- [[../conceptos/modelos-de-clasificacion-y-regresion]] — árboles de decisión, KNN, regresión lineal/logística, K-means
- [[../conceptos/evaluacion-y-despliegue-modelos]] — optimización de parámetros, bagging/boosting/AdaBoost/voto

## Entidades relacionadas

- [[../entidades/mauricio-espinoza]] — profesor del módulo
- [[../entidades/practicas-rapidminer-consumo-electrico]] — procesos `.rmp` y respuestas entregadas, incluido el examen integrador sobre pérdidas económicas por sequía en centrales hidroeléctricas

## Conexión con tesis / enfoque IA+automatización

Módulo núcleo del enfoque del usuario: preprocesamiento y modelos de clasificación/regresión/clustering son insumo directo para predicción de demanda de tráfico, detección de anomalías y cualquier pipeline de ML aplicado a automatización industrial. El caso de examen (impacto económico de sequía en generación hidroeléctrica) es un ejemplo directo de ML aplicado a sistemas eléctricos — cercano al dominio profesional del usuario (Ingeniero Eléctrico).

**Conexión con [[m7-modelado-identificacion|M7]]**: [[evaluacion-y-despliegue-modelos]] (optimización de hiperparámetros por grid search, bagging/boosting) y [[../conceptos/validacion-de-modelos]] de M7 (FIT%, validación cruzada, análisis de residuos) resuelven el mismo problema de fondo — evitar sobreajuste y validar sobre datos no vistos — con vocabulario distinto (evaluación estadística de modelos vs. identificación de sistemas dinámicos). La regresión lineal/logística de este módulo es, formalmente, el mismo [[../conceptos/metodo-minimos-cuadrados]] que sostiene ARX en M7, aplicado a datos sin estructura temporal explícita.

**Conexión con [[m5-redes-complejas|M5]]**: el K-means de este módulo es el mismo que M5 aplica a comunidades en grafos ([[../conceptos/k-means-para-comunidades-redes]]), y la detección de anomalías con puntuaciones de [[../entidades/practica-deteccion-anomalias-botnets-m5]] es un problema de clasificación con las métricas (ROC-AUC, PR-AUC, matriz de confusión) de [[../conceptos/evaluacion-y-despliegue-modelos]].
