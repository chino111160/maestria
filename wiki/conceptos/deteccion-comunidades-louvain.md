---
tipo: concepto
modulo: [M5]
tags: [grafos, comunidades, louvain, modularidad, julia]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Detección de comunidades: algoritmo de Louvain

Método estándar de facto para detección de comunidades en redes del módulo [[../modulos/m5-redes-complejas|M5]] (Unidad 3). Escala a grafos de millones de nodos. Encontrar la partición óptima es **NP-difícil**; Louvain es una heurística greedy eficiente.

## Modularidad Q — función objetivo

```
Q = 1/2m · Σᵢⱼ [Aᵢⱼ − kᵢkⱼ/2m] · δ(cᵢ,cⱼ)
```

`m`=nº de aristas, `Aᵢⱼ`=1 si hay arista, `kᵢ`=grado del nodo `i`, `δ(cᵢ,cⱼ)`=1 si `i,j` están en la misma comunidad. Compara la densidad de aristas interna con la esperada en un grafo aleatorio con los mismos grados (modelo nulo `kᵢkⱼ/2m`, probabilidad de arista en un Erdős–Rényi con esos grados). `Q∈[-1,1]`; en la práctica `Q>0.3` indica estructura de comunidad significativa.

## Dos fases

**Fase 1 (optimización local)**: cada nodo empieza en su propia comunidad. Para cada nodo `i`, evaluar la ganancia `ΔQ` de moverlo a la comunidad de cada vecino; mover al de mayor `ΔQ` (solo si `ΔQ>0`); repetir hasta que ningún movimiento mejore `Q`. `ΔQ` depende solo de la vecindad de `i` — no requiere recalcular todo el grafo, lo que hace Louvain eficiente.

**Fase 2 (agregación)**: cada comunidad de la Fase 1 se convierte en un **super-nodo**; las aristas entre comunidades se vuelven aristas ponderadas entre super-nodos (`peso(C1,C2)` = nº de aristas entre `C1` y `C2`); las aristas internas se vuelven self-loops (peso = 2× aristas internas). Se repite Fase 1 sobre el grafo reducido — produce una **jerarquía de comunidades** (dendrograma).

## Complejidad y propiedades

`O(n log n)` empírico en redes dispersas (vs. Girvan-Newman `O(m²n)`, Label Propagation `O(m)` inestable, Infomap `O(m)` pero complejo). **No determinístico** (el orden de nodos afecta el resultado), **sin parámetros** (no requiere fijar K, a diferencia de [[../conceptos/modelos-de-clasificacion-y-regresion|K-means]]), con **límite de resolución**: no detecta comunidades más pequeñas que `√(2m)`.

**Leiden (2019)** mejora Louvain agregando una fase de refinamiento que garantiza comunidades internamente bien conectadas (Louvain puede producir comunidades desconectadas internamente); recomendado para proyectos nuevos.

```julia
function louvain(g_orig)
    g = g_orig; n = length(g); comm = collect(1:n); history = []
    while true
        m = total_weight(g)
        phase1!(g, comm, m)          # optimización local greedy
        push!(history, copy(comm))
        g_new, _ = phase2(g, comm)   # agregación en super-nodos
        length(g_new) == length(g) && break
        g = g_new; comm = collect(1:length(g))
    end
    return history
end
```

`Graphs.jl` + `CommunityDetection.jl`: `community_detection_louvain(g)` retorna `assignments` y `modularity`.

## Aplicaciones

Twitter/X (echo chambers, grupos políticos), proteómica (módulos funcionales en redes PPI), recomendación (Netflix/Spotify: comunidades de gusto similar), ciberseguridad (clusters de IPs maliciosas/botnets), transporte (zonas funcionales de una ciudad), finanzas (fraude/evasión coordinada).

## Fuentes

- `M5 Redes Complejas/teoria/Algoritmo de Louvain — Redes Complejas — Universidad de Cuenca.html`

## Ver también

[[busqueda-en-grafos-bfs-dfs]], [[../conceptos/modelos-de-clasificacion-y-regresion]], [[teoria-de-percolacion]], [[../entidades/synchrocity-algoritmos-m5]]
