---
tipo: concepto
modulo: [M4]
tags: [evaluacion, metodos-de-conjunto, bagging, boosting, adaboost, crisp-dm]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Evaluación y métodos de conjunto (CRISP-DM, fase 5)

Última fase teórica del curso (profesor Mauricio Espinoza Mejía) antes del despliegue. Tres actividades CRISP-DM:

1. **Evaluar los resultados**: contrastar el modelo contra los criterios de éxito del *negocio* (no solo métricas técnicas) — determinar si hay alguna razón de negocio por la que el modelo sea deficiente, y si es factible probarlo en un escenario real dado el tiempo disponible.
2. **Revisión del proceso**: calificar el proceso completo en busca de mejoras — típicamente optimización de parámetros o técnicas de conjunto (ensembles).
3. **Determinar próximos pasos**: si los resultados son satisfactorios, avanzar a despliegue; si no, iterar desde preparación de datos o modelado con otros parámetros.

## Optimización de parámetros

Búsqueda sistemática de la mejor combinación de hiperparámetros de una técnica de modelado. Operador Altair: `Modeling/Optimization/Parameters → Optimize Parameters (Grid)` (búsqueda en grilla sobre un subproceso de modelado).

## Métodos de conjunto (ensembles)

Combinan varios clasificadores base para derivar un clasificador nuevo con mejor desempeño que cualquiera de los individuales, combinando las predicciones de todos sobre cada registro de prueba.

**Tipos**:
- Hibridaciones (dos o más paradigmas combinados).
- Mismo clasificador base, manipulando el conjunto de entrenamiento → **bagging** y **boosting** (más usados; también existe *stacking*).
- Distintos clasificadores base, fusión de etiquetas → **voto mayoritario** o **voto mayoritario ponderado**.

### Bagging

Ejecuta el mismo algoritmo simple en paralelo sobre múltiples muestras (bootstrap) del conjunto de entrenamiento, aprovechando la independencia entre los modelos resultantes — análogo a resolver un problema con personas independientes y quedarse con lo que decide la mayoría. La clase final se decide por **voto mayoritario** (signo de la suma de predicciones `{-1,+1}` de cada ronda).

Operador Altair: `Modeling/Predictive/Ensembles → Bagging`.

### Boosting (AdaBoost)

Los modelos simples se entrenan **secuencialmente**, aprovechando la dependencia entre ellos: cada modelo intenta corregir los errores del anterior. Mecanismo: los registros mal clasificados **aumentan su peso** para la siguiente ronda; los bien clasificados lo **disminuyen**. Cada clasificador débil obtiene un coeficiente `alpha` (peso de voto) según su desempeño; la predicción final combina los clasificadores ponderados por su `alpha`.

Operador Altair: `Modeling/Predictive/Ensembles → AdaBoost`.

### Conjunto de votantes (Vote)

A diferencia de bagging/boosting (mismo algoritmo base), un conjunto de votantes combina **distintos algoritmos** ya entrenados como un metamodelo ("modelo de modelos"), vía voto mayoritario simple o ponderado (por precisión/relevancia de cada modelo). Recomendado cuando: todos los modelos individuales ya tienen buen desempeño y coinciden en su mayoría en las predicciones. No garantiza mejor desempeño que el mejor modelo individual, pero suele reducir la varianza de las predicciones. Puede requerir calibrar los parámetros de cada modelo individual antes de integrarlo al conjunto.

Operador Altair: `Modeling/Predictive/Ensembles → Vote`.

## Nota sobre evaluación de clasificadores

El plan de prueba (fase "Generar Plan de Prueba" del modelado, ver [[modelos-de-clasificacion-y-regresion]]) para clasificación se apoya en **matriz de confusión** y **validación cruzada (cross validation)**; para clustering, en el **índice Davies-Bouldin**; para regresión, en MAE/MSE/RMSE/R² (detallados en [[modelos-de-clasificacion-y-regresion]]).

## Fuentes

- [`M4_Ciencia de Datos/6a-b. Evaluación y Despliegue de Datos.pdf`](<../../M4_Ciencia de Datos/>)

## Ver también

[[ciencia-de-datos-crisp-dm]], [[preprocesamiento-de-datos-crisp-dm]], [[modelos-de-clasificacion-y-regresion]]
