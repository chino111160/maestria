---
tipo: entidad
modulo: [M5]
tags: [proyecto-final, redes-complejas, robustez, red-ucuenca, julia, trabajo-entregado]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Proyecto integrador M5: robustez de la red de datos de la Universidad de Cuenca

Proyecto final individual (autorizado) de Efraín Adolfo Alvarado Plascencia para el curso Redes Complejas (1217, profesor **Dr. Fabián Astudillo-Salinas**), entregado 2026-08-26. El proyecto más completo y metodológicamente riguroso del vault hasta ahora ingerido — aplica **todos** los algoritmos teóricos del módulo ([[../conceptos/busqueda-en-grafos-bfs-dfs|BFS/DFS]], [[../conceptos/caminos-minimos-dijkstra-floyd-warshall|Dijkstra/Floyd-Warshall]], [[../conceptos/deteccion-comunidades-louvain|Louvain]], [[../conceptos/k-means-para-comunidades-redes|K-means]], [[../conceptos/flujo-maximo-ford-fulkerson-edmonds-karp|Ford-Fulkerson/Edmonds-Karp]], [[../conceptos/teoria-de-percolacion|percolación]]) a un caso real de infraestructura crítica.

## El caso de estudio

Grafo reconstruido a partir de 34 diagramas técnicos institucionales (*weathermaps* + diagrama MPLS) de la red de datos de la Universidad de Cuenca: **177 nodos, 209 aristas**, simple/no dirigido/conexo, saneado de 61 inconsistencias de la transcripción original. 6 campus (Central, Balzay, Yanuncay, Hospitalidad, Paraíso, más sedes Museo y Centro Histórico) conectados por nube MPLS. Solo 17 de las 209 aristas cruzan frontera entre campus — topológicamente, "siete islas cosidas por un puñado de enlaces WAN".

Decisiones de modelado explícitas: 3 modelos de peso alternativos (saltos, latencia `α+β/c(u,v)`, carga `b(u,v)/c(u,v)`); capacidad estimada arista por arista donde no está documentada (solo 28/209 aristas tienen capacidad nominal explícita); **implementación propia desde cero** de BFS, DFS, Dijkstra (heap binario propio), Floyd-Warshall, Louvain, K-means, Tarjan (puentes/articulación), modelo de configuración, NMI/ARI, percolación, cascadas Motter-Lai y SIR — `Graphs.jl` solo para verificación cruzada.

## Estructura del análisis: 11 problemas en 5 fases

1. **Caracterización estructural** (P1 centralidades/puentes/articulación, P2 modelos nulos)
2. **Recorridos y comunidades** (P3 BFS/DFS, P4 Louvain + modularidad)
3. **Optimización** (P5 caminos mínimos con 3 pesos, P6 flujo máximo/corte mínimo, P7 localización de instalaciones)
4. **Percolación y robustez** (P8 percolación de nodos/enlaces, P9 cascadas Motter-Lai + epidemias SIR, P10 diagnóstico de puntos críticos vía índice compuesto)
5. **Rediseño** (P11: máximo 5 intervenciones topológicas, cuantificadas y comparadas contra alternativas ingenuas)

## Hallazgo principal

**Campus Paraíso** no tiene la redundancia *core*-agregación que el informe técnico institucional le atribuye: sus 35 equipos de acceso dependen de un único enlace de 1 Gbps (`CPAR-C10`→`ROUTER-CAMPUS-HUAYNA-CAPAC`) — el flujo máximo más bajo de la institución, y simultáneamente un par de puntos de articulación en serie. Confirma un patrón: los puntos críticos identificados por P10 (índice compuesto) coinciden con los señalados independientemente por P1 (centralidad), P6 (corte mínimo) y P8 (percolación) — cuatro caminos analíticos convergen en los mismos nodos.

**Paradoja robusto-frágil confirmada empíricamente**: la red resiste fallos aleatorios (`fc≈0.243`) pero colapsa ante ataques dirigidos (`fc≈0.023`) — instancia real del criterio de Molloy-Reed y la asimetría descrita en [[../conceptos/teoria-de-percolacion]].

**Cascadas (Motter-Lai)**: ningún nodo individual desencadena colapso >8.5% de equipos, pero medido en **capacidad** (no en equipos), 9 de 15 candidatos superan 20% de daño — la fragilidad es de conectividad, no de sobrecarga en cadena, salvo en nodos *core*/WAN que concentran capacidad.

## Propuesta de rediseño (P11) — 5 intervenciones, resultado cuantificado

| Intervención | Resuelve | Resultado |
|---|---|---|
| 1. Duplicar `CPAR-C10`→`ROUTER-HUAYNA-CAPAC` a 10 Gbps | Cuello de botella de Paraíso | Flujo máximo Paraíso: 1.000→10.000 Mbps (**+900%**) |
| 2. Nueva ruta Hospitalidad→Central | Punto de articulación | Puentes −1 |
| 3. Nueva ruta Consultorio Jurídico→Central | Mismo patrón | — |
| 4. Segunda ruta troncal Yanuncay | Único enlace de salida (11 equipos) | Puentes −1 |
| 5. Ruta alterna en Balzay | Mitigación de mayor tráfico | — |

Resultado agregado: puentes −2.1%, puntos de articulación −2.1%, distancia media −3.1%, eficiencia global +3.5%, robustez (AUC percolación) +3.7%. **Comparado explícitamente contra 2 alternativas ingenuas** (unir nodos de mayor grado; aristas aleatorias) — ambas "ganan" en métricas promedio (distancia, eficiencia) pero **ninguna resuelve Paraíso ni Hospitalidad**, porque optimizan agregados en vez de reparar modos de falla reales. Lección de ingeniería explícita en el informe: *"optimizar una métrica agregada no es lo mismo que reparar un modo de falla"*.

## Limitaciones declaradas (autocrítica explícita en el informe)

Capacidades no documentadas (181/209 enlaces) estimadas por heurísticas; sin datos de energía/espacio/licenciamiento; red tratada como estática (sin series de tiempo, no distingue cuello de botella permanente de pico de hora punta); percolación/cascada/SIR son promedios de muchas realizaciones; sin datos para calcular retorno económico de las intervenciones.

## Entregables

Informe técnico completo en LaTeX (`informe/informe.tex`/`.pdf`, ~2600 líneas), código reproducible en Julia y Python (`analisis/`, `codigo_base/`), dataset del grafo (`red_ucuenca_nodes/edges.csv`, `.graphml`, visor NOC interactivo `red_ucuenca_noc.html`), presentación en video con guion generado con asistencia de IA (declarado explícitamente en el informe). Material del módulo completo: `github.com/fabianastudillo/ComplexNetworks`.

## Fuentes

- `M5 Redes Complejas/ProyectoFinal/README.md`
- `M5 Redes Complejas/ProyectoFinal/informe/informe.tex` (introducción, sección P11, conclusiones)
- `M5 Redes Complejas/baseProyectoFinal/` — misma base de datos/plantilla del proyecto (carpeta previa/paralela)

## Ver también

[[../modulos/m5-redes-complejas]], [[../conceptos/teoria-de-percolacion]], [[../conceptos/flujo-maximo-ford-fulkerson-edmonds-karp]], [[../conceptos/deteccion-comunidades-louvain]], [[fabian-astudillo-salinas]], [[proyecto-ieee-24-bus]]
