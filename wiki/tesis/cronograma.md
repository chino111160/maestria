---
tipo: tesis
tags: [tesis, cronograma, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Cronograma de tesis — SynchroCity

Fuente cruda: [`../../tesis/cronograma presentacion.pdf`](<../../tesis/cronograma presentacion.pdf>) (1 página, resumen visual) y Tabla 2/3 de [`../../reciclaje/tesis/sombra digital/actualizado_v3.pdf`](<../../reciclaje/tesis/sombra digital/actualizado_v3.pdf>) (fuente detallada, ya volcada en [[protocolo]]).

## Hitos por semestre (3 semestres, jul 2026 – dic 2027)

| Semestre | Periodo | Objetivos activos | Actividades principales |
|---|---|---|---|
| **S1** | Jul–Dic 2026 | OE1, OE2 | Revisión sistemática PRISMA (Act 1.1); adquisición de datos y construcción del dataset Cuenca-ITS (Act 2.1-2.4: selección de intersecciones, anotación, entrenamiento/comparación de detectores YOLOv8x/YOLO-NAS/RF-DETR+ByteTrack) |
| **S2** | Ene–Jun 2027 | OE2 (cierre), OE3, OE4 (inicio) | Cierre del pipeline de visión; diseño e implementación del modelo de fusión bayesiana y validación espacio-temporal STGCN/DCRNN (Act 3.1-3.3); inicio de evaluación CSA (Webster dinámico, preparación del entorno SUMO/TraCI) |
| **S3** | Jul–Dic 2027 | OE4 (cierre), OE5 | Evaluación comparativa completa (Webster vs. PPO/DQN, ≥30 réplicas por escenario, Act 4.1-4.4); redacción de artículo Q1/Q2, ponencia y cierre del repositorio reproducible (Act 5.1-5.2) |

## Riesgos y mitigaciones (Tabla 3 del protocolo)

| Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|
| No conseguir acceso a cámaras municipales | Media | Alto | Desplegar cámaras IP propias en intersecciones piloto |
| Restricciones de ToS de Google Maps | Media–Alta | Medio | Migrar a OpenStreetMap + TomTom Flow API |
| Convenio Waze for Cities no aprobado | Media | Medio | Usar solo Google Maps + fuentes históricas como respaldo |
| Datos históricos incompletos/inconsistentes | Media | Medio–Alto | Cruzar múltiples fuentes; limpieza manual |
| Costo computacional elevado del RL | — | — | Webster dinámico como respaldo; PPO con paralelismo distribuido |
| Generalización a clases minoritarias (motos, triciclos) | Alta | — | Sobremuestreo de clases raras; data augmentation geométrico y fotométrico |

## Ver también

[[protocolo]] para el detalle completo de fases y objetivos específicos. [estudio/pendientes.md](../estudio/pendientes.md) para entregas de tesis con fecha próxima.
