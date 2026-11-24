---
tipo: sintesis
modulo: [M4, M7, M8]
tags: [tesis, oe1, prisma, control-semaforico, sombra-digital, fusion-de-datos]
fecha_creacion: 2026-10-27
fecha_actualizacion: 2026-11-24
fuentes: 108
estado: activo
---

# OE1: síntesis provisional de los 53 estudios incluidos

Resumen de lo que dice la hoja `Extracción` tras cerrar la lectura de texto completo el 27-oct-2026 (108 de 733 informes evaluados, 53 incluidos; actualizado el 28-oct tras añadir 3 informes y verificar los textos; ver [bitácora](../tesis/bitacora.md)). Es provisional: los datos de extracción son una lectura asistida sin verificar y la calidad Q1–Q8 es una propuesta mía sin verificar. Sirve de borrador para [estado del arte](../tesis/estado-del-arte.md) y para el apartado de brechas del protocolo.

## Qué se encontró

| Aspecto | Resultado (53 estudios) |
|---|---|
| Años | 2018 a 2026; 35 de 53 son de 2023 en adelante |
| Capa | 41 Núcleo y 12 Contexto |
| Validación | 40 solo en simulación; 1 en campo (R0604) y 3 mixtos (R0164, R0627, R0673); los demás (9) son prototipos, datos reales o no reportan validación |
| Simulador | SUMO domina (alrededor de 24 estudios, solo o combinado), seguido de VISSIM (7) y CityFlow (5) |
| Algoritmo | RL profundo en 16 estudios; visión (YOLO o CNN) en 15; predicción con LSTM, GNN o TCN en 6; gemelo digital en 7 |
| Línea base | casi siempre tiempo fijo o accionado; pocos comparan contra otro control adaptativo |
| Mejora reportada | 29 estudios dan un porcentaje (mejor caso de cada uno): de 15,5 % a 77 %, con mediana de 30 % |
| Región | 2 de América Latina: Quito (R0800) y Colombia (R0164); predominan India, China y EE. UU. |

## Calidad metodológica (Q1–Q8, propuesta de Claude, a revisar)

Media de 4,94 sobre 8 (62 %), mediana 5,0, rango de 2,5 a 7,0. Por ítem (máximo 1):

| Ítem | Media | Lectura |
|---|---|---|
| Q1 objetivos claros | 0,99 | casi todos |
| Q4 línea base explícita | 0,76 | buena, aunque casi siempre es tiempo fijo |
| Q3 datos descritos | 0,74 | aceptable |
| Q2 método reproducible | 0,72 | aceptable |
| Q7 limitaciones | 0,50 | solo la mitad las declara con claridad |
| Q6 métricas con variabilidad | 0,52 | pocos reportan desviación o réplicas |
| Q5 validación | 0,49 | refleja el predominio de la simulación |
| Q8 código o datos | 0,23 | es lo más débil: casi nadie publica código |

Los de mayor puntaje (6 o más): R0164, R0165, R0252, R0433, R0468, R0560, R0580, R0595, R0857, R0865 y R0981. Los de menor (3,5 o menos): R0156, R0225, R0226, R0249, R0399, R0422 y R0688. Que casi nadie comparta código ni reporte variabilidad refuerza el aporte de OE4 y OE5 (repositorio reproducible, ≥30 réplicas, Wilcoxon).

## Brechas que se desprenden

1. **Ningún estudio usa fusión bayesiana** de datos heterogéneos para el control semafórico. Es el núcleo de OE3 de la tesis y queda sin antecedente directo.
2. **Casi todo es simulación.** Solo 1 validación en campo (más 3 mixtas), así que el uso de una sombra digital como puente entre simulación y realidad no tiene respaldo empírico fuerte.
3. **Gemelos digitales sin sombra.** Hay 7 estudios con gemelo digital, pero ninguno describe una sincronización unidireccional físico→virtual como la de SynchroCity. Una búsqueda dirigida posterior (28-oct, fuera de PRISMA) halló una sombra digital de movilidad urbana (UM-DS, Málaga, 2026) que no trata control semafórico ni visión; ver [marco comparativo](../tesis/marco-comparativo.md).
4. **Pocos casos latinoamericanos.** Solo 2, y ninguno con visión más fusión en una ciudad de tamaño medio como Cuenca.
5. **Comparaciones débiles.** Las mejoras se miden contra tiempo fijo, lo que infla el porcentaje; faltan comparaciones contra otros controles adaptativos con réplicas y pruebas estadísticas (OE5 sí las prevé: ≥30 réplicas y Wilcoxon).

## Conexión con la maestría

- **M8 (informática industrial):** R0595 implementa el control con lógica de escalera en un PLC, el mismo tipo de puente que se trabajó en el módulo.
- **M5 (redes complejas):** el control multiintersección con grafos (R0113, R0865 PressLight) se enlaza con [synchrocity-algoritmos-m5](../entidades/synchrocity-algoritmos-m5.md).
- **M4 y M7:** la predicción de tráfico (LSTM, GNN) y la identificación de modelos alimentan la parte de fusión y estimación.

## Reservas

- Los 108 evaluados no son una muestra aleatoria (predominan los de acceso abierto y los que se pudieron descargar); queda declarado como limitación en el diagrama PRISMA.
- Los porcentajes de mejora no son comparables entre sí (distintas métricas, escenarios y líneas base).
- El cribado de título y resumen lo hizo un solo revisor, sin segundo revisor independiente; queda declarado como limitación.

## Véase también

[Artículo del SLR (OE1) en formato IEEE](../entidades/slr-articulo-oe1.md) — la redacción de esta revisión en inglés y español, alineada con el Anexo 1, con el PR abierto al director (2026-11-24).
