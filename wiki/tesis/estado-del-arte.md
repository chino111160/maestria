---
tipo: tesis
tags: [tesis, estado-del-arte, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Estado del arte — SynchroCity (sombra digital de tráfico)

Fuente cruda: [`sombra digital/`](<../../sombra digital/>) y [`Gemelo Digital/`](<../../Gemelo Digital/>) (papers de referencia). Revisión sistemática PRISMA 2020 (OE1 del protocolo, ver [[protocolo]]) sobre IEEE Xplore, Scopus, ACM DL y Web of Science — descriptores: *digital shadow, digital twin, traffic signal control, computer vision, data fusion, ITS, adaptive signal control, Bayesian fusion, reinforcement learning, SUMO*.

## Los tres ejes temáticos de la revisión (según el protocolo)

1. **Visión por computadora aplicada al control vehicular**: detectores de una etapa (YOLO-NAS, RF-DETR) con latencia <30ms en borde; ByteTrack para seguimiento persistente ante oclusiones. Gap identificado: la mayoría de datasets son de países desarrollados; datasets latinoamericanos con mezcla de tipologías vehiculares (autos/motos/triciclos/buses) son escasos — de ahí la necesidad del dataset propio **Cuenca-ITS**.
2. **Fusión de datos heterogéneos en redes urbanas** (teoría y supuestos en [[../conceptos/fusion-bayesiana-de-datos]]): modelos espacio-temporales (LSTM, GRU, **STGCN, DCRNN**) reducen el MAE de predicción de flujo 10-20% vs. modelos puramente temporales. Gap: pocos trabajos integran simultáneamente visión + APIs + histórico, y ninguno valida el pipeline de fusión sobre una red real de ciudad intermedia sudamericana.
3. **Control semafórico adaptativo basado en simulación**: desde métodos analíticos clásicos (Webster dinámico, SCATS, SCOOT, MOVA) hasta RL (PPO, DQN, MADRP). SUMO/TraCI es el entorno de referencia (ver [[../conceptos/sumo-traci]]). Gap: la transferencia sim-to-real sigue abierta, especialmente sin mecanismos de actualización en tiempo real del estado de la red (justamente lo que aporta una sombra digital).

## Papers del vault (ingeridos línea por línea el 2026-09-18)

Los "9 papers" que menciona la bitácora son la lista de **trabajos relacionados de la presentación `ITS_v1.pdf`** (diapositivas 25–26, DEET), todos del grupo del director. Metadatos **verificados contra los PDF** (o contra esa lista, cuando el PDF no está en el vault):

| # | Trabajo | Venue / DOI | Aporte verificado | Uso en SynchroCity |
|---|---|---|---|---|
| 1 | Urquiza-Aguiar, Coloma Gómez, **Barbecho**, Calderón (2019) — *Comparison of Traffic Demand Generation Tools in SUMO* (caso: accesos a Quito) | PE-WASUN'19, Miami, pp. 15–22, 10.1145/3345860.3361521 | Compara DUAROUTER, JTRROUTER, DFROUTER, OD2TRIPS y MAROUTER; tiempos de viaje similares entre herramientas pero menores que los reales; la distribución difiere | Antecedente de la calibración de demanda SUMO (Fase 4). *Es del mismo grupo, no de otro* |
| 2 | Barbecho Bautista, Urquiza, Aguilar Igartua (2021) — *How does the traffic behavior change by using SUMO traffic generation tools* | Computer Communications 181:1–13, 10.1016/j.comcom.2021.09.023 | **PDF no está en el vault**; citado por RUTGe (sus herramientas `OD2Trips`+`duarouter` con `via`) | Base metodológica de la generación de demanda |
| 3 | Barbecho Bautista, Urquiza-Aguiar, Aguilar Igartua (2022) — *Privacy-Aware Vehicle Emissions Control System for Traffic Light Intersections* | PE-WASUN'22, pp. 99–106, 10.1145/3551663.3558686 | Agente PPO **a bordo del vehículo** que modera su velocidad al llegar a un semáforo que difunde su fase; ciclo 100 s (45 rojo/50 verde/5 ámbar), HBEFA3, Krauss, 802.11p. **−25 % CO₂, −38 % NOx**, EV −20 Wh, +20 s de viaje | Origen del enfoque *privacy-sensitive* del grupo; ancla del OE4 (emisiones) |
| 4 | Tripp-Barba, **Barbecho**, Urquiza, Aguilar-Calderón (2023) — *A comparison of vehicle emissions control strategies for smart cities* | PeerJ Comput. Sci. 9:e1676, 10.7717/peerj-cs.1676 | Actualizar rutas: **−7,43 % de CO**; limitar la velocidad: sin evidencia de reducción significativa; con **30 % de penetración de EV** se alcanzan niveles seguros de CO | Contexto de emisiones; advierte que medidas "de velocidad" rinden poco |
| 5 | Pérez Peralta, **Barbecho**, Urquiza-Aguiar, Calderón-Hinojosa (2025) — *AI-Powered Traffic Signal Control for Lower Emissions in Smart Cities* | IEEE VTC2025-Spring, 10.1109/VTC2025-Spring65109.2025.11174739 (EPN Quito + UCuenca) | **DQN** sobre una intersección real de Cuenca en SUMO; red 6 entradas → 2×256 ReLU → 4 salidas (fases); γ=0,99, batch 1024, 35 episodios de 14 h (6:00–20:00). Tres recompensas (lineal/cuadrática/exponencial): la **lineal** converge mejor (desde el episodio 4–5); la exponencial no converge. Entrenamiento por franjas (TSSS) vs. continuo (LTSS). Espera "hasta 50 %" en hora pico (resultado *preliminar*) | Precursor directo del agente RL (OE4); reutilizable como diseño de recompensa |
| 6 | Pérez Vargas, Zhangallimbay, Bazán-Guillén, **Barbecho**, Aguilar Igartua (2025) — *Gap-Fuzzy Adaptive Signal Control: Enhancing Urban Traffic Efficiency* | MSWiM 2025, pp. 570–577, 10.1109/MSWiM67937.2025.11308772 | Controlador difuso Mamdani + *gap-out*. **Red de Cuenca a escala de ciudad**: 114 km², **361 semáforos**, OSM. Línea base real: **ciclo fijo de 90 s (42 verde/6 ámbar/42 rojo)**. 4 regímenes (v/c 0,165/0,325/0,62/0,78), 4 h, 10 semillas. Espera **−60 a −75 %** vs. fijo; CO₂ **−6 a −27 %** (HBEFA 3.1, PC_G_EU4). Con demanda muy alta el actuado de SUMO gana | Red SUMO de Cuenca y baseline **reutilizables**; sin visión ni fusión |
| 7 | Bazán Guillén, **Barbecho**, Aguilar Igartua (2025) — *RUTGe* | VEHITS 2025, pp. 557–564, 10.5220/0013375000003941 (UPC + UCuenca) | Generador de tráfico de 24 h con **PPO** sobre SUMO (Barcelona, 45 km², 5 de 15 estaciones). Error relativo **5,5 %** vs. **8,5 %** de RouteSampler; 15 min por 24 h simulada (5 h de entrenamiento); IC 99 % con 10 semillas. Trabajo futuro: DRL federado | Herramienta de calibración de demanda (Fase 4) |
| 8 | Vela Romo, Tripp-Barba, Orozco Garzón, **Barbecho**, Calderón Hinojosa, Urquiza-Aguiar (2026) — *Federated Learning Frameworks for ITS: A Comparative Adaptation Analysis* | Smart Cities 9(1):12, 10.3390/smartcities9010012 | Revisión de **39 estudios ITS**, 15 aplicaciones FL, 3 familias (privacidad / integrable / infraestructura avanzada); compara FedGRU, **DT+HFL** y TFL-CNN. Sin experimentos nuevos: las arquitecturas jerárquicas asistidas por borde (RSU/cloudlet) encajan mejor en escalabilidad y latencia | Línea complementaria (SynchroCity usa fusión centralizada). `smartcities-09-00012.pdf` y `federated learning frameworks.pdf` son **el mismo artículo** (el segundo es una impresión escaneada) |
| 9 | Bazán-Guillén et al. (2025) — *Realistic Urban Traffic Generator Using Decentralized Federated Learning for the SUMO Simulator* | IEEE OJ-COMS, 10.1109/OJCOMS.2025.3597019 | **PDF no está en el vault**; aparece en la lista de `ITS_v1` | Es probablemente el trabajo que el protocolo cita como "Basile-Guillén… decentralized federated learning" (ver advertencia) |

**Otros PDF de `tesis/` que no son papers**: `ITS_v1.pdf` es la **presentación del grupo DEET** *"Gemelos digitales para una movilidad urbana sostenible: control semafórico adaptativo"* (José G. Quito Marín, Galo F. Guzmán Guillén, P. Barbecho, Patricia Cazorla): reto de la semaforización fija, comparación semáforo adaptativo (local, reactivo) vs. gemelo digital (sectorial, predictivo, simulable), ejemplos Barcelona (MareNostrum, "ciudad de 15 minutos") y Las Vegas (NTT), **prototipo *hardware-in-the-loop*** con regulador de tráfico real, lectura de detectores en SUMO y control remoto por el protocolo **UNE 135401-4 ("UNE Tipo M")**, y el esquema de 3 objetivos que precede a SynchroCity (Google Maps colorimetría + históricos GAD + sensores → Modelo de Fusión Bayesiana). `carga vehiculos electricos.pdf` es la **Denuncia de tesis de José Quito** (gestión dinámica de infraestructura de carga de EV en Cuenca: SUMO+MATLAB, NSGA-II, RL), útil como **referencia de formato** (ya usa la mención "Electrónica y Control").

> **Archivos movidos (2026-09-18)**: `federated learning frameworks.pdf` (copia escaneada de `smartcities-09-00012.pdf`) y `carga vehiculos electricos.pdf` (impresión de `MCIE___Protocolo_Jose_Quito.pdf`) están ahora en `reciclaje/tesis/`; los originales con texto siguen en `tesis/`.
>
> **Dónde están hoy los PDF (2026-12-03):** las copias de `Gemelo Digital/` de los papers 3, 4, 5, 6, 7 y 8 y de `ITS_v1.pdf` eran idénticas (MD5) a las de la lista numerada del protocolo y se retiraron a `reciclaje/Gemelo Digital/`. Se citan desde `sombra digital/Referencias_PDF/`: R01 (Privacy-Aware), R33 (A comparison…), R24 (AI-Powered), R25 (Gap-Fuzzy), R26 (RUTGe), R34 (Federated Learning Frameworks, antes `smartcities-09-00012.pdf`) y R13 (`ITS_v1.pdf`, «Presentacion DEET gemelos digitales»). El paper 1 (*Comparison of Traffic Demand Generation Tools in SUMO*) sigue solo en `Gemelo Digital/`.

### Correcciones a lo que este wiki decía antes

- `Comparison of Traffic Demand Generation Tools in SUMO`: se decía "grupo distinto"; es del **mismo grupo** (Barbecho coautor), PE-WASUN'19.
- RUTGe: se decía que se relacionaba con VEHITS 2024; **es VEHITS 2025**.
- `federated learning frameworks.pdf`: se asumía que era Basile-Guillén et al.; **es Vela Romo et al. (2026)**, duplicado de `smartcities-09-00012.pdf`.
- `carga vehiculos electricos.pdf`: se clasificaba como línea de emisiones/EV; **es el protocolo de otro estudiante**.
- Gap-Fuzzy: el protocolo lo cita como Vargas–Barbecho–Urquiza, *IEEE Access* 2026; el PDF real es **MSWiM 2025** con otra lista de autores.
- "Pérez Peralta et al." está en la **EPN (Quito)**, no en UCuenca; solo Barbecho es de UCuenca.
- La cifra "hasta 50 %" del paper DQN es del **abstract** y "preliminar"; en su Fig. 2(c) los autores dicen que ningún escenario de entrenamiento mostró mejora significativa en la métrica de espera con el modelo lineal por hora — leerlo con cautela antes de citarlo como evidencia fuerte.

### Integridad bibliográfica (verificada con Crossref el 2026-09-18)

Resultado detallado en [[correcciones-protocolo]] (Ronda 3) y en `reciclaje/tesis/sombra digital/protocolo-v4/LEEME.md`: de las referencias del protocolo, 11 DOI no existen y ~10 apuntan a otro artículo; las entradas del propio grupo (Gap-Fuzzy, AI-Powered, Bazán-Guillén, Quito) estaban con autores/venue/DOI distintos de los reales. La versión v4 usa solo referencias verificadas. Lo que sigue en esta página como "Tabla comparativa (Tabla 1 del protocolo)" describe la tabla **anterior** (no verificable); la tabla vigente tiene 7 trabajos verificados.

## Tabla comparativa (Tabla 1 del protocolo — reconstruida)

> **Tabla histórica (v3)**: sus filas Kim, Basile-Guillén (FL), Pereira, Zheng, García y Lv **no existen o no coinciden con publicaciones reales** (ver arriba); no citar. Reemplazada en v4 por una tabla con Pérez Peralta 2025, Pérez Vargas 2025, Bazán Guillén 2025, Mishra 2018, García-Ramírez 2020, Pradhananga 2025 y Yu 2018.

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

## Literatura complementaria (búsqueda dirigida del 28-oct-2026, fuera de PRISMA)

Trabajos relevantes que las cadenas del OE1 no recuperaron; no se cuentan entre los 53 incluidos. Detalle y análisis en [marco comparativo](marco-comparativo.md) y en el Anexo 1 del protocolo (apartado 6, Tabla 8).

- **UM-DS** (Rodríguez-Gómez et al., IEEE Software 2026): sombra digital de movilidad urbana en Málaga con SUMO; antecedente conceptual más cercano de SynchroCity, sin control semafórico ni visión.
- **DRL para control semafórico en Perú** (Zamora y Ticona, 2026): antecedente regional; falta leer el texto completo.
- **RT-DETR con ByteTrack** (IEEE Access 2024): conteo vehicular; referencia para el OE2.
- **Homografía 2D con CCTV** (arXiv 2024): referencia para el error de homografía (OE2).
- **Estimación del estado del tráfico con fusión**: red bayesiana V2X y Bluetooth (2019), Kalman con vehículos flotantes (2019) y dos revisiones (2021 y 2022); apoyo para el OE3.
- **Conteo con redes vehiculares** (Contreras y Gamess, Venezuela, 2020): contexto regional.
- **Zanella et al. (2014)**, *Internet of Things for Smart Cities* (IEEE IoT Journal): antecedente fundacional del IoT urbano. Fija en 5 min el retardo tolerable para monitorear el tráfico y lo califica como el servicio más difícil; en el piloto de Padova infiere una congestión cruzando sensores indirectos (benceno, luz, humedad). Sirve para motivar la fusión de datos (OE3) y la exigencia de latencia del control adaptativo. Ver [[../entidades/zanella-2014-iot-smart-cities]].

## Conexión con módulos

Ver [protocolo.md](protocolo.md) para metodología completa y las páginas de módulo enlazadas ahí.

**Precursor directo ya ingerido**: [proyecto final de M1](../entidades/proyecto-final-iot-ciudades-inteligentes.md) — revisión sistemática PRISMA de 28 papers IEEE (2020-2026) sobre DSP+comunicaciones para IoT en Smart Cities, con un plan de despliegue en Cuenca por fases (Fase 1: "Corredor del Tranvía", movilidad urbana). Mismo tipo de metodología (PRISMA) que exige el protocolo de tesis, y mismo dominio geográfico.

**Conexión directa con M5**: [[../entidades/synchrocity-algoritmos-m5]] documenta cómo cada algoritmo de teoría de grafos de M5 (Dijkstra, Floyd-Warshall, Ford-Fulkerson/Edmonds-Karp, K-means, Louvain, percolación) se aplicó como estudio de factibilidad de un componente específico de esta arquitectura.
