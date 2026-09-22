---
tipo: concepto
modulo: [M5]
tags: [grafos, bfs, dfs, algoritmos, julia]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Búsqueda en grafos: BFS y DFS

Fundamentos de recorrido de grafos del módulo [[../modulos/m5-redes-complejas|M5]] (Unidad 3, Posgrado Universidad de Cuenca). Ambos son `O(V+E)` en tiempo; difieren en estructura de datos y en qué garantizan.

## BFS (Breadth-First Search)

Explora **por niveles** desde una fuente `s`, usando una **cola FIFO**. Garantiza `d(s,v)` = distancia mínima en **número de aristas** (solo válido en grafos **no ponderados** — para pesos usar [[caminos-minimos-dijkstra-floyd-warshall]]).

**Algoritmo**: marcar `s` visitado, `d[s]=0`, encolar `s`; mientras la cola no esté vacía, desencolar `u`, para cada vecino `v` no visitado: marcar, `d[v]=d[u]+1`, encolar. Reconstrucción de camino vía `parent[v]`.

**Complejidad**: `O(V+E)` tiempo, `O(V)` espacio (cola puede llegar a tener V nodos).

**Aplicaciones**: camino mínimo no ponderado, grados de separación en redes sociales, web crawling por niveles, detección de grafos **bipartitos** (2-coloreo, conflicto si un vecino repite color), **componentes conexas**, closeness centrality (`C(v)=(n-1)/Σd(v,u)`), base de [[flujo-maximo-ford-fulkerson-edmonds-karp|Edmonds-Karp]] y de [[teoria-de-percolacion]] (mide el tamaño del componente gigante).

```julia
function bfs_distances(g, start)
    dist = fill(-1, length(g)); dist[start] = 0
    queue = [start]
    while !isempty(queue)
        u = popfirst!(queue)
        for v in g[u]
            if dist[v] == -1
                dist[v] = dist[u] + 1
                push!(queue, v)
            end
        end
    end
    return dist
end
```

## DFS (Depth-First Search)

Explora **en profundidad** antes de retroceder (backtrack), usando una **pila LIFO** (o recursión). Colorea nodos BLANCO→GRIS (en progreso, con tiempo de descubrimiento `d[v]`)→NEGRO (completado, `f[v]`). **No** garantiza camino mínimo.

**Teorema del paréntesis**: para cualquier par `u,v`, los intervalos `[d[u],f[u]]` y `[d[v],f[v]]` están anidados o son disjuntos — nunca se cruzan parcialmente.

**Clasificación de aristas** (grafos dirigidos): *tree* (descubre un nodo nuevo), *back* (hacia un ancestro GRIS → indica **ciclo**), *forward* (hacia un descendiente NEGRO), *cross* (sin relación de ancestro). En grafos no dirigidos solo existen tree y back edges.

**Aplicaciones clave**:
- **Detección de ciclos**: existe ciclo ⟺ DFS encuentra una back-edge.
- **Orden topológico** (solo DAG): orden inverso de los tiempos de finalización `f[v]`. Usado en resolución de dependencias (compiladores, npm/pip).
- **Componentes fuertemente conexas (SCC)**: algoritmo de **Kosaraju** (2 pasadas DFS: en `G` y en `Gᵀ` ordenado por `f[v]`) o **Tarjan** (1 pasada con `lowlink`).
- **Articulation points** (nodos cuya remoción desconecta el grafo) y **puentes** (aristas cuya remoción desconecta), vía `d[v]`/`low[v]`.
- Backtracking (Sudoku, N-reinas), resolución de laberintos.

```julia
function has_cycle(g, n)  # DFS iterativo, evita stack overflow
    color = zeros(Int, n)
    for s in 1:n
        color[s] != 0 && continue
        stack = [(s, 1)]; color[s] = 1
        while !isempty(stack)
            v, idx = stack[end]
            if idx > length(g[v])
                pop!(stack); color[v] = 2
            else
                stack[end] = (v, idx+1)
                u = g[v][idx]
                color[u] == 1 && return true  # back-edge → ciclo
                if color[u] == 0
                    color[u] = 1; push!(stack, (u, 1))
                end
            end
        end
    end
    return false
end
```

## Cuándo usar cada uno

| Necesitas | Usa |
|---|---|
| Camino más corto sin pesos, bipartito, componentes conexas | BFS |
| Ciclos, orden topológico, SCC, articulation points/puentes | DFS |
| Grafo muy profundo y poco ramificado (menos memoria) | DFS |
| Grafo muy ancho con pocas capas | BFS |

`Graphs.jl` ofrece ambos de forma optimizada: `bfs_tree`, `gdistances`, `dfs_tree`, `is_cyclic`, `strongly_connected_components`.

## Fuentes

- `M5_Redes Complejas/teoria/BFS — Redes Complejas — Universidad de Cuenca.html`
- `M5_Redes Complejas/teoria/DFS — Redes Complejas — Universidad de Cuenca.html`

## Ver también

[[caminos-minimos-dijkstra-floyd-warshall]], [[flujo-maximo-ford-fulkerson-edmonds-karp]], [[teoria-de-percolacion]], [[deteccion-comunidades-louvain]], [[../entidades/synchrocity-algoritmos-m5]]
