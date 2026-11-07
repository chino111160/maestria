---
tipo: tesis
tags: [tesis, cronograma, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-11-06
fuentes: 1
estado: activo
---

# Cronograma de tesis — SynchroCity

Fuente cruda: [`../../tesis/cronograma presentacion.pdf`](<../../tesis/cronograma presentacion.pdf>) (1 página, resumen visual) y Tabla 2/3 de [`reciclaje/tesis/sombra digital/actualizado_v3.pdf`](<../../reciclaje/tesis/sombra digital/actualizado_v3.pdf>) (fuente detallada, ya volcada en [[protocolo]]).

## Hitos por etapa (3 etapas, nov 2026 – dic 2027)

El periodo es de **14 meses**, de noviembre de 2026 a diciembre de 2027, repartido en tres etapas (decisión del 2026-11-06; antes el cronograma se escribía por semestres desde julio de 2026). Se usa «etapa» para no confundirla con las 6 fases de la metodología. Actividades según la Tabla 2 del protocolo corregido (6 OE).

| Etapa | Periodo | Objetivos activos | Actividades principales |
|---|---|---|---|
| **E1** | Nov 2026 – Feb 2027 | OE1 (cierre), OE2, OE3 (inicio) | Act 1.1: la revisión sistemática PRISMA se ejecutó el 27-oct-2026, antes de abrirse el periodo, y se documenta y cierra aquí; Act 2.1 marco comparativo; Act 2.2 adquisición de video, anonimización y dataset Cuenca-ITS (inicio); Act 3.1 integración OSM, EMOV-EP y grafo de 5 nodos (inicio) |
| **E2** | Mar – Jul 2027 | OE2 (cierre), OE3, OE4 (inicio), OE6 (inicio) | Act 2.2 (cont.), 2.3 entrenamiento y comparación de detectores, 2.4 seguimiento en el borde; Act 3.1 a 3.3 ETL, fusión bayesiana y validación LOO; Act 4.1 a 4.3 red SUMO, MDP de RL e interfaz (inicio); Act 6.1 redacción. Es la etapa más cargada: diez actividades en cinco meses |
| **E3** | Ago – Dic 2027 | OE4 (cierre), OE5, OE6 | Act 4.1 a 4.3 (cierre); Act 5.1 evaluación comparativa y ablación; Act 5.2 estadística (Wilcoxon, IC 95 %) y emisiones HBEFA 4.2; Act 6.1 y 6.2 artículo, sometimiento a VEHITS/ITSC 2027 (planificado para el tercer trimestre de 2027) y defensa |

**Ruta crítica:** OE2 → OE3 → OE4 → OE5. Un retraso en E2 se traslada a E3, que ya concentra la evaluación, la redacción y la defensa; conviene reservar colchón allí. Copia vigente del protocolo con este cronograma: `tesis/sombra digital/Final/MCIE_corregido/protocolo_kitchenham/` (`.tex` versionado, PDF local).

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
