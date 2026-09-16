---
tipo: concepto
modulo: [M5]
tags: [grafos, flujo-maximo, ford-fulkerson, edmonds-karp, corte-minimo, algoritmos, julia]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Flujo máximo: Ford-Fulkerson y Edmonds-Karp

Algoritmos de flujo máximo en redes del módulo [[../modulos/m5-redes-complejas|M5]] (Unidad 3). Base teórica de análisis de robustez y cuellos de botella en redes de infraestructura.

## Definición formal

Red de flujo `G=(V,E,c)`, `c:E→ℝ≥0`, fuente `s`, sumidero `t`. Un flujo `f` debe cumplir:
- **Restricción de capacidad**: `0 ≤ f(u,v) ≤ c(u,v)`
- **Conservación**: `Σv f(u,v) = Σv f(v,u)` para todo `u≠s,t`

Objetivo: maximizar `|f| = Σv f(s,v)`.

**Grafo residual `Gf`**: para cada arista `(u,v)∈E`, arista hacia adelante `cf(u,v)=c(u,v)-f(u,v)` y arista **inversa** `cf(v,u)=f(u,v)` (permite "deshacer" flujo ya enviado — esencial para corregir decisiones subóptimas). **Camino aumentante** = camino de `s` a `t` en `Gf` con `cf>0` en todas sus aristas. **Cuello de botella** `Δ = min cf(u,v)` sobre las aristas del camino.

## Ford-Fulkerson — el método general

1. `f(u,v)←0` para todas las aristas.
2. Construir `Gf`.
3. Buscar camino aumentante `p` de `s` a `t` en `Gf` (con DFS, por ejemplo). Si no existe → terminar.
4. `Δ ← min cf(u,v)` sobre `p`.
5. Actualizar `f(u,v)←f(u,v)+Δ`, `f(v,u)←f(v,u)-Δ`. Volver a 2.

Es un **método**, no un algoritmo específico: no fija cómo buscar el camino aumentante. Con capacidades **enteras** siempre termina (`|f|` crece ≥1 por iteración) en `O(E·|f*|)` — pseudopolinomial, puede ser exponencial en el tamaño de entrada. Con capacidades **irracionales** puede **no terminar** (contraejemplo de Zwick, 1995).

```julia
function ford_fulkerson(cap::Matrix{Int}, s::Int, t::Int)
    n = size(cap,1); flow = zeros(Int,n,n); max_flow = 0
    function dfs(u, t, visited, min_cap)
        u == t && return min_cap
        visited[u] = true
        for v in 1:n
            res = cap[u,v] - flow[u,v]
            if res > 0 && !visited[v]
                pushed = dfs(v, t, visited, min(min_cap, res))
                if pushed > 0
                    flow[u,v] += pushed; flow[v,u] -= pushed
                    return pushed
                end
            end
        end
        return 0
    end
    while true
        pushed = dfs(s, t, falses(n), typemax(Int))
        pushed == 0 && break
        max_flow += pushed
    end
    return max_flow, flow
end
```

## Edmonds-Karp — Ford-Fulkerson + BFS

Edmonds & Karp (1972): eligiendo siempre el camino aumentante **más corto** (mínimo número de aristas) vía **BFS**, la complejidad queda garantizada en `O(VE²)` **independiente de las capacidades**.

**Por qué funciona**: la distancia BFS `δf(s,v)` nunca decrece entre iteraciones (monotonía). Cada arista puede ser "crítica" (cuello de botella) a lo más `O(V)` veces → `O(VE)` aumentaciones totales × `O(E)` por BFS = `O(VE²)`.

```julia
function edmonds_karp(cap::Matrix{Int}, s::Int, t::Int)
    n = size(cap,1); flow = zeros(Int,n,n); max_flow = 0
    while true
        parent = fill(-1, n); parent[s] = s; queue = [s]
        while !isempty(queue) && parent[t] == -1
            u = popfirst!(queue)
            for v in 1:n
                res = cap[u,v] - flow[u,v]
                if res > 0 && parent[v] == -1
                    parent[v] = u; push!(queue, v)
                end
            end
        end
        parent[t] == -1 && break
        path_flow = typemax(Int); v = t
        while v != s; u = parent[v]; path_flow = min(path_flow, cap[u,v]-flow[u,v]); v = u; end
        v = t
        while v != s; u = parent[v]; flow[u,v] += path_flow; flow[v,u] -= path_flow; v = u; end
        max_flow += path_flow
    end
    return max_flow, flow
end
```

**Ejemplo adversarial para DFS puro**: red `s→A(100), s→B(100), A→B(1), A→t(100), B→t(100)`; DFS alternando caminos puede requerir 200 iteraciones (1 unidad c/u) donde BFS/Edmonds-Karp resuelve en 2.

## Teorema Max-Flow Min-Cut (Ford-Fulkerson, 1956)

`Flujo máximo |f*| = Capacidad del corte mínimo`. Equivalentes: (1) `f` es flujo máximo, (2) `Gf` no tiene camino aumentante, (3) existe un corte `(S,T)` con `cap(S,T)=|f|`.

**Corte** `(S,T)`: partición de `V` con `s∈S`, `t∈T`; `cap(S,T)=Σc(u,v)` para `u∈S,v∈T`. Al terminar el algoritmo, `S` = nodos alcanzables desde `s` en `Gf` final; las aristas saturadas de `S` a `T` son el corte mínimo — **los enlaces cuya eliminación desconecta la red al menor costo estructural**.

## Aplicaciones

- **Bipartite matching máximo**: fuente→trabajadores (cap 1)→tareas (cap 1)→sumidero; flujo máximo = matching máximo.
- **Conectividad de aristas**: mínimo número de aristas a remover para desconectar `s` de `t` = flujo máximo con todas las capacidades = 1.
- **Segmentación de imagen** (GrabCut/Graph Cuts): corte mínimo s-t separa primer plano de fondo.
- **Robustez de infraestructura**: el corte mínimo revela los enlaces más vulnerables en redes de energía/comunicaciones.
- **Flow betweenness centrality**: cuánto flujo pasa por cada nodo al maximizar flujo entre todos los pares.

## Comparación de algoritmos de flujo máximo

| Algoritmo | Estrategia | Complejidad | Capacidades irracionales |
|---|---|---|---|
| Ford-Fulkerson | DFS/cualquier camino | O(E·\|f*\|) | Puede no terminar |
| Edmonds-Karp | BFS (camino más corto) | O(VE²) | Siempre termina |
| Dinic | Grafo de nivel + bloqueo | O(V²E) | Siempre termina |
| Push-Relabel | Pre-flujo + altura | O(V²√E) | Siempre termina |

## Fuentes

- `M5 Redes Complejas/teoria/Algoritmo de Ford-Fulkerson — Redes Complejas — Universidad de Cuenca.html`
- `M5 Redes Complejas/teoria/Algoritmo de Edmonds-Karp — Redes Complejas — Universidad de Cuenca.html`

## Ver también

[[busqueda-en-grafos-bfs-dfs]], [[caminos-minimos-dijkstra-floyd-warshall]], [[teoria-de-percolacion]], [[../entidades/proyecto-flujo-maximo-ff-ek]]
