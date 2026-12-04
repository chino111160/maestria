---
tipo: modulo
modulo: [M5]
tags: [teoria-de-grafos, redes-complejas, deteccion-de-anomalias, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-04
fuentes: 9
estado: completo
---

# M5 — Redes Complejas

Fuente cruda: [`../../M5_Redes Complejas/`](<../../M5_Redes Complejas/>)

Curso del **Dr. Fabián Astudillo-Salinas**. Teoría de grafos aplicada mediante 9 páginas teóricas interactivas (formato Gamma/web, Universidad de Cuenca) con implementaciones completas en Julia: BFS/DFS, Dijkstra/Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means sobre grafos, Louvain, teoría de percolación. Módulo con la conexión más directa y explícita con la tesis del usuario: 6 de los algoritmos fueron aplicados **directamente como estudios de factibilidad de la arquitectura de tesis SynchroCity**, y el proyecto final analiza la robustez de la red de datos real de la universidad.

## Fuentes ingeridas

- [x] `teoria/*.html` (9 páginas): BFS, DFS, Algoritmo de Dijkstra, Algoritmo de Floyd-Warshall, Algoritmo de Ford-Fulkerson, Algoritmo de Edmonds-Karp, Algoritmo de Louvain, Algoritmo K-means, Teoría de Percolación → [[../conceptos/busqueda-en-grafos-bfs-dfs]], [[../conceptos/caminos-minimos-dijkstra-floyd-warshall]], [[../conceptos/flujo-maximo-ford-fulkerson-edmonds-karp]], [[../conceptos/deteccion-comunidades-louvain]], [[../conceptos/k-means-para-comunidades-redes]], [[../conceptos/teoria-de-percolacion]]
- [x] `ProyectoFinal/` (+ `baseProyectoFinal/`) — capstone individual: robustez de la red de datos de la Universidad de Cuenca (177 nodos/209 aristas), 11 problemas en 5 fases → [[../entidades/proyecto-red-ucuenca]]
- [x] `IEEE 24-bus/` — planeamiento de expansión de transmisión eléctrica + análisis de red compleja (BFS, centralidad de Brandes) → [[../entidades/proyecto-ieee-24-bus]]
- [x] `julia/Proyecto_Unidad2/` (11 scripts) + `julia/ejemplos_1/informe_red_social.md` — detección de anomalías/botnets y análisis del grafo social Facebook (SNAP) → [[../entidades/proyecto-julia-deteccion-anomalias-redes]]
- [x] `Deteccion de Anomalias/documentos/proyecto-Unidad1.pdf` (enunciado de la práctica de la Unidad 1; la copia idéntica que había en la raíz de M5 está en `reciclaje/` desde el 2026-12-04) y `Detecccion de botnets.pdf` (informe con IoT-23, Mirai, 1 M de flujos) (2026-12-03) — PDF escaneados, leídos como imágenes; el enunciado se verificó con NetworkX y tiene dos errores en sus salidas esperadas → [[../entidades/practica-deteccion-anomalias-botnets-m5]]
- [x] `Djikstra sombras digitales/`, `Floyd Warshall sombra digital/`, `Ford-Fulkerson vs. Edmonds-Karp/`, `K means sombra digital/`, `louvain sombras digitales/`, `louvain sombra digital/`, `teoria de la percolacion/` — los 6 informes SynchroCity → [[../entidades/synchrocity-algoritmos-m5]]

## Fuentes de referencia (no ingeridas en detalle)

- `Deteccion de Anomalias/` — su `.venv` y los 4 zip de M5 que repetían su carpeta (`Deteccion de Anomalias.zip`, `IEEE 24-bus.zip`, `ProyectoFinal.zip`, `Ford-Fulkerson vs. Edmonds-Karp.zip`) están en `reciclaje/` desde el 2026-12-04. Es un **repositorio git propio vendorizado, evitado deliberadamente** por instrucción de CLAUDE.md (no recursar/globbear). Tema similar ya cubierto de forma autocontenida por [[../entidades/proyecto-julia-deteccion-anomalias-redes]].
- `iot_23_datasets_small/` — dataset IoT-23 de tráfico malicioso IoT (Stratosphere Lab). Desde el 2026-12-04 solo quedan las capturas que usan el código y los informes: **34-1** (`Deteccion de Anomalias/redes_complejas/Construccion_Completo2_RF.ipynb` y el informe de botnets) y **1-1** (opción B del enunciado). Las otras 21 (~47 GB, entre ellas 39-1, 43-1, 17-1 y 33-1) están en `reciclaje/` y son públicas, así que se pueden volver a bajar.
- `julia/ComplexNetworks/` — clon del repositorio del profesor (`github.com/fabianastudillo/ComplexNetworks`), material fuente del curso, no recorrido en detalle (ya cubierto por las páginas de teoría).
- `video/Presentacion.mp4` — grabación de la exposición oral del proyecto final (ver [[../entidades/proyecto-red-ucuenca]]).

## Conceptos generados

- [[../conceptos/busqueda-en-grafos-bfs-dfs]] — BFS (niveles, camino mínimo no ponderado), DFS (ciclos, orden topológico, SCC, puentes/articulación)
- [[../conceptos/caminos-minimos-dijkstra-floyd-warshall]] — Dijkstra (fuente única, pesos≥0), Floyd-Warshall (todos los pares, admite negativos)
- [[../conceptos/flujo-maximo-ford-fulkerson-edmonds-karp]] — método general, BFS garantiza O(VE²), teorema Max-Flow Min-Cut
- [[../conceptos/deteccion-comunidades-louvain]] — modularidad Q, fases optimización/agregación
- [[../conceptos/k-means-para-comunidades-redes]] — embedding espectral, spectral clustering
- [[../conceptos/teoria-de-percolacion]] — componente gigante, criterio Molloy-Reed, paradoja robusto-frágil

## Entidades relacionadas

- [[../entidades/fabian-astudillo-salinas]] — profesor del módulo
- [[../entidades/proyecto-red-ucuenca]] — capstone: robustez de la red UCuenca, propuesta de rediseño con 5 intervenciones
- [[../entidades/proyecto-ieee-24-bus]] — expansión de transmisión eléctrica + centralidad (dominio eléctrico directo)
- [[../entidades/proyecto-julia-deteccion-anomalias-redes]] — pipeline de detección de anomalías/botnets en Julia
- [[../entidades/synchrocity-algoritmos-m5]] — los 6 algoritmos aplicados como soporte directo de la tesis

## Conexión con tesis / enfoque IA+automatización

El módulo con la conexión más directa a la tesis de todo el vault. [[../entidades/synchrocity-algoritmos-m5]] documenta la arquitectura completa de SynchroCity (Sombra Digital de tráfico, 3 pipelines de fusión bayesiana, agente DQN/PPO) reconstruida a partir de 6 informes que aplican cada algoritmo del curso directamente a un componente de la tesis. [[../entidades/proyecto-ieee-24-bus]] conecta redes complejas con sistemas eléctricos de potencia (dominio profesional del usuario). [[../entidades/proyecto-red-ucuenca]] es un ejemplo metodológico completo de análisis de robustez de infraestructura crítica, aplicable en espíritu al análisis de la red vial de Cuenca. Ver [[../tesis/protocolo]] (actualizado con esta arquitectura) y [tesis/estado-del-arte.md](../tesis/estado-del-arte.md).

**Conexión con M3**: [[../entidades/proyecto-ieee-24-bus]] resuelve la planificación de expansión de transmisión combinando centralidad de grafos (M5) con programación entera ([[../conceptos/programacion-entera-y-modelado-logico|PLEM]] de [[../modulos/m3-matematicas-avanzadas|M3]]) — el ejemplo más concreto del vault de "optimizar sobre la estructura de un grafo" en vez de solo analizarla.

**Conexión con [[m8-informatica-industrial|M8]]**: "redes" significa algo distinto en cada módulo — aquí son grafos abstractos (topología, flujo, comunidades); en M8 son redes industriales físicas (Ethernet/IP, OT vs. IT, ver [[../conceptos/redes-industriales-fundamentos]] y [[../conceptos/redes-de-control-vs-redes-de-datos]]). Se cruzan en robustez: [[../conceptos/teoria-de-percolacion]] (componente gigante, umbral crítico, "degradación controlada") es el marco formal correcto para analizar qué tan resiliente es una red OT/SCADA real ante la caída de nodos o enlaces — el mismo tipo de pregunta que [[../entidades/proyecto-red-ucuenca]] responde para la red de datos de la universidad.
