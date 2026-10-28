---
tipo: sintesis
modulo: [M4, M7, M8]
tags: [tesis, oe1, prisma, control-semaforico, sombra-digital, fusion-de-datos]
fecha_creacion: 2026-10-27
fecha_actualizacion: 2026-10-27
fuentes: 105
estado: activo
---

# OE1: síntesis provisional de los 52 estudios incluidos

Resumen de lo que dice la hoja `Extracción` tras cerrar la lectura de texto completo el 27-oct-2026 (105 de 733 informes evaluados, 52 incluidos; ver [bitácora](../tesis/bitacora.md)). Es provisional: los datos de extracción son una lectura asistida sin verificar y la calidad Q1–Q8 no está puntuada. Sirve de borrador para [estado del arte](../tesis/estado-del-arte.md) y para el apartado de brechas del protocolo.

## Qué se encontró

| Aspecto | Resultado (52 estudios) |
|---|---|
| Años | 2018 a 2026; 34 de 52 son de 2023 en adelante |
| Capa | 40 Núcleo y 12 Contexto |
| Validación | 40 solo en simulación; 2 en campo (R0604, R0629) y 2 mixtos (R0164, R0627); los demás (8) son prototipos, datos reales o no reportan validación |
| Simulador | SUMO domina (alrededor de 24 estudios, solo o combinado), seguido de VISSIM (7) y CityFlow (5) |
| Algoritmo | RL profundo en 16 estudios; visión (YOLO o CNN) en 15; predicción con LSTM, GNN o TCN en 5; gemelo digital en 7 |
| Línea base | casi siempre tiempo fijo o accionado; pocos comparan contra otro control adaptativo |
| Mejora reportada | 17 estudios dan un porcentaje: de 15,5 % a 43,9 %, con la mayoría entre 17 % y 30 % |
| Región | 2 de América Latina: Quito (R0800) y Colombia (R0164); predominan India, China y EE. UU. |

## Brechas que se desprenden

1. **Ningún estudio usa fusión bayesiana** de datos heterogéneos para el control semafórico. Es el núcleo de OE3 de la tesis y queda sin antecedente directo.
2. **Casi todo es simulación.** Solo 2 validaciones en campo (más 2 mixtas), así que el uso de una sombra digital como puente entre simulación y realidad no tiene respaldo empírico fuerte.
3. **Gemelos digitales sin sombra.** Hay 7 estudios con gemelo digital, pero ninguno describe una sincronización unidireccional físico→virtual como la de SynchroCity.
4. **Pocos casos latinoamericanos.** Solo 2, y ninguno con visión más fusión en una ciudad de tamaño medio como Cuenca.
5. **Comparaciones débiles.** Las mejoras se miden contra tiempo fijo, lo que infla el porcentaje; faltan comparaciones contra otros controles adaptativos con réplicas y pruebas estadísticas (OE5 sí las prevé: ≥30 réplicas y Wilcoxon).

## Conexión con la maestría

- **M8 (informática industrial):** R0595 implementa el control con lógica de escalera en un PLC, el mismo tipo de puente que se trabajó en el módulo.
- **M5 (redes complejas):** el control multiintersección con grafos (R0113, R0865 PressLight) se enlaza con [synchrocity-algoritmos-m5](../entidades/synchrocity-algoritmos-m5.md).
- **M4 y M7:** la predicción de tráfico (LSTM, GNN) y la identificación de modelos alimentan la parte de fusión y estimación.

## Reservas

- Los 105 evaluados no son una muestra aleatoria (predominan los de acceso abierto y los que se pudieron descargar); queda declarado como limitación en el diagrama PRISMA.
- Los porcentajes de mejora no son comparables entre sí (distintas métricas, escenarios y líneas base).
- El cribado de título y resumen aún no tiene el kappa del segundo revisor.
