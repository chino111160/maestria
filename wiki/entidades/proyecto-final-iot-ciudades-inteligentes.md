---
tipo: entidad
modulo: [M1]
tags: [proyecto, iot, smart-cities, revision-sistematica, cuenca]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-12-03
fuentes: 1
estado: activo
---

# Proyecto final M1: revisión sistemática — "Modelo IoT para Ciudades Inteligentes aplicado a Cuenca, Ecuador"

Trabajo Final de [[revision-sistematica-prisma]] (40 pts), 23 páginas, entregado por el usuario. **Precursor directo de la tesis** — mismo dominio (ciudad inteligente, Cuenca) aplicado al procesamiento de señales y comunicaciones en vez de control de tráfico específicamente, pero con solapamiento fuerte (movilidad/gestión de tráfico aparece explícitamente como una de las mayores oportunidades de negocio en Smart Cities).

## Línea de investigación

Ingeniería Eléctrica — Procesamiento Digital de Señales y Comunicaciones aplicado a IoT para Smart Cities, con énfasis en: (a) DSP — muestreo, filtrado, análisis espectral, compresión; (b) comunicaciones digitales — canales urbanos, LPWAN, 5G, redes de sensores; (c) arquitecturas IoT con procesamiento embebido — edge computing, tiempo real, eficiencia energética.

## Preguntas de investigación (RQ1-RQ5)

1. ¿Qué técnicas de DSP se han empleado en IoT para Smart Cities?
2. ¿Qué tecnologías de comunicaciones inalámbricas se han implementado?
3. ¿Cómo se integran DSP y comunicaciones en arquitecturas edge/fog?
4. ¿Qué modelos de canal y mitigación de interferencias se han considerado?
5. ¿Cuáles son las limitaciones, desafíos y vacíos de investigación?

## Estrategia de búsqueda

Fuentes: IEEE Xplore, ScienceDirect, SpringerLink, Scopus, estándares (ITU-T, IEEE, 3GPP, LoRa Alliance, OASIS). Periodo: **2020-2026**. Cadenas de búsqueda combinando DSP/IoT/urban monitoring, LPWAN/LoRaWAN/NB-IoT, edge computing, 5G/6G, IA-driven signal processing.

**Criterios de inclusión**: publicaciones 2020-2026, enfoque en capa física/enlace, contenido matemático riguroso, validación experimental o simulación, relevancia para ciudades intermedias. **Exclusión**: enfoques puramente de aplicación/software, IoT no urbano, sin análisis técnico-cuantitativo, duplicidad sin innovación.

## Resultado: 28 estudios primarios seleccionados

Tabla de extracción completa con base de datos, título, año, autor, metodología y observaciones — todos artículos IEEE reales (2020-2026): 6G, DSP distribuido, IoT big data, seguridad IoT, edge AI, LPWAN (LoRa/NB-IoT), 5G latencia crítica, deep learning en capa física, compresión adaptativa, IRS, blockchain para agregación segura, federated learning para escalabilidad — ver bibliografía completa en el documento original.

## Hallazgos clave (discusión técnica)

- El DSP es reconocido como componente esencial, pero su tratamiento **matemático/formal sigue siendo limitado** en la mayoría de estudios — se presenta como herramienta funcional sin modelos estadísticos/determinísticos rigurosos.
- Modelos de canal urbano siguen apoyándose en modelos empíricos simplificados (**Hata, COST-231**), cuestionables para despliegues IoT densos y heterogéneos.
- **Desconexión entre diseño de algoritmos DSP y modelos de comunicación**: el procesamiento de señales se evalúa bajo canal ideal, las comunicaciones se simulan sin considerar el procesamiento previo — impide evaluar el sistema extremo a extremo.
- Edge/fog computing carece de modelos matemáticos que describan la partición óptima del procesamiento entre nodo/borde/nube.
- Dependencia excesiva de simulaciones simplificadas sin validación cruzada analítica-simulación-experimental.

## Recomendaciones técnicas propuestas (2024+)

- **Adquisición**: DSP basado en tinyML en microcontroladores de bajo consumo, sensores con preprocesamiento neuronal, cuantificación adaptativa con IA (rango dinámico >100dB).
- **Comunicaciones**: planificación 6G-aware, protocolos *wake-up* con duty cycle <0.1%, bandas sub-GHz + mmWave/THz.
- **Procesamiento**: fusión de datos con redes neuronales (>95% precisión), detección de anomalías con autoencoders (<20ms latencia).

## Plan de despliegue propuesto para Cuenca (por fases)

- **Fase 1 (2024-2025) — Corredor del Tranvía**: 30 nodos con DSP basado en tinyML, 4 gateways con edge AI (Jetson Nano/Raspberry Pi 5), backhaul 5G privado + fibra.
- **Fase 2 (2025-2026) — Centro histórico expandido**: 80 nodos adicionales con *energy harvesting*, integración con sistema de transporte inteligente, plataforma con federated learning.
- **Fase 3 (2026-2027) — Cobertura metropolitana**: 300+ nodos heterogéneos, 6G experimental para casos críticos, sistema autónomo con IA explicable.

## Contexto de mercado (aportado por el estudiante)

Mercado global de smart cities: US$1.3 billones proyectado para 2027 (energía limpia, gestión de tráfico, seguridad digital, plataformas urbanas). Ciudades líderes en Latinoamérica: Medellín, Ciudad de México, Santiago (ranking IMD/Merca2.0).

## Por qué importa para la tesis

Este trabajo es, en la práctica, un **estudio de estado del arte ya hecho** para la infraestructura de sensado/comunicación que podría alimentar SynchroCity, la sombra digital de tráfico de la tesis: el "Corredor del Tranvía" de la Fase 1 del plan de despliegue es literalmente infraestructura de movilidad en Cuenca. Reutilizable directamente como parte de [tesis/estado-del-arte.md](../tesis/estado-del-arte.md) — pendiente de que el usuario decida si la tesis final integra esta capa de comunicaciones/DSP más allá de los tres pipelines ya definidos en el protocolo (visión, APIs externas, históricos municipales).

## Fuentes

- [`M1_Sistemas de Investigacion/proyecto final/Alavarado_Efrain_SI_TF.pdf`](<../../M1_Sistemas de Investigacion/proyecto final/Alavarado_Efrain_SI_TF.pdf>) (23 páginas, documento final entregado)
- Carpeta `proyecto final/` contiene además múltiples borradores intermedios (`1.1`, `2.1`-`2.4`, revisiones sistemáticas parciales por sub-tema — Procesamiento Digital de Señales y Ciencia de Datos), listas de papers en Excel (14/28/52 papers) — no ingeridos en detalle, el documento final los consolida.

## Ver también

[[revision-sistematica-prisma]], [[santiago-gonzalez]], [[zanella-2014-iot-smart-cities]] (antecedente fundacional de 2014, fuera del rango del TF)
