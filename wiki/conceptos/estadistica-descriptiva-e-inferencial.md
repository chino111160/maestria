---
tipo: concepto
modulo: [M1]
tags: [estadistica-descriptiva, inferencia-estadistica, estimadores]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Estadística descriptiva e inferencia estadística

## Estadística descriptiva

Técnicas numéricas y gráficas para describir/analizar un conjunto de datos (la **muestra**, no la población — para extrapolar a la población hace falta estadística inferencial).

**Métodos gráficos**: histogramas, diagramas de caja, diagramas de hoja y tallo, gráfica de puntos.

**Medidas numéricas de localización**:
- **Media**: `x̄ = (1/n)·Σxᵢ`. Sensible a valores extremos.
- **Mediana**: valor central (promedio de los dos centrales si n es par); **insensible a valores apartados** — en un ejemplo con datos `7.6...20.4`, la media (11.61) es mayor que la mediana (10.05) por la influencia de 3 valores altos.

**Medidas de variabilidad**: rango (máx-mín, depende solo de 2 observaciones), **varianza** `s² = Σ(xᵢ-x̄)²/(n-1)`, desviación estándar `s=√s²`.

## Gráficas de caja (boxplot)

Construcción: escala horizontal → rectángulo entre cuarto inferior y superior (ancho = `fs`) → línea/símbolo en la mediana (su posición relativa indica asimetría) → "bigotes" hacia las observaciones extremas no-atípicas.

**Valores apartados**: a más de `1.5·fs` del cuarto más cercano = atípico; a más de `3·fs` = **extremo**, si no = **moderado**. Las gráficas de caja **comparativas** (lado a lado) revelan similitudes/diferencias entre 2+ conjuntos de la misma variable.

## Principios de inferencia estadística

Objetivo: obtener conclusiones sobre un parámetro poblacional `θ` a partir de datos muestrales. **Estimación puntual**: seleccionar un solo número que represente un valor sensible de `θ`.

- **Estimadores insesgados**: su distribución está centrada en el valor verdadero de `θ`.
- **Estimadores de varianza mínima**: entre dos estimadores insesgados, el de menor dispersión alrededor del valor verdadero es preferible.

### Dos métodos constructivos de estimación puntual

1. **Método de momentos**: se igualan los momentos muestrales con los momentos poblacionales correspondientes y se resuelve para los parámetros. Ejemplos trabajados: parámetro `λ` de una distribución exponencial (`λ̂=1/x̄`); parámetros de una binomial negativa generalizada ajustada a datos reales de goles en 420 juegos de hockey.
2. **Método de máxima verosimilitud** — tema asignado como investigación propia del estudiante (Trabajo 3), ver [[metodo-de-maxima-verosimilitud]].

## Fuentes

- [`M1_Sistemas de Investigacion/C4_Tipos y Enfoques de Investigación.pdf`](<../../M1_Sistemas de Investigacion/C4_Tipos y Enfoques de Investigación.pdf>) (sesiones 7-9)

## Ver también

[[muestreo-y-tamano-de-muestra]], [[metodo-de-maxima-verosimilitud]], [[metodo-minimos-cuadrados]] (M7 — otro estimador puntual, mínimos cuadrados)
