---
tipo: entidad
modulo: [M4]
tags: [rapidminer, altair-ai-studio, practicas, consumo-electrico, trabajo-entregado]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-04
fuentes: 1
estado: activo
---

# Prácticas RapidMiner/Altair AI Studio — consumo eléctrico doméstico

18 prácticas guiadas (`Enunciado Practica-1.pdf` a `-18.pdf`, más `Enunciado Prueba-1/2.pdf` y `Enunciado Examen-Práctica.pdf`) del módulo [[../modulos/m4-ciencia-datos|M4]], todas construidas alrededor del mismo caso de estudio (consumo eléctrico doméstico, datasets `Household_Power_Cleaned.csv/txt`, `household_power_consumption(2)`) siguiendo el ciclo CRISP-DM completo: comprensión de datos → preprocesamiento → modelado → evaluación.

## Procesos RapidMiner entregados (evidencia real de trabajo)

Los `.rmp` (procesos de Altair AI Studio) encontrados en el vault confirman ejecución real, no solo teoría:

| Archivo | Operadores clave | Corresponde a |
|---|---|---|
| `Practica-8a.rmp` | `select_attributes`, `set_role`, `nominal_to_date`, `normalize`, `parse_numbers`, `replace` | Limpieza/tipado de datos — ver [[../conceptos/preprocesamiento-de-datos-crisp-dm]] |
| `proceso 6a.rmp` (y `proceso 7a.rmp`, idéntico, en `reciclaje/`) | `filter_examples`, `map`, `remove_duplicates`, `replace_missing_values`, `parse_numbers`, `write_csv` | Limpieza de valores faltantes/duplicados (Practica 6 y 7, ver respuestas abajo) |
| `proceso 7b.rmp` | `aggregate`, `concurrency:join`, `nominal_to_date` | Agregación de consumo/costo por año-mes (Practica 7a) |
| `Prueba 1/Prueba-1a..1d.rmp` (4 archivos) | `filter_examples`, `append`, `aggregate`, `discretize_by_bins`, `replace_missing_values` | Prueba 1 — filtrado, agregación y discretización progresivas |

## Respuestas documentadas (docx)

- **Practica 6 Respuestas.docx**: limpieza y conversión de la columna `Voltage` (combinación `Date`+`Time`→datetime, promedio de voltaje = 240.840 V, verificación de un registro específico con voltaje 247.080 V el 19/12/2009). Clasificación en 3 niveles vía `Generate Attributes` (`Eficiencia_Voltaje`: BAJA <225V, NORMAL 225–245V, ALTA >245V) — resultado: 30 BAJA, 174,765 ALTA, 1,874,485 NORMAL.
- **Practica 7 respuestas.docx**: análisis de consumo/costo por banda horaria (peak/off-peak) sobre 4 años — consumo peak total $2,327.57 USD, promedio off-peak 452.86 kWh, mes de mayor consumo diciembre 2007 (1,210.07 kWh), correlación de Pearson consumo-costo = 0.9998 (fuerte).
- **Taller 2c.docx**: uso del operador `Sample` de Altair para muestreo aleatorio simple (parámetro `sample=absolute`, `sample size=10000`) y muestreo estratificado (`sample=relative`, `sample ratio=0.5`, vía `Set Role`→`label`) — ver [[../conceptos/ciencia-de-datos-crisp-dm]] (sección muestreo).
- **Taller n4.docx**: cálculo del índice Gini para el atributo "género" en un problema de clasificación binaria (ejercicio ligado a [[../conceptos/modelos-de-clasificacion-y-regresion]]).
- **Taller 21 de abril.docx**: serie extensa de ejercicios de clasificación de atributos (binario/discreto/continuo; nominal/ordinal/intervalo/razón) sobre ejemplos variados (densidad, número de encargo, medallas olímpicas, ángulos, brillo, edad, rango militar, ISBN) — refuerza la taxonomía de [[../conceptos/ciencia-de-datos-crisp-dm]].

## Examen-Práctica CCDD (caso: impacto económico de la sequía en centrales hidroeléctricas)

`Examen-Practica CCDD.docx` (respuestas a `Enunciado Examen-Práctica.pdf`) es la evaluación integradora del módulo — dataset de 462 centrales hidroeléctricas con atributos `SequíaAñoAnterior`, `TemporadasSequia`, `DisminucionProduccion`. Requiere:

1. Limpieza de datos con reglas de negocio específicas (valores faltantes con significado semántico, errores mecanográficos en categóricas).
2. Optimización de hiperparámetros vía `Cross Validation` (15 folds, semilla local=25) + `Optimize Parameters (Grid)` para **Árbol de Decisión** (criterio: gain_ratio/information_gain/gini_index; profundidad 2–15; etc.) y **k-NN** (k: 2–20; medida: Euclidiana/Manhattan/Jaccard/Coseno).
3. Modelo de conjunto por **votación** combinando Árbol de Decisión + k-NN (ver [[../conceptos/evaluacion-y-despliegue-modelos]]).
4. Predicción del impacto de la sequía sobre datos de prueba con el mejor modelo.
5. Cálculo de pérdidas económicas: central típica 300 MWh, costo 9.2¢/kWh; disminución leve→75% de producción, moderada→50%, severa→15% — pérdida ejemplo (severa) = 27,600−4,140 = 23,460 USD.

Este examen integra en un solo caso todo el pipeline CRISP-DM del curso: limpieza → modelado (árboles+KNN) → ensembles → evaluación → cuantificación de impacto de negocio.

## Fuentes

- `M4_Ciencia de Datos/Practica-8a.rmp`, `proceso 6a.rmp`, `proceso 7b.rmp` (`proceso 7a.rmp`, copia de `6a`, está en `reciclaje/`), `Prueba 1/Prueba-1a-d.rmp`
- `M4_Ciencia de Datos/Practica 6 Respuestas.docx`, `Practica 7 respuestas.docx`, `Taller 2c.docx`, `taller n4.docx`, `taller 21 de abril.docx`, `Examen-Practica CCDD.docx`

## Ver también

[[../modulos/m4-ciencia-datos]], [[mauricio-espinoza]], [[../conceptos/preprocesamiento-de-datos-crisp-dm]], [[../conceptos/modelos-de-clasificacion-y-regresion]], [[../conceptos/evaluacion-y-despliegue-modelos]]
