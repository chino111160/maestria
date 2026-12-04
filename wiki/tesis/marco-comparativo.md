---
tipo: tesis
modulo: [M4, M5, M7, M8]
tags: [tesis, synchrocity, act-2-1, marco-comparativo, estado-del-arte, decisiones-de-diseno]
fecha_creacion: 2026-10-27
fecha_actualizacion: 2026-10-28
fuentes: 53
estado: activo
---

# Marco comparativo y reducción del estado del arte (Act. 2.1)

Convierte los 53 estudios incluidos en la revisión del OE1 ([síntesis](../sintesis/oe1-sintesis-provisional-52-estudios.md), [bitácora](bitacora.md)) en **decisiones de diseño** para los componentes de SynchroCity (OE2 a OE5) y en una lista corta de antecedentes que conviene leer a fondo. Los conteos salen de la hoja `Extracción` y de una búsqueda de palabras clave en el texto de los 52; son lectura asistida y deben verificarse. El 28-oct se añadió una **búsqueda dirigida** (apartado 4) que corrigió dos afirmaciones de la primera versión. Complementa [estado-del-arte](estado-del-arte.md) (estudios semilla y del grupo del director).

## 1. Matriz comparativa por componente

| Componente (objetivo) | Qué hace la literatura | Decisión propuesta para SynchroCity | Aporte o riesgo (tras la búsqueda dirigida) |
|---|---|---|---|
| **Detección y conteo (OE2)** | En los 53: YOLO en al menos 13 (v3 a v11; R0433 usa YOLOv8 con ByteTrack para predecir el tiempo de verde), SORT, DeepSORT o ByteTrack en 5. Fuera de los 53: **ByteTrack es habitual** en conteo vehicular, y hay trabajos con YOLOv8 o RT-DETR más ByteTrack | YOLOv8x con ByteTrack como referencia; comparar con YOLO-NAS y RF-DETR | La novedad no es el detector ni el tracker, sino medir el error de conteo (CPE) en hora pico, en intersecciones semaforizadas de una ciudad intermedia latinoamericana, enlazado con el control |
| **Calibración y homografía (OE2)** | Existen trabajos de homografía y calibración de cámaras de tráfico para velocidad y localización | Cuantificar el error de homografía y su efecto en el conteo, incluida la pendiente | No se encontró aún quién propague ese error al conteo y a la fusión; sigue abierto |
| **Cómputo en el borde (OE2)** | Jetson o Raspberry Pi en 10 de los 53 | Probar en un dispositivo de borde y reportar latencia y consumo | Ningún estudio de los 52 mide el CPE en hora pico |
| **Fusión de datos (OE3)** | En los 53: Google o datos de multitud (R0331, R0348, R0681), vehículos flotantes (R0653, R0673, R0249), V2X (R0202, R0224); ninguna bayesiana. Fuera: **fusión bayesiana y Kalman sí existen para estimar el estado del tráfico** (red bayesiana V2X con Bluetooth, filtro de Kalman con vehículos flotantes en intersecciones, revisiones de fusión multifuente) | Fusión bayesiana con validación leave-one-out; apoyarse en esos trabajos de estimación | El diferencial es unirla con cámara, API e históricos municipales para un control adaptativo dentro de una sombra digital; hay antecedentes en estimación, no en ese conjunto |
| **Sombra o gemelo digital (OE4)** | 7 «gemelos» en los 53 (SUMO en unos 24, TraCI en 7). Fuera: **UM-DS (IEEE Software 2026, Málaga)**, sombra digital de movilidad urbana que integra datos heterogéneos en tiempo real e históricos y se conecta a SUMO | SUMO con TraCI y una definición explícita de sombra unidireccional; citar UM-DS como el antecedente conceptual más cercano | UM-DS no trata control semafórico ni visión: la diferencia de SynchroCity es evaluar algoritmos de control sobre la sombra |
| **Algoritmos de control y línea base (OE5)** | Casi todos comparan contra tiempo fijo. Webster en 7, SOTL en 5, Max-Pressure en 6. DQN en 14, PPO en 4, MARL en 19 | Tiempo fijo, Webster dinámico y RL (PPO o DQN); Max-Pressure como cuarto benchmark opcional | Justificar PPO frente a DQN |
| **Métricas y estadística (OE5)** | Retardo en casi todos; emisiones en 16; Wilcoxon en 1 (R0003, solo para pruebas de estabilidad) y prueba t en R0595; calidad de variabilidad 0,52 de 1 | Retardo, cola y CO₂ (HBEFA), 30 réplicas y Wilcoxon pareado | Estándar por encima del de la mayoría |
| **Validación** | 40 solo en simulación; 1 en campo (R0604) y 3 mixtos (R0164, R0627, R0673; este último con el primer experimento real con 100 % de vehículos conectados) | La sombra digital sirve de puente a los 2 nodos con cámara real | Los 3 nodos estimados siguen en simulación |
| **Contexto regional** | En los 53: Quito (R0800, modelo del ciclo semafórico) y Colombia (R0164). Fuera: control con DRL en Perú (2026) y conteo con redes vehiculares en Venezuela (2020) | Citar R0164, R0800 y el caso de Perú como antecedentes regionales | Ninguno une visión, fusión y sombra digital |

