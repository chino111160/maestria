---
tipo: concepto
modulo: [M5]
tags: [grafos, dijkstra, floyd-warshall, caminos-minimos, algoritmos, julia]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Caminos mínimos: Dijkstra y Floyd-Warshall

Algoritmos de camino más corto en grafos ponderados del módulo [[../modulos/m5-redes-complejas|M5]] (Unidad 3). Complementan a [[busqueda-en-grafos-bfs-dfs|BFS]] (que solo resuelve el caso no ponderado).

## Dijkstra — fuente única, pesos ≥ 0

Edsger Dijkstra (1956). Dado `G=(V,E,w)` con `w:E→ℝ≥0` y fuente `s`, calcula `d(s,v)` = distancia mínima a cada nodo.

**Operación de relajación**: `if d[u]+w(u,v) < d[v] then d[v] ← d[u]+w(u,v)`.

**Invariante clave**: al extraer `u` de la cola de prioridad (menor `d[u]`), esa distancia es **definitiva** — ningún camino futuro puede mejorarla porque todos los pesos son `≥0`. Esto es exactamente lo que falla con pesos negativos (un camino más largo podría, vía una arista negativa, resultar más corto) — en ese caso usar Bellman-Ford.

**Algoritmo**: inicializar `d[s]=0`, `d[v]=∞`; extraer mínimo de la cola de prioridad `Q`; relajar todos los vecinos; repetir. Reconstrucción vía `prev[v]`.

**Complejidad**: con heap binario `O((V+E) log V)`; con arreglo simple `O(V²)` (mejor para grafos densos); con heap de Fibonacci `O(E+V log V)` (óptimo teórico).

```julia
using DataStructures
function dijkstra(adj::Vector{Vector{Tuple{Int,Float64}}}, s::Int)
    n = length(adj); d = fill(Inf, n); prev = fill(-1, n); d[s] = 0.0
    pq = PriorityQueue{Int,Float64}(); enqueue!(pq, s => 0.0)
    while !isempty(pq)
        u = dequeue!(pq)
        for (v, w) in adj[u]
            alt = d[u] + w
            if alt < d[v]
                d[v] = alt; prev[v] = u; pq[v] = alt
            end
        end
    end
    return d, prev
end
```

**Aplicaciones**: GPS/Google Maps, protocolo **OSPF** (routers ejecutan Dijkstra sobre el Link State Database para llenar la tabla de enrutamiento), **betweenness centrality** (caminos más cortos entre todos los pares: `O(V·(V+E) log V)` ejecutando Dijkstra desde cada nodo), rutas de mínima energía en redes metabólicas.

## Floyd-Warshall — todos los pares, admite pesos negativos

Robert Floyd (1962). Programación dinámica: `D(k)[i][j]` = distancia mínima de `i` a `j` usando solo `{1,...,k}` como intermediarios posibles.

**Recurrencia**: `D(k)[i][j] = min(D(k-1)[i][j], D(k-1)[i][k] + D(k-1)[k][j])` — ¿pasar por `k` mejora el camino, o no? Triple bucle `k,i,j`, `O(1)` por celda → `O(V³)` total, `O(V²)` espacio (in-place con una sola matriz, más `pred[i][j]` para reconstrucción).

**Detección de ciclos negativos**: si `D[i][i] < 0` para algún `i` tras ejecutar el algoritmo, existe un ciclo negativo que pasa por `i` (Dijkstra no puede hacer esto).

```julia
function floyd_warshall(W::Matrix{Float64})
    n = size(W, 1); D = copy(W); pred = fill(0, n, n)
    for i in 1:n, j in 1:n
        i != j && D[i,j] < Inf && (pred[i,j] = i)
    end
    for k in 1:n, i in 1:n
        D[i,k] == Inf && continue
        for j in 1:n
            alt = D[i,k] + D[k,j]
            if alt < D[i,j]
                D[i,j] = alt; pred[i,j] = pred[k,j]
            end
        end
    end
    return D, pred
end
```

**Aplicaciones**: tablas de enrutamiento completas en redes pequeñas, "número de Erdős"/grados de separación, detección de arbitraje en forex (ciclos negativos en tipos de cambio log-transformados), betweenness centrality vía la matriz `D` completa, diámetro de red (`max D[i][j]`) y eficiencia global.

## Comparación y regla de selección

| Algoritmo | Complejidad | Pesos | Pesos neg. | Ciclos neg. | Uso típico |
|---|---|---|---|---|---|
| BFS | O(V+E) | uniformes | no | no | redes no ponderadas |
| Dijkstra | O((V+E) log V) | ≥0 | no | no | GPS, OSPF |
| Bellman-Ford | O(V·E) | cualquiera | sí | detecta | costos negativos |
| Floyd-Warshall | O(V³) | cualquiera | sí | detecta | todos los pares, V pequeño (≲1000-5000) |
| A* | O(E) mejor caso | ≥0 | no | no | GPS con heurística |

Regla práctica: **pesos uniformes** → BFS; **pesos ≥0, una fuente** → Dijkstra (redes reales dispersas `E≈O(V)` → preferir heap); **pesos negativos** → Bellman-Ford; **todos los pares y grafo denso/pequeño** → Floyd-Warshall; **heurística geográfica disponible** → A*.

## Fuentes

- `M5_Redes Complejas/teoria/Algoritmo de Dijkstra — Redes Complejas — Universidad de Cuenca.html`
- `M5_Redes Complejas/teoria/Algoritmo de Floyd-Warshall — Redes Complejas — Universidad de Cuenca.html`

## Ver también

[[busqueda-en-grafos-bfs-dfs]], [[flujo-maximo-ford-fulkerson-edmonds-karp]], [[teoria-de-percolacion]], [[../entidades/synchrocity-algoritmos-m5]]
