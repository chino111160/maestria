---
tipo: entidad
modulo: [M5]
tags: [julia, deteccion-de-anomalias, botnets, sir, centralidad, louvain, trabajo-entregado]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Proyecto Julia — detección de anomalías y botnets en redes (Unidad 2)

Serie progresiva de 11 scripts Julia (`julia/Proyecto_Unidad2/proyecto_redes5.jl` a `proyecto_redes15.jl`, numerados por versión) que construyen incrementalmente un pipeline completo de análisis de seguridad de redes sobre `LightGraphs`/`Graphs.jl`, aplicando directamente las herramientas teóricas de [[../modulos/m5-redes-complejas|M5]]. Complementa (sin depender de) la carpeta vendorizada `Deteccion de Anomalias/` del vault.

## Pipeline (partes acumuladas de v5 a v15)

1. **Centralidad**: degree, betweenness (propia, vía BFS) y PageRank implementados desde cero.
2. **Detección de anomalías por z-score**: score compuesto `0.5·betweenness + 0.3·degree + 0.2·pagerank`; umbrales adaptativos (advertencia `z>1.8`, crítico `z>2.5`).
3. **Simulación epidémica SIR**: propagación estocástica (`β=0.3, γ=0.1, R₀=3.0`) sobre el grafo, con y sin **intervención de cuarentena** (elimina las aristas salientes del nodo infectado de mayor out-degree en un paso dado) — compara pico de infectados, tasa de ataque final `|R|/n` y % de reducción lograda por la cuarentena.
4. **Resiliencia**: puntos de articulación (DFS con `low[]`/`disc[]`, implementación propia del criterio de Tarjan) y análisis de impacto de remover el nodo de mayor betweenness (¿fragmenta la red?).
5. **Coeficientes de clustering** (local y global) y conteo de triángulos.
6. **Puentes y 2-conectividad** (P12).
7. **Detección de bots**: comparación degree vs. clustering coefficient — nodos con alto grado pero clustering casi nulo son sospechosos de comportamiento automatizado.
8. **Louvain + detección de bots** (P14): usa comunidades para identificar grupos de nodos con comportamiento coordinado anómalo.
9. **Sistema de alertas** para detección de botnets, integrando las señales anteriores.

Si no encuentra un dataset real en la ruta configurada (`m5rc/Deteccion de Anomalias/dataset`), genera automáticamente un grafo de ejemplo de una red corporativa (firewall/routers/servidores/hosts/IoT) para que el pipeline sea siempre ejecutable — deliberadamente resiliente a la ausencia de datos.

## Enunciado

Estos scripts resuelven la práctica de `proyecto-Unidad1.pdf` (mismas partes, red de 20 nodos y preguntas P1–P15). El enunciado, su verificación y el informe que la aplica a tráfico real de IoT-23 están en [[practica-deteccion-anomalias-botnets-m5]].

## Complementa

- `julia/ejemplos_1/informe_red_social.md`: aplicación de las mismas métricas de centralidad + Louvain sobre el dataset real **SNAP Facebook combined** (4,038 nodos, 87,887 aristas, 19 componentes, componente gigante de 4,015 nodos, 58 comunidades detectadas, modularidad 0.8134 — estructura de "burbujas sociales" muy marcada).

## Relevancia

Ejercicio de aplicación práctica de [[../conceptos/busqueda-en-grafos-bfs-dfs|BFS]] (centralidad, SIR), [[../conceptos/deteccion-comunidades-louvain|Louvain]] y análisis de resiliencia estructural a ciberseguridad (detección de botnets) — mismo dominio conceptual que la carpeta institucional `Deteccion de Anomalias/` (vendorizada, no ingerida en detalle) pero con implementaciones propias desde cero, sirviendo de referencia didáctica de cómo se programan estos algoritmos sin librerías de alto nivel.

## Fuentes

- `M5_Redes Complejas/julia/Proyecto_Unidad2/proyecto_redes5.jl` (versión base, íntegramente leída)
- `M5_Redes Complejas/julia/Proyecto_Unidad2/proyecto_redes6.jl` … `proyecto_redes15.jl` (progresión incremental, secciones identificadas por encabezado)
- `M5_Redes Complejas/julia/ejemplos_1/informe_red_social.md`

## Ver también

[[../modulos/m5-redes-complejas]], [[../conceptos/busqueda-en-grafos-bfs-dfs]], [[../conceptos/deteccion-comunidades-louvain]], [[../conceptos/teoria-de-percolacion]]