## 2. Reducción del estado del arte: antecedentes clave

Doce filas (14 estudios) de los 53 para leer a fondo antes de redactar el artículo (Q es la calidad sobre 8), más tres de la búsqueda dirigida:

| ID | Por qué importa para SynchroCity | Q |
|---|---|---|
| R0003 | GCN, LSTM y Transformer para pronóstico y RL en un gemelo digital borde-nube (SUMO; espera −17,4 % frente a tiempo fijo). Usa Wilcoxon solo en pruebas de estabilidad y datos de Kaggle, no una intersección real | 5,5 |
| R0057 | Gemelo digital con control adaptativo (DT1 y DT2, SUMO) frente a un adaptativo por densidad; retardo de control de −1 a −52 % según la demanda | 5 |
| R0121 y R0113 | DGMARL con gemelo digital sobre el corredor real MLK de Chattanooga, modelado en PTV-Vissim y comparado con control accionado (Eco PI −44 % y −55 % en 24 h); base para el grafo multiintersección | 4,5 y 5 |
| R0560 | YOLOv8 más PPO en SUMO (−30 % de espera); la mejor calidad (7) y con el marco publicado en GitHub | 7 |
| R0468 | MARL con detección por cámaras de infraestructura, SUMO más CARLA | 6,5 |
| R0164 | Antecedente latinoamericano (Popayán, ciudad intermedia): RL con visión por computador para medir colas, prototipo en Raspberry Pi probado por módulos y simulación (cola −29 %, espera −50 % frente a tiempo fijo) | 6,75 |
| R0331 | Control adaptativo con dos parámetros de la API de Google Traffic (tiempo de llegada y niveles de congestión) en tres intersecciones de Delhi; no es fusión multifuente | 4,5 |
| R0141 | Gemelo digital con red TCN y atención, comparado con Webster | 5 |
| R0595 | Control por lógica de escalera en un PLC más detección con CNN, SUMO y prueba t (espera de vehículos −12 a −27 %); puente con M8 | 6,5 |
| R0389 | Visión por rejilla que interfiere con el controlador de señales (VDOT, SUMO) | 5,5 |
| R0042 | YOLOv11 con reconocimiento de placas y gemelo digital para ajustar el verde, en Raspberry Pi y Arduino (SUMO; espera −18,5 %); el DQN es la línea base, no el método | 5,5 |
| R0865 y R0857 | PressLight (CityFlow, código público) y FRAP (SUMO, sin código evidente en el texto): referencia de RL con Max-Pressure y competencia de fases | 6,5 |
| UM-DS (fuera de PRISMA) | Rodríguez-Gómez et al., IEEE Software 2026, doi 10.1109/ms.2026.3659484: sombra digital de movilidad urbana en Málaga con SUMO | — |
| Zamora y Ticona (fuera de PRISMA) | DRL para control semafórico adaptativo en Perú, 2026, doi 10.1007/978-3-032-20749-4_4 (tesis de origen UTP 2025 leída solo en resumen: reporta reducciones de espera de 97,5 a 98,4 % en SUMO, magnitud que exige verificar la línea base) | — |
| Multi-Vehicle Tracking and Counting with RT-DETR and ByteTrack (fuera de PRISMA) | IEEE Access 2024, doi 10.1109/access.2024.3453249: referencia para el módulo de detección y conteo | — |

Los de menor calidad (R0156, R0225, R0226, R0249, R0399, R0422, R0688) se citan solo como contexto, no como evidencia.

### Verificación de los antecedentes clave (28-oct)

La lista tiene 12 filas pero **14 estudios** (R0121 con R0113 y R0865 con R0857 van agrupados). Se contrastaron contra su texto completo el método, el simulador, la línea base, la validación, las cifras y la disponibilidad de código. Resultado: 9 coinciden y **5 tenían imprecisiones mías** (R0042, R0857, R0003, R0121 y R0113), ya corregidas arriba:

