---
tipo: tesis
tags: [tesis, estado-del-arte, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Estado del arte — SynchroCity (sombra digital de tráfico)

Fuente cruda: [`../../tesis/`](<../../tesis/>). Revisión sistemática PRISMA 2020 (OE1 del protocolo, ver [[protocolo]]) sobre IEEE Xplore, Scopus, ACM DL y Web of Science — descriptores: *digital shadow, digital twin, traffic signal control, computer vision, data fusion, ITS, adaptive signal control, Bayesian fusion, reinforcement learning, SUMO*.

## Los tres ejes temáticos de la revisión (según el protocolo)

1. **Visión por computadora aplicada al control vehicular**: detectores de una etapa (YOLO-NAS, RF-DETR) con latencia <30ms en borde; ByteTrack para seguimiento persistente ante oclusiones. Gap identificado: la mayoría de datasets son de países desarrollados; datasets latinoamericanos con mezcla de tipologías vehiculares (autos/motos/triciclos/buses) son escasos — de ahí la necesidad del dataset propio **Cuenca-ITS**.
2. **Fusión de datos heterogéneos en redes urbanas**: modelos espacio-temporales (LSTM, GRU, **STGCN, DCRNN**) reducen el MAE de predicción de flujo 10-20% vs. modelos puramente temporales. Gap: pocos trabajos integran simultáneamente visión + APIs + histórico, y ninguno valida el pipeline de fusión sobre una red real de ciudad intermedia sudamericana.
3. **Control semafórico adaptativo basado en simulación**: desde métodos analíticos clásicos (Webster dinámico, SCATS, SCOOT, MOVA) hasta RL (PPO, DQN, MADRP). SUMO/TraCI es el entorno de referencia. Gap: la transferencia sim-to-real sigue abierta, especialmente sin mecanismos de actualización en tiempo real del estado de la red (justamente lo que aporta una sombra digital).

## Papers identificados en el vault, mapeados a la revisión

- **`AI-Powered Traffic Signal Control for Lower Emissions in Smart Cities.pdf`** — Pérez Peralta, **Barbecho Bautista** (director de tesis), Urquiza-Aguiar, Calderón-Hinojosa (VTC2025-Spring, IEEE). Control semafórico basado en **DQN**, reduce tiempos de espera hasta 50% en hora pico, enfoque *privacy-sensitive* (datos no sensibles de infraestructura). Mismo grupo de investigación que dirige esta tesis — precursor directo del componente RL de SynchroCity (OE4).
- **`Gap-Fuzzy Adaptive Signal Control Enhancing Urban Traffic Efficiency.pdf`** — Pérez Vargas, Zhangallimbay Coraizaca, Bazán-Guillén (MSWiM 2025) — corresponde a la referencia [19] del protocolo (Vargas, Barbecho, Urquiza, *"Gap-fuzzy adaptive semaphore control mechanism for urban mobility"*, IEEE Access 2026). Control difuso adaptativo — citado en el protocolo como ejemplo de trabajo con fuente histórica municipal y ciudad latinoamericana (Tabla 1 comparativa), pero **sin** visión por computadora ni multi-intersección — brecha que SynchroCity cierra.
- **`RUTGe Realistic Urban Traffic Generator for Urban Environments.pdf`** — Bazán Guillén, **Barbecho Bautista**, Aguilar Igartua (UPC + UCuenca). Generador de tráfico realista vía RL + SUMO, desviación ~5% del perfil real de 24h — relacionado con la referencia [21]/[23] del protocolo (comparación de enfoques de carga de demanda en SUMO, VEHITS 2024) — mismo grupo, herramienta de calibración de la red SUMO que SynchroCity reutilizará (Fase 4, calibración GEH≤5).
- **`Comparison of Traffic Demand Generation Tools in SUMO.pdf`** — PE-WASUN'19 (2019, Miami), grupo distinto — referencia general de herramientas de generación de demanda en SUMO, anterior al RUTGe del propio grupo.
- **`A comparison of vehicle emissions control.pdf`**, **`Privacy-Aware Vehicle Emissions Control System for Traffic Light Intersections.pdf`**, **`carga vehiculos electricos.pdf`** — línea de emisiones/privacidad, relevante para el OE4 (métricas de CO2/NOx vía HBEFA 3.1) y para el enfoque *privacy-sensitive* ya validado por el grupo en el paper DQN citado arriba.
- **`federated learning frameworks.pdf`** — relacionado con el enfoque de aprendizaje federado que aparece en trabajos del mismo grupo (Basile-Guillén et al., *"Real-time urban edge traffic monitoring using decentralized federated learning"*, ref. [23] del protocolo) — vía de trabajo futuro/alternativa no adoptada directamente por SynchroCity (que usa fusión bayesiana centralizada), pero parte del mismo programa de investigación del laboratorio.
- **`ITS_v1.pdf`**, **`smartcities-09-00012.pdf`** — lecturas generales de ITS / Smart Cities, no examinadas en detalle línea por línea.

## Tabla comparativa (Tabla 1 del protocolo — reconstruida)

| Trabajo | Visión PC | APIs ext. | Hist. municipal | Multi-intersección | Ciudad latinoamericana |
|---|---|---|---|---|---|
| Kim et al. (PPO/SUMO) | No | No | No | Sí | No |
| Bazán-Guillén et al. (edge FL) | Sí | No | No | Sí | No |
| Vargas et al. (CSA difuso) | No | No | Sí | No | **Sí** |
| Pereira et al. (FL/CSA) | No | No | No | Sí | No |
| Zheng et al. (STGCN) | No | Sí | Sí | Sí | No |
| García et al. (DT+visión) | Sí | No | No | No | No |
| Lv et al. (TomTom/Kalman) | No | Sí | Sí | Sí | No |
| **SynchroCity (propuesta)** | **Sí** | **Sí** | **Sí** | **Sí** | **Sí** |

SynchroCity se posiciona como la primera plataforma que integra los tres tipos de datos simultáneamente en un contexto latinoamericano — la fila de comparación es, en sí, el argumento central de la brecha de investigación (ver [[protocolo]] §2.1, "Vacío de investigación").

## Gaps identificados (resumen)

- Datasets vehiculares con tipologías latinoamericanas (motos, triciclos) → resuelto por Cuenca-ITS.
- Fusión simultánea de 3 fuentes (visión+APIs+histórico) validada sobre red real de ciudad intermedia → ningún trabajo previo lo hace.
- Transferencia sim-to-real de controladores RL sin actualización en tiempo real del estado de red → resuelto por la arquitectura de sombra digital con degradación controlada.

## Conexión con módulos

Ver [protocolo.md](protocolo.md) para metodología completa y las páginas de módulo enlazadas ahí.

**Precursor directo ya ingerido**: [proyecto final de M1](../entidades/proyecto-final-iot-ciudades-inteligentes.md) — revisión sistemática PRISMA de 28 papers IEEE (2020-2026) sobre DSP+comunicaciones para IoT en Smart Cities, con un plan de despliegue en Cuenca por fases (Fase 1: "Corredor del Tranvía", movilidad urbana). Mismo tipo de metodología (PRISMA) que exige el protocolo de tesis, y mismo dominio geográfico.

**Conexión directa con M5**: [[../entidades/synchrocity-algoritmos-m5]] documenta cómo cada algoritmo de teoría de grafos de M5 (Dijkstra, Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means, Louvain, percolación) se aplicó como estudio de factibilidad de un componente específico de esta arquitectura.
