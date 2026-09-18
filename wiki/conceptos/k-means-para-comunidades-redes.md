---
tipo: concepto
modulo: [M5]
tags: [grafos, k-means, clustering, embedding-espectral, julia]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# K-means para detección de comunidades en redes

Versión del algoritmo K-means dictada en [[../modulos/m5-redes-complejas|M5]] (Unidad 3), con foco en su aplicación a grafos vía **embedding espectral** (spectral clustering) — complementa la versión general ya cubierta en [[../conceptos/modelos-de-clasificacion-y-regresion|M4]] (mismas fórmulas: `d²(x,μ)=Σ(xⱼ-μⱼ)²`, `J=ΣΣ‖xᵢ-μₖ‖²`, K-means++, método del codo).

## Pipeline: grafo → embedding → K-means → comunidades

1. **Embedding del grafo**: convertir nodos en vectores — `node2vec` (random walks), Laplaciano espectral, o matriz de adyacencia directa.
2. **Aplicar K-means** sobre los vectores de embedding (una fila por nodo), con `K` = número de comunidades esperadas.
3. **Interpretar clusters**: cada cluster resultante = una comunidad del grafo.

Ventaja: escalable a millones de nodos (implementaciones eficientes). Limitación: requiere elegir `K` a priori (a diferencia de [[deteccion-comunidades-louvain]]) y no detecta jerarquías automáticamente.

## Clustering espectral en Julia

```julia
using Graphs, Clustering, LinearAlgebra

g = smallgraph(:karate)          # grafo de ejemplo (Zachary Karate Club, 34 nodos)
A = adjacency_matrix(g)
D = Diagonal(vec(sum(A, dims=2)))          # grados
D_inv = Diagonal(1 ./ sqrt.(D.diag))
L_norm = I - D_inv * A * D_inv             # Laplaciano normalizado

K = 3
vals, vecs = eigen(Matrix(L_norm))
embedding = vecs[:, 1:K]                   # n×K primeros eigenvectores

resultado = kmeans(embedding', K; init=:kmpp)
comunidades = resultado.assignments        # etiqueta de comunidad por nodo
```

Este pipeline (Laplaciano → eigenvectores → K-means) es el método estándar de **spectral clustering** para comunidades.

## Convención de forma en Clustering.jl

`Clustering.jl` espera datos en formato **d×n** (columnas = puntos), a diferencia del formato n×d (filas = puntos) usado en implementaciones manuales — transponer con `X'`. Acepta `nstart` para ejecutar múltiples corridas y quedarse con la de menor WCSS.

## Ver también

[[../conceptos/modelos-de-clasificacion-y-regresion]] (K-means genérico, M4), [[deteccion-comunidades-louvain]], [[busqueda-en-grafos-bfs-dfs]], [[../entidades/synchrocity-algoritmos-m5]]

## Fuentes

- `M5 Redes Complejas/teoria/Algoritmo K-means — Redes Complejas — Universidad de Cuenca.html`
