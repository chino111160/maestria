---
tipo: concepto
modulo: [M4]
tags: [clasificacion, arboles-de-decision, knn, regresion-lineal, regresion-logistica, k-means, clustering]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Modelado: clasificación, regresión y agrupamiento (CRISP-DM, fase 4)

Fase 4 de CRISP-DM: seleccionar técnica de modelado → generar plan de prueba → construir el modelo → evaluarlo. Dos grandes familias: **métodos predictivos** (clasificación, regresión — variable objetivo conocida) y **métodos descriptivos** (clustering, asociación — sin variable objetivo, buscan patrones ocultos).

## Clasificación: definición

Dado un conjunto de entrenamiento de tuplas `(x,y)` donde `x` = atributos (predictores) e `y` = etiqueta de clase (**categórica** — a diferencia de la regresión, donde `y` es cuantitativo), la tarea es descubrir un modelo que mapee `x` a una de las etiquetas predefinidas de `y`. Ejemplos: spam/no-spam, célula maligna/benigna, consumidor alto/medio/bajo.

Técnicas base: árboles de decisión, reglas, vecino más cercano, Naïve Bayes/redes bayesianas, SVM, redes neuronales. Clasificadores de conjunto: boosting, bagging, random forests (ver [[evaluacion-y-despliegue-modelos]]).

## Árboles de decisión

Algoritmos: Hunt, CART, ID3, C4.5, SLIQ, SPRINT. Cada nodo interno prueba un atributo; cada rama, un resultado de la prueba; cada hoja, una etiqueta de clase. Cuestiones de diseño: **cómo dividir** (método según tipo de atributo: binario/nominal/ordinal/continuo, y medida de bondad de la división) y **cuándo detenerse** (todos los registros de la misma clase, o terminación anticipada).

**Condición de prueba por tipo de atributo**: nominal → división multidireccional (una partición por valor) o binaria (agrupa valores en 2 subconjuntos); ordinal → igual, pero preservando el orden entre valores; continuo → discretización previa (igual ancho/frecuencia/K-means) o decisión binaria `A<v` vs `A≥v` (evalúa todos los cortes posibles, más costoso).

### Medidas de impureza de nodo

Se busca la partición que maximiza la **ganancia** = impureza del padre − impureza ponderada de los hijos.

- **Índice de Gini**: `Gini(t) = 1 − Σ p(j|t)²`. Rango `[0, 1−1/nc]`: 0 = nodo puro, máximo cuando las clases están igualmente distribuidas. Usado en CART, SLIQ, SPRINT.
- **Entropía**: `Entropía(t) = −Σ p(j|t)·log₂ p(j|t)`. **Ganancia de información** = entropía del padre − entropía ponderada de los hijos; usada en ID3/C4.5. Problema: favorece atributos con muchos valores distintos (ej. ID de cliente → ganancia máxima pero inútil para generalizar).
- **Ratio de ganancia** (`GainRATIO = GAIN/SplitINFO`, con `SplitINFO=−Σ(nᵢ/n)log₂(nᵢ/n)`): corrige el sesgo anterior penalizando particiones con muchas ramas pequeñas. Usado en C4.5.
- **Error de clasificación**: `Error(t) = 1 − max[p(j|t)]`.

Ejemplo numérico (nodo con 7 de clase C1, 3 de clase C2): `Gini = 1 − 0.7² − 0.3² = 0.42`; tras dividir por `Home Owner` (nodos con Gini 0 y 0.49, ponderados 3/10 y 7/10) → Gini ponderado = 0.343 → ganancia = 0.077.

Operador Altair AI Studio: `Modeling/Predictive/Tree → Decision Tree`.

## Vecinos cercanos (KNN)

**Aprendizaje vago** (lazy learner, no supervisado en el sentido de que no construye un modelo global previo — a diferencia de árboles/reglas que son "eager"): retrasa el aprendizaje hasta la predicción, usando directamente los registros de entrenamiento. Requiere: conjunto etiquetado, métrica de proximidad, valor de `k`, método de voto (ej. mayoría, ponderado por distancia con factor `w=1/d²`).

**Medidas de proximidad**:
- Nominales: coincidencia simple `d(i,j)=(p−m)/p`, o binarización por estado.
- Binarias: tabla de contingencia; simétricas vs. asimétricas; **coeficiente de Jaccard** para binarias asimétricas.
- Numéricas: distancia **euclidiana** (L2), **Manhattan** (L1), **Minkowski** (Lh, caso general; `h→∞` = distancia suprema/Lmax). Normalización o estandarización (z-score) previa recomendada para evitar que un atributo domine por escala.
- Ordinales: mapear rango `rif∈{1,...,Mf}` a `[0,1]` vía `zif=(rif−1)/(Mf−1)`, luego tratar como numérico.
- Vectores dispersos (ej. documentos): **similitud coseno** `cos(d1,d2)=(d1·d2)/(‖d1‖‖d2‖)` — mejor que euclidiana cuando la magnitud no importa (ej. 111111111110 vs 011111111111 tienen igual distancia euclidiana a sus complementos pero coseno los distingue).

**Elección de k**: muy pequeño → sensible al ruido; muy grande → el vecindario incluye puntos de otras clases. Límite de decisión de 1-NN = diagrama de Voronoi.

Operador Altair: `Modeling/Predictive/Lazy → k-NN` (práctica: PRACTICA-13).

