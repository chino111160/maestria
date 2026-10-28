---
tipo: tesis
modulo: [M4, M5, M7, M8]
tags: [tesis, synchrocity, act-2-1, marco-comparativo, estado-del-arte, decisiones-de-diseno]
fecha_creacion: 2026-10-27
fecha_actualizacion: 2026-10-27
fuentes: 52
estado: activo
---

# Marco comparativo y reducción del estado del arte (Act. 2.1)

Convierte los 52 estudios incluidos en la revisión del OE1 ([síntesis](../sintesis/oe1-sintesis-provisional-52-estudios.md), [bitácora](bitacora.md)) en **decisiones de diseño** para los componentes de SynchroCity (OE2 a OE5) y en una lista corta de antecedentes que conviene leer a fondo. Los conteos salen de la hoja `Extracción` y de una búsqueda de palabras clave en el texto de los 52; son lectura asistida y deben verificarse. Complementa [estado-del-arte](estado-del-arte.md) (estudios semilla y del grupo del director).

## 1. Matriz comparativa por componente

| Componente (objetivo) | Qué hace la literatura (52 estudios) | Decisión propuesta para SynchroCity | Riesgo o pendiente |
|---|---|---|---|
| **Detección y conteo (OE2)** | YOLO en al menos 13 estudios (v3 a v11; v8 en 4). Seguimiento con SORT o DeepSORT en 5. Ninguno usa ByteTrack, YOLO-NAS ni RF-DETR, ni cuantifica el error de homografía | Mantener YOLOv8x como referencia con ByteTrack, y comparar con YOLO-NAS y RF-DETR: la comparación no tiene antecedente en este corpus y es un aporte propio | Confirmar con una búsqueda dirigida que esa comparación no existe fuera de los 52 |
| **Cómputo en el borde (OE2)** | Jetson o Raspberry Pi en 10 estudios (p. ej. R0164, R0042, R0348, R0560) | Probar en un dispositivo de borde (Jetson o similar) y reportar latencia y consumo | Ningún estudio mide el error de conteo (CPE) en hora pico como lo exige el OE2 |
| **Fusión de datos (OE3)** | Fuentes externas: Google Maps o datos de multitud (R0331, R0348, R0681), vehículos flotantes y sondas (R0653, R0249), V2X (R0202, R0224). **Ninguno hace fusión bayesiana** (las 3 menciones son de contexto o de sustracción de fondo) | La fusión bayesiana con validación leave-one-out es el diferencial de la tesis. Precedentes más cercanos: R0331 y R0681 | Sin antecedente directo: hay que justificar el modelo desde M4 y M7, no desde el corpus |
| **Sombra o gemelo digital (OE4)** | 7 estudios con gemelo digital (R0003, R0057, R0121, R0113, R0042, R0064, R0141); SUMO en unos 24, TraCI en 7, PTV-Vissim en 2 | SUMO con TraCI y una definición explícita de **sombra** (sincronización unidireccional) frente al uso laxo de «gemelo digital» | R0064 es un «gemelo simulado» con sensores IoT virtuales, no una réplica de un sistema real |
| **Algoritmos de control y línea base (OE5)** | Casi todos comparan contra tiempo fijo (la ventaja se infla). Webster en 7, SOTL en 5, Max-Pressure en 6. DQN en 14, PPO en 4, MARL en 19 | El plan del OE5 (tiempo fijo, Webster dinámico, RL con PPO o DQN) es coherente con el corpus. Considerar Max-Pressure como benchmark adicional | PPO tiene pocos antecedentes frente a DQN; justificar la elección |
| **Métricas y estadística (OE5)** | Espera o retardo en casi todos; emisiones mencionadas en 16. Prueba de Wilcoxon en 1 (R0003), ablación en 3. Variabilidad de métricas con media de 0,52 sobre 1 | Mantener retardo, cola y CO₂ (HBEFA), 30 réplicas y Wilcoxon pareado: es un estándar por encima del de la mayoría | Ninguno |
| **Validación** | 40 solo en simulación; 2 en campo (R0604, R0629) y 2 mixtos (R0164, R0627) | La sombra digital sirve de puente entre la simulación y los 2 nodos con cámara real | Los resultados siguen siendo en simulación para los 3 nodos estimados |
| **Contexto regional** | Solo Quito (R0800, modelo basado en agentes del ciclo semafórico, no es control) y Colombia (R0164) | Citar R0164 y R0800 como los antecedentes regionales más cercanos | R0164 usa YOLOv3 y no fusión; R0800 no valida con visión |

