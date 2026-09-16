---
tipo: entidad
modulo: [M5]
tags: [sistemas-electricos, ieee-24-bus, expansion-de-transmision, milp, flujo-de-potencia, redes-complejas, trabajo-entregado]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Proyecto IEEE 24-bus: planeamiento de expansión de transmisión como red compleja

Proyecto aplicado de M5 sobre el **IEEE 24-bus Reliability Test System (RTS)**, sistema de referencia internacional para investigación en planificación de redes eléctricas — el proyecto del vault más directamente alineado con el perfil profesional del usuario (Ingeniero Eléctrico). Combina análisis de sistemas de potencia clásico (flujo DC/AC, contingencias N-1/N-2, expansión MILP) con las herramientas de teoría de grafos de M5 ([[../conceptos/busqueda-en-grafos-bfs-dfs|BFS]], centralidad).

## Sistema modelado

24 buses (1 slack, 10 PV, 13 PQ), 38 líneas existentes + 41 candidatas, 10 generadores (10,215 MW instalados), demanda nominal 8,550 MW (factor de carga ≈80%), base 100 MVA. Fuente: `case24IEEE_P_Glo_r.m` (formato MATPOWER). Implementado íntegramente en Python (numpy, PuLP/CBC, matplotlib), sin dependencias propietarias.

## Metodología en 4 etapas

1. **Diagnóstico** — `bfs_contingencias.py`/`_completo.py`: conectividad vía BFS tras perder líneas (contingencias N-1 declaradas: líneas 5, 10, 22). `dc_power_flow_n1.py`: flujo DC lineal `B·θ=P`, sobrecargas en los 38 escenarios N-1. `analisis_n2.py`: 703 pares de fallas simultáneas (N-2).
2. **Optimización de expansión** — `expansion_greedy.py` (heurística hill-climbing, ratio MW-reducido/costo), `expansion_milp.py` (MILP exacto con Big-M, solver CBC, costo mínimo garantizado), `expansion_estocastica.py` (MILP multi-escenario: 3 niveles de demanda × 4 contingencias = 12 escenarios, prima de robustez).
3. **Verificación eléctrica** — `ac_power_flow.py` (Newton-Raphson AC, perfil de voltajes), `compensacion_reactiva.py` (ubicación de capacitores/reactores para forzar voltajes a `[0.95,1.05] pu`).
4. **Caracterización como red compleja** — `analisis_centralidad.py`: GCC, closeness y **betweenness centrality vía algoritmo de Brandes**, sobre el grafo topológico no ponderado.

## Resultados clave

- **El sistema base ya tiene 4 sobrecargas** sin construir nada. Plan greedy: 8 líneas nuevas (7-8, 6-10, 14-16, 16-17, 6-7, 2-6, 5-10, 20-23), costo ~275 unidades.
- **N-2**: de 703 pares posibles, **329 causan isla** (desconexión topológica) — más de un tercio de las fallas dobles fragmentan la red.
- **Voltajes**: red original con varios buses `<0.95 pu`; tras expansión greedy, 7 buses aún fuera de rango; tras compensación reactiva adicional, **0 buses fuera de rango** (costo extra `MVAR_total × 0.01`).
- **Centralidad**: ambas redes (original y expandida) totalmente conexas (GCC=24). El **bus 16 es el más crítico por betweenness** tanto antes como después de la expansión — ninguna de las 8 líneas nuevas lo descarga, principal candidato para una segunda etapa. El bus 6 sube +160% en betweenness al volverse hub de paso de las nuevas líneas 6-7/2-6; el bus 8 baja −34% al quedar duplicado y descargado.
- **Nota metodológica explícita**: el análisis de centralidad usa el grafo topológico no ponderado (BFS, cada línea = 1 salto); líneas paralelas (doble circuito) no reducen distancia topológica pero sí aumentan capacidad de flujo — para métricas ponderadas por impedancia/capacidad se sustituiría BFS por [[../conceptos/caminos-minimos-dijkstra-floyd-warshall|Dijkstra]].

## Relevancia para el enfoque del usuario

Ejemplo directo de aplicación de teoría de redes complejas (BFS, centralidad de Brandes) a **sistemas eléctricos de potencia** — el dominio profesional original del usuario — combinada con optimización clásica (MILP, ver [[../../M3 Matematicas Avanzadas/conceptos/programacion-entera-y-modelado-logico|PLEM de M3]]) y análisis de contingencias N-1/N-2, estándar en planificación de redes de transmisión. Metodológicamente es un precursor directo de análisis de robustez aplicable a la red de semáforos/tráfico de la tesis (mismo patrón: grafo + contingencias + centralidad + optimización de refuerzo), y comparable en rigor al [[proyecto-red-ucuenca|proyecto de la red UCuenca]] del mismo módulo.

## Fuentes

- `M5 Redes Complejas/IEEE 24-bus/README.md`
- `M5 Redes Complejas/IEEE 24-bus/documentos/informe bfs.pdf`, `Presentacion_BFS_IEEE24.pptx`

## Ver también

[[../modulos/m5-redes-complejas]], [[../conceptos/busqueda-en-grafos-bfs-dfs]], [[proyecto-red-ucuenca]]