## Regresión lineal

`y = w0 + w1·x` (simple) — `w0` = intersección, `w1` = pendiente; estimados por **mínimos cuadrados ordinarios** (minimiza el error entre datos reales y la recta). Múltiple: más de un predictor `x1,...,xn`; a mayor número de atributos, más lento el modelo → conviene seleccionar subconjunto de atributos relevantes antes de ajustar.

**Métricas de evaluación**:
- **MAE** (error absoluto medio): promedio de `|yi−ŷi|`; dependiente de la escala.
- **MSE** (error cuadrático medio) y **RMSE** (su raíz): penalizan más los errores grandes (al elevar al cuadrado) que el MAE.
- **R²** (coeficiente de determinación): % de variación de `y` explicado por los predictores. `<0.3` débil, `0.3–0.5` débil-moderado, `0.5–0.7` moderado, `>0.7` fuerte. No penaliza el sobreajuste; sube artificialmente si se desactiva el intercepto (`use bias` desmarcado en Altair).
- **Interpretación**: estadístico t > 2 (o p < 0.05) → variable significativa; signo del coeficiente indica dirección de la relación; eliminar variables colineales (`eliminate colinear features`, tolerancia típica 0.05) porque distorsionan la interpretabilidad; `ridge` regulariza hacia cero para reducir varianza/sobreajuste.

Operador Altair: `Modeling/Predictive/Functions → Linear Regression`; evaluación: `Validation/Performance/Predictive → Performance (Regression)` (práctica: PRACTICA-14).

## Regresión logística

Se usa cuando la variable objetivo es **discreta** (no continua) — ej. respuesta sí/no a una campaña — porque una recta no se ajusta bien a una transición abrupta. Modela el **logit** (log-odds) como combinación lineal de los predictores: `logit = ln(p/(1−p)) = w0 + w1·x1 + ...`.

**Odds** = p/(1−p) (probabilidad de éxito / probabilidad de fracaso, rango `[0,∞)`). **Odds ratio** = cociente entre los odds de dos grupos (ej. mujeres vs. hombres), indica cuál tiene mejor probabilidad relativa de éxito.

Tipos: simple/múltiple, binaria/multinomial (más de 2 valores). Supuesto clave: observaciones independientes.

**Ejemplo Titanic** (891 pasajeros): `Logit = −0.6503 − 2.6417·sexo + 0.9595·clase` (p = probabilidad de NO sobrevivir; sexo: 0=hombre, 1=mujer). Coeficiente negativo en `sexo` → reduce la probabilidad de no sobrevivir para mujeres; coeficiente positivo en `clase` → aumenta con el número de clase. Forma exponencial: `p(no sobrevivir) = e⁻⁰·⁶⁵⁰³ · 0.0712^sexo · 2.6103^clase`, donde `0.0712=e⁻²·⁶⁴¹⁷` y `2.6103=e⁰·⁹⁵⁹⁵` son los odds ratios de cada variable.

Operador Altair: `Modeling/Predictive/Logistic Regression`.

## Agrupamiento (clustering) — K-means

Método **descriptivo**: encontrar grupos donde los objetos intra-cluster son similares y los inter-cluster son diferentes (distancia intra-cluster minimizada, inter-cluster maximizada). Tipos: **particional** (partición no superpuesta, un objeto = un cluster) vs. **jerárquico** (clusters anidados en árbol/dendrograma).

**K-means**: particional, requiere especificar `K` de antemano; cada cluster tiene un centroide (media de sus puntos); cada punto se asigna al centroide más cercano; iterativo hasta convergencia (criterio de parada relajado: "hasta que pocos puntos cambien de grupo"). Función objetivo: **SSE** (suma de errores al cuadrado) = `Σᵢ Σ_{x∈Ci} dist²(mi,x)`; mejora en cada iteración hasta mínimo local/global.

**Problema de centroides iniciales**: con K grande, la probabilidad de elegir un centroide "real" por cluster es baja (ej. K=10 → 10!/10¹⁰ ≈ 0.00036) → clusters pueden fusionarse/dividirse incorrectamente. Soluciones: múltiples ejecuciones (elegir la de menor SSE intra / mayor separación inter), o **K-means++** (elige el primer centroide al azar, luego cada siguiente centroide como el punto con mayor distancia mínima a los centroides ya elegidos).

**Pre/postprocesamiento**: normalizar datos y eliminar atípicos antes; después, eliminar clusters vacíos/pequeños (posibles outliers), dividir clusters "sueltos" (SSE alto), fusionar clusters cercanos con SSE bajo.

**Limitaciones**: falla con clusters de tamaños, densidades o formas no globulares muy distintas, y es sensible a valores atípicos.

**Evaluación**: índice **Davies-Bouldin** (menor = mejor algoritmo).

Operador Altair: `Modeling/Segmentation → K-means` (variante `k-means++` disponible; práctica: PRACTICA agrupamiento).

## Fuentes

- [`M4_Ciencia de Datos/5a-e. Modelos Clasificación...pdf`](<../../M4_Ciencia de Datos/>) (partes: Introducción al modelado, Árboles de Decisión, Vecinos Cercanos KNN, Regresión Lineal, Regresión Logística, Agrupamiento K-means)

## Ver también

[[ciencia-de-datos-crisp-dm]], [[preprocesamiento-de-datos-crisp-dm]], [[evaluacion-y-despliegue-modelos]]
