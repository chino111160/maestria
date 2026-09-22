---
tipo: concepto
modulo: [M4]
tags: [crisp-dm, big-data, altair-ai-studio, tipos-de-datos]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Ciencia de datos: CRISP-DM, herramientas y comprensión de datos

M4 (profesor Mauricio Espinoza Mejía) se estructura en 6 bloques: introducción → herramientas → estadística descriptiva → preprocesamiento → aprendizaje estadístico (modelos) → evaluación y despliegue — siguiendo la metodología **CRISP-DM** en todo el curso, aplicada a un **caso de estudio único y recurrente**: consumo eléctrico doméstico (dataset UCI *Individual Household Electric Power Consumption*, 2,075,259 mediciones, 47 meses, dic-2006 a nov-2010).

## Big Data y ciencia de datos

Big Data: cuando volumen, velocidad y variedad de los datos exceden la capacidad de almacenamiento/procesamiento de una organización para decidir con precisión y a tiempo (las "V" — Volumen, Velocidad, Variedad, Valor). Datos estructurados vs. no estructurados vs. semiestructurados (HTML/XML). Ciencia de Datos = aplicación práctica de IA/ML/DL en contexto de negocio, con objetivo constante: extraer información → predecir → derivar mejores acciones → (a veces) automatizarlas.

**Roles demandados**: Chief Data Officer, Data Scientist, Data Engineer, Business Data Analyst, Data Steward, Citizen Data Scientist, Data Artist. Las 3 habilidades más importantes de un data scientist (más que codificar): **matemáticas/estadística, aprendizaje automático, visualización de datos**.

## Metodologías (KDD, SEMMA, CRISP-DM)

- **KDD** (Fayyad, 1996): 5 fases, proceso iterativo/interactivo.
- **SEMMA** (SAS): Sample, Explore, Modify, Model, Assess.
- **CRISP-DM** (Cross-Industry Standard Process for Data Mining, 1996, financiado por la UE): no propietario, independiente de industria/herramienta, con fases: **comprensión del negocio → comprensión de los datos → preparación de los datos → modelado → evaluación → despliegue**. La metodología usada en todo el curso.

## Herramienta: Altair AI Studio (antes RapidMiner)

Plataforma de ciencia de datos visual (sin código), adquirida de RapidMiner por Siemens y luego renombrada Altair. Alternativas: R, Python, Pentaho. Terminología clave:

- **Repositorio**: estructura tipo carpeta para organizar datos/procesos/modelos.
- **Example Set**: el dataset cargado, compuesto de *atributos* (columnas) y *ejemplos* (filas).
- **Type** de atributo: `real`, `integer`, `date_time`, `nominal` (polynominal/binominal), `text`.
- **Role**: `regular` o especial (`label`=variable a predecir, `id`, `cluster`, `prediction`, `outlier`).
- **Operador**: unidad atómica de funcionalidad encadenable en un proceso.

## Comprensión del negocio (CRISP-DM, fase 1) — caso de estudio

1. **Identificación del problema**: no existe análisis sistemático de patrones de consumo eléctrico doméstico.
2. **Evaluación de la situación actual**: datos disponibles pero sin análisis exploratorio, modelos predictivos ni segmentación previos.
3. **Determinación de objetivos**: aprendizaje **supervisado** (regresión lineal para predecir consumo futuro), **no supervisado** (K-Means/DBSCAN/clustering jerárquico + PCA para segmentar perfiles de uso: "alto consumo matutino", "uso intensivo nocturno"...), y **detección de anomalías** (Isolation Forest, Local Outlier Factor — picos de consumo que indiquen fallos eléctricos).
4. **Plan del proyecto**: cronograma con duración/técnicas por actividad (recolección 3 días, selección/estructuración 15 días, modelado 5 días, evaluación 5 días, informe final 5 días).

## Comprensión de los datos (CRISP-DM, fase 2)

**Tipos de conjuntos de datos**: tipo registro (matriz de datos, matriz documento-término, datos de transacción) · basados en grafos · ordenados (secuencias, series de tiempo, datos espacio-temporales).

**Escalas de medición** (tipos de atributo): **nominal** (distingue objetos, `=`/`≠`; binario simétrico/asimétrico como caso especial), **ordinal** (ordena, `<`/`>`), **intervalo** (diferencias con significado pero cero no absoluto, ej. °C) vs. **proporción/razón** (cero absoluto, ej. Kelvin). Por número de valores: **discreto** (finito/contable, ej. código postal) vs. **continuo** (números reales, ej. temperatura).

**Estructura del dataset del caso de estudio**: `Global_active_power`, `Global_reactive_power`, `Voltage`, `Global_intensity`, `Sub_metering_1/2/3` (cocina/lavandería/climatización). Notas de calidad reales: ~1.25% valores faltantes (espacios vacíos o `?`), posibles duplicados, un atributo (`Weather_condition`) sin fuente/relación documentada. Fórmula de energía no medida: `(Global_active_power×1000/60) - Sub1 - Sub2 - Sub3`.

## Muestreo (reducción de datos)

**Muestreo aleatorio simple** (con/sin reemplazo — sin reemplazo puede perder tipos de objetos infrecuentes) vs. **estratificado** (particiona los datos, extrae proporcionalmente al tamaño de cada grupo — mejor cuando hay grupos muy distintos).

**Tamaño de muestra** (fórmula con corrección para población finita):

```
TM = N·Z²·p·(1-p) / [c²·(N-1) + Z²·p·q]
```

`Z`=score de confianza (90%→1.645, 95%→1.96, 99%→2.576), `p=q=0.5` (máxima variabilidad, estándar sin antecedentes), `c`=margen de error. Ejemplo: `N=15000`, `Z=1.96`, `p=0.5`, `c=0.05` → `TM=375`.

## Herramientas de visualización (Altair AI Studio)

**Univariado**: histograma (variables cuantitativas, sensible a valores atípicos), boxplot (min/Q1/mediana/Q3/max), gráfico de barras (variables cualitativas). **Bivariado**: scatterplot (correlación entre numéricas), gráfico de barras (variables mixtas). **Multivariado**: scatter matrix (todos los pares de atributos), boxplot comparativo.

## Fuentes

- [`M4_Ciencia de Datos/1. Introducción.pdf`](<../../M4_Ciencia de Datos/1. Introducción.pdf>), [`2. Herramientas para Ciencia de Datos.pdf`](<../../M4_Ciencia de Datos/2. Herramientas para Ciencia de Datos.pdf>), [`3a-c. Estadistica Descriptiva...pdf`](<../../M4_Ciencia de Datos/3a. Estadistica Descriptiva para Ciencia de Datos - parte1.pdf>)

## Ver también

[[preprocesamiento-de-datos-crisp-dm]], [[modelos-de-clasificacion-y-regresion]], [[evaluacion-y-despliegue-modelos]]