- **R0042:** el método es YOLOv11 con reconocimiento de placas y gemelo digital; el DQN era la línea base.
- **R0857 (FRAP):** usa SUMO y no CityFlow, y no se ve código público.
- **R0003:** el Wilcoxon sirve para pruebas de estabilidad, no para comparar controladores; los datos son de Kaggle.
- **R0121 y R0113:** la «red real» es el corredor MLK de Chattanooga modelado en simulación.

Además, la extracción tenía vacío el porcentaje de mejora de varios de ellos (R0057, R0121, R0113, R0164) y de otros nueve estudios; se completaron 13 casos (mejor caso de cada estudio), con lo que **29 de 53 estudios reportan un porcentaje, de 15,5 a 77 %, con mediana de 30 %**.

## 3. Conexión con los módulos

- **M4 (ciencia de datos):** la predicción con LSTM, ARIMA y GNN (R0337, R0141) ofrece modelos de referencia para el estimador de los 3 nodos sin cámara.
- **M5 (redes complejas):** el control multiintersección con grafos (R0113, R0865, R0981) se enlaza con [synchrocity-algoritmos-m5](../entidades/synchrocity-algoritmos-m5.md).
- **M7 (modelado e identificación):** solo 1 de los 53 menciona el filtro de Kalman (R0389), pero la búsqueda dirigida muestra Kalman y redes bayesianas para estimar el tráfico; la fusión con [filtro de Kalman](../conceptos/filtro-de-kalman.md) tiene respaldo y espacio como aporte.
- **M8 (informática industrial):** R0595 (PLC con lógica de escalera) y los 10 estudios de borde apuntan al puente entre el detector y el controlador.

## 4. Búsqueda dirigida del 28-oct-2026 (fuera de PRISMA)

Se consultó OpenAlex con 14 cadenas por tema (`Busquedas/busqueda_dirigida.py`, resultados en `Busquedas/Busqueda_dirigida_resultados.csv`, hoy en `sombra digital/Desarrollo y produccion/SLR/datos/Busquedas/`, 12 resultados por cadena, desde 2018). No es una revisión sistemática: busca confirmar o refutar los vacíos del apartado 1. Resultados:

| Vacío que se quería confirmar | Resultado |
|---|---|
| Nadie compara YOLO-NAS o RF-DETR con ByteTrack en tráfico | **Refutado en parte.** ByteTrack es habitual en conteo vehicular y hay trabajos con RT-DETR más ByteTrack; YOLO-NAS aparece en detección de accidentes y de placas. No se vio una comparación con RF-DETR en intersecciones |
| Nadie cuantifica el error de homografía | **Refutado en parte.** Hay homografía y calibración de cámaras de tráfico para velocidad y localización; no se vio su propagación al conteo ni a la fusión |
| Nadie hace fusión bayesiana en tráfico | **Refutado para la estimación** (red bayesiana V2X con Bluetooth; Kalman con vehículos flotantes en intersecciones semaforizadas). **Se mantiene** para control semafórico con cámara, API e históricos |
| No hay sombra digital de tráfico | **Refutado.** UM-DS (Málaga, 2026) es una sombra digital de movilidad urbana; no trata control ni visión |
| Pocos casos latinoamericanos | **Se mantiene:** aparecen Perú (DRL, 2026) y Venezuela (conteo con VANET, 2020), sin visión ni fusión que se vean en los resúmenes |

Dos conclusiones: (1) la novedad de la tesis está en la **combinación y la validación** (cámara propia, fusión de tres fuentes, sombra digital como banco de pruebas de control, ciudad intermedia andina), no en cada pieza por separado; (2) UM-DS y el caso de Perú **no estaban en los 1 120 registros cribados**, lo que indica que las cadenas del OE1 no recuperan todo lo relevante (límite ya declarado: tres de cuatro bases, sin Web of Science).

## 5. Decisiones propuestas y lo que falta confirmar

1. Detector YOLOv8x con ByteTrack y comparación con YOLO-NAS y RF-DETR; **presentarlo como validación en el contexto de Cuenca, no como primicia**.
2. Mantener SUMO con TraCI y calibrar con los conteos de la sombra digital (OE4); citar UM-DS. Ver [[../conceptos/sumo-traci]].
3. Conservar los tres esquemas del OE5 y valorar Max-Pressure como cuarto benchmark.
4. Redactar la fusión bayesiana apoyándose en los trabajos de estimación de estado y aclarar qué añade el control con tres fuentes.
5. Leer UM-DS, el trabajo de Perú y el de RT-DETR con ByteTrack, y verificar los doce antecedentes contra sus PDF.
6. Decidir si se añade una frase al Anexo 1 que mencione esta búsqueda complementaria.
