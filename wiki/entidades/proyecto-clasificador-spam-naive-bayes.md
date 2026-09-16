---
tipo: entidad
modulo: [M2]
tags: [naive-bayes, clasificacion, spam, matlab]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 2
estado: activo
---

# Proyecto: detector de spam con Naive Bayes

Ejercicio aplicado del [[fundamentos-de-probabilidad|teorema de Bayes]] de M2, resuelto en dos niveles: práctica individual (`e-mails/p1/`, `e-mails/MATLAB/`) y **proyecto formal en grupo** (`e-mails/Proyecto1_PE_HenryMaldonado_EfraínAlvarado/`, con Henry Maldonado).

## Metodología (derivación completa en el reporte grupal)

1. **Regla MAP** (Maximum A Posteriori): `Ĉ = argmax_C P(C|N) = argmax_C P(N|C)·P(C)` (el denominador `P(N)` no depende de la clase, se descarta).
2. **Modelo Multinomial Naive Bayes**: cada correo se representa como un vector de conteos de palabras `N=(N1,...,NV)` sobre un vocabulario `V`; se asume que, condicionado a la clase, `N` sigue una distribución multinomial con parámetros `θk=(θk1,...,θkV)`.
3. **Regla de decisión simplificada** (log-dominio, para evitar underflow numérico): `Ĉ = argmax_C [log P(C) + Σj Nj·log θkj]`.
4. **Estimación de θkj por máxima verosimilitud con suavizado de Laplace**: `θ̂kj = (Tkj+1)/(Tk+V)` (evita probabilidades nulas para palabras no vistas en una clase durante entrenamiento).

## Pipeline de implementación (MATLAB)

Preprocesamiento (minúsculas, eliminar caracteres no alfabéticos y encabezados, tokenización con `regexprep`) → construcción del vocabulario global → matriz de conteo `X∈ℕ^(L×V)` → entrenamiento (estimación de `θ̂` por clase) → clasificación por `argmax` de las dos puntuaciones logarítmicas.

## Dataset y resultados (proyecto grupal, `spam_ham_dataset.csv`)

5171 correos, split 70/30 train/test (cvpartition de MATLAB).

| Métrica | Valor |
|---|---|
| Accuracy | **98.89%** |
| Recall (TPR, detección de spam real) | 98.29% |
| Specificity (ham correctamente identificado) | 98.93% |
| Precision (de lo etiquetado spam, cuánto era spam real) | 96.64% |
| AUC (clase positiva / negativa) | 0.9967 / 0.9959 |

Matriz de confusión: 1294 ham correctos, 14 falsos positivos, 403 spam correctos, 7 falsos negativos (sobre 1718 correos de prueba).

## Versión individual (`e-mails/p1/`, `e-mails/MATLAB/`)

Dataset alternativo de 5728 correos (Bag-of-Words + TF-IDF, comparación con regresión logística). El reporte LaTeX (`reporte_spam.txt`) queda como **plantilla sin resultados numéricos rellenados** (campos "Nombre del Estudiante"/"Fecha" sin completar) — a diferencia del proyecto grupal, que sí está completo con cifras reales. Si se necesita el detalle exacto de esta variante, revisar directamente `tarea1_solucion.m` / `Clasificador_HenryMaldonado_EfrainAlvarado.mlx`.

## Conclusión (del reporte grupal)

Naive Bayes multinomial es eficaz y computacionalmente simple para detección de spam pese a su supuesto de independencia condicional (poco realista para texto natural, pero empíricamente funciona bien). El preprocesamiento y la construcción del vocabulario son determinantes en la calidad del modelo. Evaluar solo con *accuracy* es insuficiente en clasificación binaria — se recomienda complementar con precisión, recall y ROC/AUC.

## Fuentes

- [`e-mails/Proyecto1_PE_HenryMaldonado_EfraínAlvarado/Reporte_Proyecto1_PE_HenryMaldoando_EfrainAlvarado.pdf`](<../../M2 Procesos Estocasticos/e-mails/Proyecto1_PE_HenryMaldonado_EfraínAlvarado/Reporte_Proyecto1_PE_HenryMaldoando_EfrainAlvarado.pdf>) (15 páginas, reporte completo con resultados)
- `e-mails/p1/reporte_spam.txt`, `e-mails/MATLAB/tarea1_solucion.m` (versión individual, plantilla)

## Ver también

[[fundamentos-de-probabilidad]], [[metodo-de-maxima-verosimilitud]] (M1 — misma técnica de estimación por MLE), [[metodo-minimos-cuadrados]] (M7)
