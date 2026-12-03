---
tipo: tesis
tags: [tesis, protocolo, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Protocolo de tesis — SynchroCity

Fuente cruda: [`sombra digital/`](<../../sombra digital/>), documento formal en [`reciclaje/tesis/sombra digital/actualizado_v3.pdf`](<../../reciclaje/tesis/sombra digital/actualizado_v3.pdf>) ("Denuncia del Tema de Tesis de Investigación", julio 2026; ver también `sombra_digital_corregido.tex`/`.pdf` y `correcciones/ronda-1_2026-07-03/` para versiones previas). **Esta página describe la versión "v3", que casi no incorpora las correcciones de los revisores** (la última versión con las correcciones aplicadas es `sombra_digital_corregido`) — ver [[correcciones-protocolo]] (versión `corregido`: 2 intersecciones instrumentadas, OE1–OE6, HBEFA 4.2, Wilcoxon, OSM). Material de correcciones reorganizado en `sombra digital/correcciones/` (guía en su `LEEME.md`). `actualizado_v3_mencion-EyC.pdf` es el mismo v3 recompilado el 2026-09-18 con la mención corregida (no es una versión nueva de contenido).

> **Versión vigente (2026-09-18): v4** — carpeta [`reciclaje/tesis/sombra digital/protocolo-v4/`](<../../reciclaje/tesis/sombra digital/protocolo-v4/LEEME.md>). Es el contenido de `sombra_digital_corregido` (todas las observaciones de Astudillo-Salinas y GGG) con bibliografía verificada, publicado en dos formatos (corregido y MCIE v7). Cambios respecto a v3, que es lo que describen las secciones "Objetivos", "Metodología" y "Cronograma" más abajo (histórico): **2 intersecciones instrumentadas + grafo híbrido de 5 nodos**, **OE1–OE6** (OE4 co-simulador SUMO, OE5 evaluación CSA con Wilcoxon y ablación, OE6 difusión), Webster con **x<0,85**, **HBEFA 4.2** ajustado por altitud/flota, red vial y fuente externa **OpenStreetMap** (ya sin Google Maps/Waze), verbo "Desarrollar", "criterios de éxito verificables", VEHITS/ITSC 2027, IF 6,8/2,7. Ver [[correcciones-protocolo]].

> **Archivos (2026-09-18/19)**: las versiones anteriores del protocolo (`actualizado_v3*.pdf`, `sombra_digital_corregido.*`, `MCIE_Efrain_v7_logo/`, `sd_tmp.*`, `sombra_digital.*`) se retiraron a `reciclaje/` el 18-sep porque `protocolo-v4/` las sustituye, y se restauraron el 19-sep a `sombra digital/`; siguen siendo versiones anteriores. Ver `reciclaje/LEEME.md`.
> **Archivos (2026-10-27)**: a pedido del usuario se retiraron de nuevo a `reciclaje/` (conservando su ruta) esas versiones anteriores y `protocolo-v4/`, `Nueva carpeta/` y los auxiliares de LaTeX. Lo vigente es `sombra digital/Final/MCIE_Efrain_Alvarado_Final_4_corregido.pdf`; los enlaces de esta página a v3 y v4 apuntan ahora a `reciclaje/`.

## Datos formales

- **Estudiante**: Efraín Adolfo Alvarado Plasencia (email `efrain.alvarado@ucuenca.edu.ec`; cédula y teléfono omitidos a propósito, viven solo en `protocolo-v4/datos_personales.tex`, archivo local ignorado por git), Ingeniería Eléctrica (pregrado, 1988).
- **Director**: Pablo Andrés Barbecho Bautista, Ph.D. (mismo profesor de [M8](../modulos/m8-informatica-industrial.md) y de los [informes SynchroCity de M5](../entidades/synchrocity-algoritmos-m5.md)).
- **Título preliminar**: *"Diseño e implementación de una sombra digital urbana para evaluación de algoritmos de Control Semafórico Adaptativo"*.
- **Revistas objetivo**: *Smart Cities* (MDPI, Q1) e *IET Intelligent Transport Systems* (Q2).
- **Firmado**: 13 de julio de 2026 (estudiante y director).
- **Evolución del framing**: el repositorio `tesis-gemelos-digitales-cuenca-master/` (borrador de junio 2026) usaba el marco de "Gemelo Digital" (bidireccional); el protocolo formal de julio 2026 lo redefine explícitamente como **Sombra Digital (SD)** — sincronización **unidireccional** físico→virtual, sin lazo de actuación sobre la infraestructura real. Ver distinción en [[../conceptos/teoria-de-percolacion]] y [[../entidades/synchrocity-algoritmos-m5]].
- **Corrección de mención (2026-09-18)**: el usuario cambió de mención dentro de la Maestría en Ciencias de la Ingeniería Eléctrica — de "Procesamiento Digital de Señales y Comunicaciones" a **"Electrónica y Control"** (la que usa este wiki desde su creación, ver `CLAUDE.md`). Los documentos fuente de "sombra digital" (`.tex`) aún tenían el encabezado con la mención antigua; se corrigieron y recompilaron. Ver detalle en [[bitacora]]. Otros documentos corregidos: `SynchroCity_DenunciaTesis.docx`, `tesis corregida.pptx`, `SynchroCity_Digital_Shadow_EyC.pptx` (copia nueva del PPTX), el póster y los informes M5 de K-means y Louvain.

## Problema

Cuenca sufre congestión vehicular creciente (centro histórico, zonas turísticas). El sistema vigente combina temporización fija (TF) y el sistema comercial **SCATS** (operado por EMOV-EP), dependiente exclusivamente de cámaras de videovigilancia — enfoque microscópico/localizado que no detecta el macro-contexto del tráfico ("efecto rebote": la saturación se desplaza a nodos vecinos en vez de resolverse) y carece de memoria estacional. Desplegar infraestructura sensorial dedicada adicional (lazos inductivos, radares) es prohibitivo para una ciudad como Cuenca.

## Propuesta: SynchroCity

Sombra Digital de tráfico urbano sustentada en **fusión bayesiana de datos heterogéneos**, con la propiedad distintiva de **degradación controlada**: si una fuente falla, el modelo redistribuye automáticamente el peso estadístico hacia las fuentes restantes (peso `wₖ ∝ 1/σₖ²`; si una fuente falla su peso se fija en cero, lo que equivale a `σₖ→∞`, y los demás se renormalizan; corregido el 2026-12-03, antes decía «si σₖ→0»; ver [[../conceptos/fusion-bayesiana-de-datos]]) en vez de colapsar — formalizado como percolación de red (ver informe [[../entidades/synchrocity-algoritmos-m5|SynchroCity de M5]]).

### Tres módulos / pipelines

1. **Visión por computadora**: cámaras IP en intersecciones críticas → **YOLOv8** en borde (NVIDIA Jetson Orin Nano) + **ByteTrack** (conteo por carril vía líneas virtuales, geoposicionado por homografía imagen-mundo), objetivo CPE≤5%.
2. **Fusión bayesiana**: pondera estadísticamente visión + Google Maps/Waze (capa de tráfico, "solo con fines académicos" por ToS) + históricos EMOV-EP/DGM; modelo espacio-temporal **STGCN/DCRNN** sobre el grafo vial extiende la estimación a intersecciones sin cámara (objetivo MAPE≤15%).
3. **Co-simulación y evaluación**: la demanda estimada alimenta **SUMO/TraCI**; se evalúan **Webster dinámico** y **aprendizaje por refuerzo (PPO/DQN)** contra la línea base de tiempo fijo, con interfaz web interactiva de código abierto.

### Trabajo previo que extiende

El grupo de investigación (Quito, Barbecho, Alvarado — reporte institucional UCuenca-DEET 2025, acceso restringido) construyó un prototipo de gemelo digital **bidireccional** para **una sola intersección**, con tráfico 100% sintético (SUMO) y detectores de lazo inductivo simulados (tecnología ausente en Cuenca). SynchroCity supera esas 3 limitaciones simultáneamente: (1) red de ≥3 intersecciones con fusión espacio-temporal STGCN/DCRNN, (2) 3 fuentes de datos heterogéneas reales en vez de solo simulación, (3) detectores reales compatibles con cualquier cámara IP (YOLOv8+ByteTrack) en vez de lazos simulados.

## Pregunta de investigación

*¿En qué medida una sombra digital sustentada en fusión de datos heterogéneos puede caracterizar con fidelidad el estado de la red vial de Cuenca y constituirse en entorno de evaluación de algoritmos de control semafórico adaptativo, reduciendo el retraso vehicular y la huella de carbono respecto al control de tiempo fijo?*

## Objetivos (v3, histórico)

**General**: Diseñar e implementar SynchroCity, sombra digital de tráfico urbano para Cuenca sustentada en fusión bayesiana de datos heterogéneos, que caracterice la congestión en intersecciones críticas y sirva de entorno de evaluación comparativa de algoritmos CSA.

**Específicos**:
- **OE1**: Revisión sistemática PRISMA 2020 (IEEE Xplore, Scopus, ACM DL, Web of Science) sobre sombras digitales de tráfico, visión por computadora vehicular, fusión de datos heterogéneos en ITS y CSA.
- **OE2**: Módulo de visión por computadora en ≥3 intersecciones críticas de Cuenca; dataset **Cuenca-ITS** (≥3,000 fotogramas anotados); CPE≤5% en hora pico.
- **OE3**: Modelo de fusión bayesiana (visión + Google Maps/Waze + históricos DGM/EMOV-EP) para intersecciones sin cámara; MAPE≤15% vs. ground-truth de visión.
- **OE4**: Evaluar y comparar Webster dinámico vs. RL multi-agente (PPO/DQN) contra línea base de tiempo fijo, en retraso medio/longitud de cola/tiempo de viaje/CO2/NOx, co-simulación SUMO/TraCI con red calibrada (GEH≤5 en 85% de aforos), ≥30 réplicas por escenario.
- **OE5**: Publicación en revista Q1/Q2 + ponencia internacional + repositorio open source reproducible.

## Metodología (v3, histórico: 5 fases, OE1-OE5)

1. **Revisión del estado del arte** (OE1) — PRISMA 2020 adaptado, descriptores: digital shadow/twin, traffic signal control, computer vision, data fusion, ITS, adaptive signal control, Bayesian fusion, reinforcement learning, SUMO.
2. **Visión por computadora** (OE2) — 35 intersecciones candidatas (ej. Av. de las Américas + Ordóñez Lasso, Huayna Cápac + Gran Colombia), anotación semi-automática (RoboFlow, VGGAnnotator, SAM), clases: automóvil/camioneta/bus/motocicleta/triciclo. Compara YOLOv8x, YOLO-NAS, RF-DETR + ByteTrack (+ReID OSNet); métricas mAP50, MOTA, IDF1, CPE. Homografía plana con limitación declarada (pendientes del centro histórico → error de proyección, umbral 0.8 m).
3. **Fusión de datos heterogéneos** (OE3; teoría, supuestos y pendientes en [[../conceptos/fusion-bayesiana-de-datos]]) — ETL a intervalos 1min/5min; fusión bayesiana ponderada por inversa de varianza (Ecuación 1: `q̂ᵢ(t) = Σ wₖ·qₖ,ᵢ(t) / Σwₖ`, `wₖ=1/σₖ²`); extensión espacio-temporal vía STGCN/DCRNN sobre grafo vial `G=(V,E)`; validación leave-one-out; jerarquía de validación explícita (aforo manual = ground-truth primario, visión = silver standard).
4. **Evaluación de algoritmos CSA** (OE4) — línea base tiempo fijo (tlLogic SUMO); Webster dinámico (válido en régimen subsaturado `x<1`) vs. RL multi-agente (MDP: estados=conteos fusionados+fase activa, acciones=extensión/cambio de fase con verde mínimo 5s, recompensa=−retraso medio, agentes independientes con coordinación por mensajes vecinos); emisiones vía HBEFA 3.1 (limitación declarada: factores de flota europea, Cuenca tiene flota mixta con motos/triciclos); calibración por recocido simulado (GEH≤5 en 85% de aforos).
   - **En el PDF vigente (Final_4, secc. 4.4–4.5)** esto cambió: la evaluación es la Fase 5 (OE5); Webster solo con **x < 0,85**; emisiones con **HBEFA 4.2** corregido por altitud, flota y combustible; agente **centralizado** (CTDE si no escala), decisión cada 5 s con verde 5–90 s y todo rojo de 3 s. Detalle en [[../conceptos/sumo-traci]].
5. **Difusión** (OE5) — artículo Q1/Q2, ponencia (VEHITS 2027 / IEEE ITSC 2027), repositorio GitHub reproducible, socialización con EMOV-EP y GAD Cuenca.

## Recursos disponibles

Servidor DEET (AMD EPYC 7702P 64 núcleos, 512GB RAM, NVIDIA RTX 3090) para entrenamiento/RL/SUMO paralelo; NVIDIA Jetson Orin Nano (8GB, TensorRT) para inferencia en borde; SUMO 1.20, Python 3.11, PyTorch, Ultralytics YOLO, OpenCV, TraCI/LibSUMO, Three.js/Leaflet.js; Google Maps Platform + Waze for Cities (programa académico); datos DGM/EMOV-EP vía convenio institucional; Git institucional UCuenca + Google Drive/OneDrive.

## Cronograma (3 etapas, nov 2026 – dic 2027)

E1 (nov 2026 – feb 2027): cierre de la revisión sistemática (OE1), adquisición de datos y construcción Cuenca-ITS (OE2). E2 (mar – jul 2027): módulo de fusión bayesiana y validación espacio-temporal (OE3), inicio de evaluación CSA (OE4). E3 (ago – dic 2027): evaluación CSA completa, redacción de artículo y cierre (OE5). Detalle y ruta crítica en [[cronograma]]; la tabla completa está en la Tabla 2 del protocolo corregido.

**Riesgos principales**: no conseguir acceso a cámaras municipales (mitigación: cámaras IP propias en intersecciones piloto); restricciones de ToS de Google Maps (mitigación: migrar a OSM+TomTom Flow); convenio Waze no aprobado (mitigación: solo Google Maps + históricos); datos históricos incompletos (mitigación: cruce de fuentes + limpieza manual); costo computacional del RL (mitigación: Webster dinámico de respaldo, PPO paralelo); generalización a clases minoritarias como motos/triciclos (mitigación: sobremuestreo + data augmentation).

## Resultados esperados

Dataset Cuenca-ITS público (≥3,000 fotogramas); pipeline de visión CPE≤5%; modelo de fusión MAPE≤15% con degradación controlada verificada; **criterios de éxito** (hipótesis de trabajo, no precomprometidos): reducción del retraso medio ≥20% y de emisiones CO2 ≥10% vs. ciclo fijo; artículo Q1/Q2 + ponencia internacional; plataforma SynchroCity operativa en ≥5 intersecciones reales, open source.

## Consideraciones éticas

Cumplimiento LOPDP (Ecuador): anonimización automática de matrículas/rostros antes de almacenamiento permanente; dataset público sin fotogramas identificables; acceso a cámaras municipales vía convenio institucional + aval del Comité de Ética UCuenca; repositorio público solo con modelos/métricas agregadas, nunca video crudo.

## Versión corregida por los revisores (julio 2026)

Deltas respecto a lo descrito arriba, según [[correcciones-protocolo]]: alcance mínimo viable de **2 intersecciones instrumentadas** (grafo híbrido de 5 nodos con 3 estimados), **OE5** nuevo de evaluación de CSA (Webster fijo / dinámico / RL, Wilcoxon pareada α=0,05) y **OE6** de difusión, Webster válido solo con **x<0,85**, emisiones con **HBEFA 4.2** y correcciones por altitud/flota, red vial y capa de tráfico desde **OpenStreetMap** en vez de Google Maps, "resultados esperados" → "criterios de éxito verificables", verbo "Desarrollar", y difusión a VEHITS/ITSC **2027**. Difusión: [[material-difusion]]. Estado: **pendiente de decidir cuál es la línea vigente**.

## Conexión con módulos

Metodología (PRISMA) → [M1](../modulos/m1-sistemas-investigacion.md) — ver precursor directo en [[../entidades/proyecto-final-iot-ciudades-inteligentes]]. Modelado del sistema de tráfico (espacio-temporal, series) → [M7](../modulos/m7-modelado-identificacion.md). Optimización (RL, calibración) → [M3](../modulos/m3-matematicas-avanzadas.md), [M4](../modulos/m4-ciencia-datos.md). Grafos/ruteo/percolación/fusión → [M5](../modulos/m5-redes-complejas.md), ver [[../entidades/synchrocity-algoritmos-m5]] para el detalle algoritmo por algoritmo (Dijkstra/Floyd-Warshall para enrutamiento, K-means/Louvain para clasificación de congestión, percolación para degradación controlada).
