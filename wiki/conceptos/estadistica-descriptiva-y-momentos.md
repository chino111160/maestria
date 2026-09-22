---
tipo: concepto
modulo: [M2]
tags: [momentos, covarianza, distribuciones-conjuntas]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Estadística descriptiva y momentos de una distribución

Segunda clase de M2 (`02_DesDist.pdf`, mismo profesor y estilo de deck extenso que [[fundamentos-de-probabilidad]]). Cubre tendencia central, dispersión, momentos superiores y el paso de una variable a varias.

## Tendencia central

Media, mediana (motivada con el problema de outliers — ejemplo de "graduados"), moda (incluye distribuciones multimodales), y cómo se relacionan media/mediana/moda en la binomial y la normal. Incluye el mismo ejemplo de **estimación de resistencia por mínimos cuadrados** que aparece en M7 (`01_Intro.pdf`/`03_parametricModeling.pdf`) — ver [[metodo-minimos-cuadrados]] para el detalle completo (no se repite aquí).

## Valor esperado

`E[X] = Σx·p(x)` (caso discreto), con ejemplos motivacionales, caso continuo, valor esperado de una función de X, linealidad de la esperanza (`E[aX+b]=aE[X]+b`), suma de esperanzas (ejemplo "bolsa con nombres").

## Varianza y desviación estándar

Motivación (precio justo de un juego, medir dispersión, centrar con la media), fórmula `Var(X)=E[(X-μ)²]`, propiedades (`Var(X+Y)=Var(X)+Var(Y)` si independientes, `Var(constante)=0`), desviación estándar `σ=√Var(X)`.

**Regla 68-95-99.7** de la normal. **Suma de gaussianas**: la suma de variables normales independientes sigue siendo gaussiana (con media y varianza combinadas). Estandarización: restar la media y dividir por σ para obtener media 0 y varianza 1.

## Momentos superiores

- **Skewness (asimetría)**: mide si la distribución está sesgada a un lado.
- **Kurtosis**: mide qué tan "pesadas" son las colas — trabajado con un ejemplo comparativo de dos juegos de apuestas (misma media/varianza, distinta forma), incluyendo el cálculo explícito de esperanza, varianza y asimetría para cada juego.
- Ejemplo motivacional: **lotería vs. seguro** — ambos productos financieros con esperanza similar pero momentos de orden superior opuestos (la lotería tiene alta varianza/asimetría positiva; el seguro protege contra colas pesadas).

## Cuantiles, boxplots y estimación de densidad

- **Cuantiles/percentiles**, con ejemplo de un anuncio de periódico.
- **Diagramas de caja (box-plots)**: construcción, IQR, `min(Q3+1.5·IQR, xmax)` como límite del bigote.
- **Estimación de densidad**: histogramas, **KDE** (Kernel Density Estimation), **violin plots**.
- **Gráficos Q-Q (quantile-quantile)**: para evaluar si los datos siguen una distribución normal.

## Distribuciones de más de una variable

- **Distribuciones conjuntas** (discretas y continuas), con ejemplos de tabla de conteo.
- **Distribuciones marginales**: se obtienen sumando/integrando sobre la otra variable.
- **Distribuciones condicionales**: discretas y continuas, con su fórmula.
- **Covarianza**: motivación paso a paso (¿cómo comparar dos variables? centrarlas, notar la tendencia conjunta), fórmula `Cov(X,Y)=E[(X-μx)(Y-μy)]`, ejemplos (edad vs. calificaciones, edad vs. siestas por día).
- **Matriz de covarianza** y **coeficiente de correlación** (versión normalizada de la covarianza, entre -1 y 1).
- **Distribución Gaussiana multivariada**: definición general y distribuciones condicionales de una gaussiana multivariada (clave para el filtro de Kalman de M7 — ver [[filtro-de-kalman]]).

## Fuentes

- [`M2_Procesos Estocasticos/e-mails/02_DesDist.pdf`](<../../M2_Procesos Estocasticos/e-mails/02_DesDist.pdf>)

## Ver también

[[fundamentos-de-probabilidad]], [[metodo-minimos-cuadrados]] (M7), [[filtro-de-kalman]] (M7), [[calidad-del-modelo-y-diseno-experimental]] (M7)
