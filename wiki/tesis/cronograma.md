---
tipo: tesis
tags: [tesis, cronograma, synchrocity]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-11-24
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

### Riesgo técnico añadido: versión de SUMO (no está en la Tabla 3)

Añadido el 2026-11-24 a partir de la demo de [Digital_Shadows](../entidades/digital-shadows-repositorio.md); no figura en el protocolo.

- **Riesgo:** SUMO hace caer el proceso (segfault) desde la **1.18.0** hasta la 1.28.0, la última, con dos vehículos en conflicto dentro de un cruce con enlaces internos. La sombra de visión del grupo se cae sin mensaje con cualquiera de esas versiones. La reproducción mínima no usa TraCI, así que el fallo es de SUMO y no del pipeline. Si la red SUMO de SynchroCity (Act 4.1, etapa E2) tiene cruces con giros a la izquierda de varios carriles, podría tocarlo; no se ha comprobado con esa red.
- **Mitigación:** **fijar SUMO 1.12.0** (`eclipse-sumo`, `traci` y `sumolib` en la misma versión) en cada entorno y en la documentación de la tesis, y no actualizar con `pip install` sin versión. 1.17.0 tampoco es un reemplazo exacto: cambia `exit_frames` en 8 vehículos del demo.
- **Estado:** reportado a SUMO como [eclipse-sumo/sumo#19197](https://github.com/eclipse-sumo/sumo/issues/19197) (2026-11-24, sin respuesta). Revisarlo antes de cualquier cambio de versión; si se actualiza, repetir la prueba `docs/sumo_crash_1_18/run_repro.sh` de Digital_Shadows y comparar los resultados con 1.12.0.
- **Pendiente:** confirmar con el director que la red del grupo publicada en el issue no es problema.

## Ver también

[[protocolo]] para el detalle completo de fases y objetivos específicos. [estudio/pendientes.md](../estudio/pendientes.md) para entregas de tesis con fecha próxima.
