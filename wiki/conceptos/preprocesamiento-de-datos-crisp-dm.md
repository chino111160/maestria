---
tipo: concepto
modulo: [M4]
tags: [preprocesamiento, limpieza-de-datos, discretizacion, normalizacion]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Preprocesamiento de datos (CRISP-DM, fase 3)

Etapa que típicamente **consume más tiempo** del proyecto. 5 actividades CRISP-DM, cada una con su práctica correspondiente en Altair AI Studio (PRACTICA-4 a PRACTICA-10 de M4). Beneficios: menos datos (aprendizaje más rápido), mayor precisión (mejor generalización), resultados más simples, menos atributos redundantes/irrelevantes.

## 1. Selección de datos

Decidir qué atributos/registros usar según relevancia, calidad o restricciones técnicas. **Variables redundantes** (duplican información, ej. precio + monto de impuesto sobre ventas) vs. **irrelevantes** (ej. ID de estudiante para predecir su promedio) — ambas candidatas a eliminar. Operador Altair: `Select Attributes`.

## 2. Limpieza de datos

Problemas típicos: **valores faltantes** (mal funcionamiento de sensor, no recopilado, no aplicable), **valores inconsistentes** (ej. altura negativa), **ruido y valores atípicos**, **datos duplicados**.

- **Valores faltantes**: completar manualmente (tedioso), eliminar objeto/atributo, **estimar** (ej. interpolación en series de tiempo), o ignorar en el análisis. Operadores: `Replace Missing Values`, `Remove Unused Values`.
- **Valores atípicos (outliers)**: pueden ser *ruido* que estorba (caso 1) o *el objetivo del análisis* (caso 2 — ej. fraude de tarjeta, detección de intrusiones). Métodos: binning, regresión, agrupación, inspección combinada humano+computadora.
- **Duplicados**: importante al fusionar fuentes (ej. misma persona con varios correos). Operador: `Remove Duplicates`.

## 3. Construcción de nuevos datos

Generar atributos derivados de existentes (ej. `Total = Precio × Cantidad`) o integrar nuevos registros. Operador: `Generate Attributes`.

## 4. Integración de datos

**Agregación**: combinar 2+ atributos/objetos en uno — reduce datos, cambia de escala (ciudades→regiones, días→meses), y produce datos más "estables" (menos variabilidad: la precipitación anual promedio varía menos que la mensual). Operadores: `Join`, `Append`, `Intersect`, `Union`.

## 5. Dar formato a los datos

### Discretización

Convierte un atributo **continuo → ordinal/categórico** (necesario para algoritmos que requieren atributos categóricos o binarios). Dos subtareas: decidir cuántas categorías `n` (ordenar valores, definir `n-1` puntos de corte) y mapear valores a categorías.

**Métodos**: **no supervisados** (sin usar la clase) — *igual ancho* (intervalos del mismo tamaño, sensible a outliers), *igual frecuencia* (mismo nº de objetos por intervalo), *K-means*; **supervisados** (usan la información de clase). Operador: `Discretize by Binning/Frequency`.

### Binarización

Mapea un atributo continuo o categórico a una o más variables binarias (usado en análisis de asociación): asignar cada uno de `m` valores categóricos a un entero `[0,m-1]`, luego convertir cada entero a binario. Ejemplo: 5 categorías ordinales `{muy pobre,...,muy rico}` → 3 atributos binarios `x1,x2,x3`.

### Transformación de atributos (normalización / estandarización)

- **Normalización min-max** a `[new_min, new_max]`:
  ```
  v' = (v-minA)/(maxA-minA)·(new_maxA-new_minA) + new_minA
  ```
  Ejemplo: ingreso `$73,600` en rango `[$12000,$98000]` normalizado a `[0,1]` → `0.716`.
- **Estandarización** (z-score): `v' = (v-μ)/σ`. Ejemplo: `μ=54000, σ=16000` → `v'=(73600-54000)/16000=1.225`.
- Operador: `Normalization`.

### Cambio de tipos de datos

`Numeric→Binominal` (umbral, ej. precio>$30000), `Nominal→Binominal` (una variable binaria por categoría, ej. "Clima=soleado"), `Nominal→Numeric` (dummy coding 0/1, o enteros únicos), `Numeric→Polynominal` (cada valor numérico se trata como categoría nominal única).

### Roles de atributos

`regular` (sin rol especial) vs. especiales: `id` (identificador único, ignorado en análisis), `label`, `cluster`, `prediction`, `outlier`. Operador: `Set Role`.

## Resumen de carpetas de operadores en Altair AI Studio

| Operación | Carpeta |
|---|---|
| Entrada de datos | `Data Access/Files/Read`, `/Databases` |
| Tipos de atributo | `Blending/Attributes/Types` |
| Valores faltantes/duplicados/atípicos | `Cleansing/Missing`, `/Duplicates`, `/Outliers` |
| Agregación/muestreo/discretización | `Blending/Table/Grouping,Joins,Rotation`, `Blending/Examples/Filter,Sampling`, `Cleansing/Binning` |
| Normalización / reducción dimensional | `Cleansing/Normalization`, `Cleansing/Dimensionality reduction` (PCA) |
| Creación de variables / roles | `Blending/Attributes/Generation`, `/Names & Roles` |
| Utilidades (macros, bucles, condicionales) | `Utility/Macros`, `Utility/Process Control/Loops,Branches` |

## Fuentes

- [`M4 Ciencia de Datos/4a-e. Preprocesamiento Datos - parte1-5.pdf`](<../../M4 Ciencia de Datos/4a. Preprocesamiento Datos - parte1.pdf>)

## Ver también

[[ciencia-de-datos-crisp-dm]], [[modelos-de-clasificacion-y-regresion]]
