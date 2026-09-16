---
tipo: concepto
modulo: [M3]
tags: [programacion-lineal, simplex, dualidad, sensibilidad]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Programación lineal: simplex, dualidad y sensibilidad

Capítulo 4 de M3 (119 slides) — tratamiento clásico de PL estilo Hillier & Lieberman, con el ejemplo prototipo recurrente **Wyndor Glass Co.** (mezcla de producto: 2 plantas, 2 productos, maximizar ingreso sujeto a capacidad de planta).

## Forma estándar

```
Maximizar Z = c1x1+...+cnxn
s.a.  ai1x1+...+ainxn ≤ bi  (i=1..m),  xj≥0
```

Toda restricción `≥` se convierte multiplicando por -1; toda restricción de igualdad se puede descomponer en dos de desigualdad. `m` ecuaciones en `n` variables de decisión.

## Wyndor Glass Co. (ejemplo prototipo)

`x1`=lotes de producto 1/semana, `x2`=lotes de producto 2/semana. `max Z=3x1+5x2` sujeto a `x1≤4`, `2x2≤12`, `3x1+2x2≤18`. Óptimo gráfico: `Z=36` en el vértice `(2,6)`.

## Definiciones geométricas clave

Hiperplano, **conjunto convexo**, **poliedro/politopo convexo**, **punto extremo (vértice)**, **base**. Teorema fundamental de PL: si existe una solución óptima, existe una en un vértice (Solución Factible En Vértice, **FEV**).

## Método símplex

**Perspectiva geométrica**: parte de una FEV inicial (usualmente el origen `(0,0)`), se mueve a lo largo de aristas hacia FEVs adyacentes que mejoran `Z`, hasta que ninguna arista adyacente mejora (prueba de optimalidad). Trabajado paso a paso sobre Wyndor: `(0,0)→(0,6)→(2,6)`, `Z: 0→30→36`.

**Perspectiva algebraica**: se agregan **variables de holgura** para convertir `≤` en `=` (forma aumentada); una variable de holgura en 0 significa que esa restricción está activa (la solución está exactamente sobre esa frontera). La función objetivo se reescribe como ecuación (renglón 0). Para **minimización**: se invierten los roles de coeficientes positivos/negativos en el renglón 0.

**6 conceptos clave**: soluciones FEV como únicas candidatas examinadas · estructura iterativa (inicialización → iteración → prueba de parada) · el origen como punto de partida preferido · moverse solo entre FEVs adyacentes (eficiencia computacional) · criterio de selección de arista (mayor tasa de mejora) · prueba de optimalidad (ninguna arista adyacente mejora `Z`).

## Dualidad

Todo problema **primal** tiene un problema **dual** asociado, formado transponiendo filas/columnas del primal (variables duales `y1,...,ym`, una por cada restricción primal). **Teorema D1**: el dual del dual es el primal. Relaciones primal-dual simétricas cuando el primal está en forma estándar.

## Principio de descomposición

Para problemas con muchas variables/restricciones que se dividen en bloques independientes salvo por restricciones de acoplamiento compartidas (ej. una empresa con 2 fábricas produciendo distintos productos, acopladas por un recurso compartido) — se resuelve iterativamente usando los puntos extremos de cada subproblema.

## Análisis de sensibilidad (post-óptimo)

5 tipos de cambios de parámetros a analizar tras encontrar el óptimo: cambios en `bᵢ` (recursos disponibles), cambios en `cⱼ` (coeficientes de costo/beneficio), entre otros. **Precio sombra**: valor marginal de una unidad adicional de un recurso — positivo si la restricción está activa (recurso escaso y valioso); si la restricción tiene excedente (no está en la frontera de la solución óptima), el precio sombra es 0. Ejemplo trabajado: en Wyndor, `c1=3` puede variar dentro de cierto rango sin cambiar la solución óptima (análisis de rango de optimalidad).

## Programación cuadrática

`min (1/2)xᵀDx + cᵀx` sujeto a restricciones lineales, con `D` matriz positiva (semi)definida. Se resuelve vía la **función de Lagrange** — el sistema de ecuaciones resultante (condiciones de primer orden) tiene solución única bajo las condiciones apropiadas.

## Fuentes

- [`M3 Matematicas Avanzadas/Matemáticas Avanzadas_Cap4.pptx`](<../../M3 Matematicas Avanzadas/Matemáticas Avanzadas_Cap4.pptx>) (119 slides)

## Ver también

[[fundamentos-de-optimizacion]], [[programacion-entera-y-modelado-logico]], [[optimizacion-no-lineal-y-convexa]]
