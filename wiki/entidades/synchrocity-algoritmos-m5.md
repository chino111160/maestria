---
tipo: entidad
modulo: [M5]
tags: [synchrocity, tesis, sombra-digital, trafico, trabajo-entregado]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# SynchroCity — algoritmos de M5 aplicados como soporte de la tesis

Serie de informes individuales (Efraín Adolfo Alvarado Plascencia, director **Ph.D. Pablo Andrés Barbecho Bautista** — el mismo profesor de [[pablo-barbecho|M8]]) que reutilizan **cada algoritmo de M5** directamente como pieza de soporte de la tesis, en vez de un ejercicio genérico. Cada uno sigue la misma plantilla (Universidad de Cuenca, mismo contexto/introducción, implementado en Julia 1.10+): es la evidencia más directa y detallada de la arquitectura de tesis encontrada hasta ahora en el vault — **más completa que lo que hay en `tesis/protocolo.md`/`estado-del-arte.md` (aún sin ingerir)**.

## Arquitectura de la tesis: SynchroCity (revelada por estos informes)

**Problema**: Cuenca sufre congestión vehicular creciente en el centro histórico y zonas turísticas. El sistema actual de gestión de tráfico opera con la plataforma **SCATS** (Sydney Coordinated Adaptive Traffic System), administrada por la EMOV-EP, limitada por depender exclusivamente de cámaras de videovigilancia (enfoque microscópico/localizado, no detecta el macro-contexto — "efecto rebote").

**Propuesta**: **SynchroCity**, una **Sombra Digital (SD)** de tráfico urbano — explícitamente distinta de un Gemelo Digital: sincronización **unidireccional** (físico→virtual), lo que permite ejecutar algoritmos de optimización sin interferir con el tráfico real.

**Tres pipelines de fusión de datos heterogéneos**:
1. **Pipeline I** — análisis colorimétrico de capturas de Google Maps/Waze (congestión por color).
2. **Pipeline II** — segmentación espacio-temporal de registros históricos EMOV-EP/DGM.
3. **Pipeline III** — inferencia de flujo vehicular por visión computacional (**YOLOv8 + ByteTrack**) sobre cámaras IP en tiempo real, con dataset propio **Cuenca-ITS** (VisDrone-style).

**Núcleo** (teoría en [[../conceptos/fusion-bayesiana-de-datos]]): Modelo de **Fusión Bayesiana** que integra las salidas ponderadas de los tres pipelines → alimenta un agente de aprendizaje por refuerzo (**DQN/PPO**) que evalúa Control Semafórico Adaptativo (CSA) en un entorno virtual seguro (simulación **SUMO/TraCI**).

**Propiedad de "degradación controlada"**: ante la falla de cualquier fuente de datos, el modelo de fusión bayesiana redistribuye automáticamente el peso estadístico entre las fuentes disponibles — formalizado explícitamente como una instancia de [[../conceptos/teoria-de-percolacion|percolación]] (ver informe de Percolación abajo).

**Datasets usados across informes**: Red Vial Congestión Google Maps, Temporal EMOV-EP/DGM, Morfológico Cuenca-ITS (VisDrone), Red Vial SUMO.

## Los 6 informes (uno por algoritmo de M5)