## 2. Reducción del estado del arte: antecedentes clave

Doce estudios para leer a fondo antes de redactar el artículo (los puntajes Q son de calidad sobre 8):

| ID | Por qué importa para SynchroCity | Q |
|---|---|---|
| R0003 | GCN más RL en un gemelo digital borde-nube; el único con Wilcoxon | 5,5 |
| R0057 | Gemelo digital con control adaptativo (DT1 y DT2) frente a un adaptativo por densidad | 5 |
| R0121 y R0113 | DGMARL con gemelo digital sobre una red real; base para el grafo multiintersección | 4,5 y 5 |
| R0560 | YOLOv8 más PPO en SUMO (−30 % de espera); la mejor calidad (7) y con material en un repositorio público | 7 |
| R0468 | MARL con detección por cámaras de infraestructura, SUMO más CARLA | 6,5 |
| R0164 | Antecedente latinoamericano, RL con YOLOv3 en Raspberry Pi, validación mixta | 6,75 |
| R0331 | Control adaptativo con datos de multitud fusionados (tipo Google) | 4,5 |
| R0141 | Gemelo digital con red TCN y atención, comparado con Webster | 5 |
| R0595 | Control por lógica de escalera en un PLC más detección con CNN; puente con M8 | 6,5 |
| R0389 | Visión por rejilla que interfiere con el controlador de señales (VDOT, SUMO) | 5,5 |
| R0042 | YOLOv11 más DQN con módulo de gemelo digital en Raspberry Pi y Arduino | 5,5 |
| R0865 y R0857 | PressLight y FRAP: referencia de RL con Max-Pressure, en CityFlow y con código o datos públicos en parte | 6,5 |

Los de menor calidad (R0156, R0225, R0226, R0249, R0399, R0422, R0688) se citan solo como contexto, no como evidencia.

## 3. Conexión con los módulos

- **M4 (ciencia de datos):** la predicción con LSTM, ARIMA y GNN (R0337, R0141) ofrece modelos de referencia para el estimador de los 3 nodos sin cámara.
- **M5 (redes complejas):** el control multiintersección con grafos (R0113, R0865, R0981) se enlaza con [synchrocity-algoritmos-m5](../entidades/synchrocity-algoritmos-m5.md).
- **M7 (modelado e identificación):** solo 1 estudio menciona el filtro de Kalman (R0389), por lo que la fusión con [filtro de Kalman](../conceptos/filtro-de-kalman.md) y la estimación bayesiana tienen espacio como aporte.
- **M8 (informática industrial):** R0595 (PLC con lógica de escalera) y los 10 estudios de borde apuntan al puente entre el detector y el controlador.

## 4. Decisiones propuestas y lo que falta confirmar

1. Detector YOLOv8x con ByteTrack y comparación con YOLO-NAS y RF-DETR (decisión del tesista).
2. Mantener SUMO con TraCI, y calibrar con los conteos de la sombra digital (OE4).
3. Conservar los tres esquemas del OE5 y valorar Max-Pressure como cuarto benchmark.
4. Búsqueda dirigida (fuera de PRISMA) de detectores, homografía y fusión bayesiana para confirmar los vacíos antes de redactar el artículo.
5. Verificar la extracción y la calidad Q1–Q8 de los doce antecedentes clave leyendo los PDF completos.