| Algoritmo | Rol en SynchroCity | Detalle |
|---|---|---|
| [[../conceptos/caminos-minimos-dijkstra-floyd-warshall\|Dijkstra]] | Enrutamiento óptimo de mínima congestión (Pipeline I), trayectorias de mínimo costo espacio-temporal (Pipeline II), distancias morfológicas (Pipeline III), árbol de caminos mínimos + betweenness centrality sobre la red vial real (Caso 4) | Eje comparativo: pesos estáticos (flujo histórico) vs. dinámicos (actualizados en tiempo real por los 3 pipelines) |
| [[../conceptos/caminos-minimos-dijkstra-floyd-warshall\|Floyd-Warshall]] | Mismos 4 casos que Dijkstra, pero calculando la **tabla completa** de distancias entre todos los pares (no solo desde una fuente) | Mismo eje estático vs. dinámico |
| [[../conceptos/flujo-maximo-ford-fulkerson-edmonds-karp\|Ford-Fulkerson vs. Edmonds-Karp]] | Actividad en parejas: comparación empírica DFS vs. BFS sobre 3 redes (CLRS Fig. 26.1, Zigzag, Red Propia SynchroCity) | Traza real: en la red CLRS, DFS necesita 6 iteraciones (incluye 2 arcos de retroceso) vs. BFS solo 3 iteraciones (longitudes no decrecientes 3≤3≤4) — ambos llegan a `|f*|=23`. Evidencia empírica directa de lo descrito en [[../conceptos/flujo-maximo-ford-fulkerson-edmonds-karp]] |
| [[../conceptos/k-means-para-comunidades-redes\|K-means]] | Clasificación colorimétrica de congestión (Pipeline I), segmentación temporal de perfiles históricos (Pipeline II), análisis morfológico Cuenca-ITS (Pipeline III), discretización del espacio de observaciones fusionadas para el agente DQN/PPO | Validado con Silhouette, Davies-Bouldin, Calinski-Harabasz, ARI, NMI; explora reducción de dimensionalidad con PCA |
| [[../conceptos/deteccion-comunidades-louvain\|Louvain]] | Mismas 4 etapas transversales — opera sobre grafos de similitud (no vectores euclídeos como K-means), revela estructura relacional entre nodos/observaciones | Contraste explícito K-means vs. Louvain: K-means requiere fijar k y asume clusters esféricos; Louvain determina el número de comunidades automáticamente y detecta estructuras no esféricas |
| [[../conceptos/teoria-de-percolacion\|Percolación]] | Formaliza la "degradación controlada" de SynchroCity como percolación de red: dos grafos — vial `G=(V,E)` (5 intersecciones de Cuenca, adyacencia OSM) y de fuentes de datos `H=(S∪V,F)` (`S`={visión, histórico, DGM}) | Pregunta central: ¿qué fracción mínima de fuentes debe seguir operativa para mantener MAPE≤15% en todos los nodos? Busca el `pc` teórico y empírico (estudio de ablación OE5) |

## Nota sobre Louvain: dos aplicaciones distintas

Existe una **segunda** carpeta de Louvain (`louvain sombra digital/`, singular) con un enfoque diferente: **detección de intrusiones en tráfico de red** vía Louvain sobre un grafo KNN (dataset UNSW-NB15, 150,000 muestras, 10 categorías de tráfico incl. 9 tipos de ataque). Resultados: 9 comunidades detectadas automáticamente, modularidad Q=0.612, F1=0.903, AUC-ROC=0.907. Comparación explícita K-means (requiere k, distancia euclídea) vs. Louvain (determina k automático, opera sobre grafo de similitud, detecta estructuras no esféricas). Aplicación de ciberseguridad — relevante para proteger la infraestructura de datos de SynchroCity, no para el control de tráfico en sí.

## Por qué esto es más valioso que un ejercicio de curso

Cada informe sigue el patrón formal de un mini-paper de tesis: contexto, preguntas de investigación, objetivos — usando el algoritmo del curso como excusa para avanzar una pieza real y acotada del diseño de SynchroCity. Es, en efecto, una **serie de estudios de factibilidad algorítmica** para los distintos componentes de la arquitectura de tesis, con implementaciones reales en Julia y comparación cuantitativa (estático vs. dinámico, DFS vs. BFS, K-means vs. Louvain).

## Fuentes

- `M5_Redes Complejas/Djikstra sombras digitales/djikstra sombras digitales.docx`
- `M5_Redes Complejas/Floyd Warshall sombra digital/FLOYD_~1.docx`
- `M5_Redes Complejas/Ford-Fulkerson vs. Edmonds-Karp/Informe_FlujoMaximo_FF_EK.docx`
- `M5_Redes Complejas/K means sombra digital/k means sombra digital.docx`
- `M5_Redes Complejas/louvain sombras digitales/louvain sombras digitales.docx`
- `M5_Redes Complejas/louvain sombra digital/RESUME~1.docx`
- `M5_Redes Complejas/teoria de la percolacion/Percolacion_SynchroCity.docx`

## Ver también

[[../modulos/m5-redes-complejas]], [[../../tesis/protocolo]], [[../../tesis/estado-del-arte]], [[../conceptos/teoria-de-percolacion]]
