# Cuenca-ITS — ficha del dataset

> **Estado: borrador previo a la captura (2026-11-11).** El dataset todavía no existe. Esta ficha fija lo que el protocolo de tesis ya compromete y deja marcado con **[POR DEFINIR]** lo que se completará al construirlo. Las partes marcadas *(propuesta)* son sugerencias de redacción que **no** figuran en el protocolo y deben acordarse con el director. Estructura inspirada en *Datasheets for Datasets* (Gebru et al.) y en las tarjetas de dataset de Hugging Face.

## 1. Resumen

**Cuenca-ITS** es un conjunto de imágenes de tráfico urbano de Cuenca (Ecuador), tomadas por cámaras fijas en intersecciones críticas y etiquetadas con cuadros delimitadores para detección y conteo de vehículos. Incluye clases propias del tráfico mixto andino (motocicletas y triciclos), poco representadas en los datasets públicos de países desarrollados.

Se construye en el marco del proyecto de tesis **SynchroCity** (sombra digital del tráfico urbano de Cuenca para evaluar algoritmos de control semafórico adaptativo, Maestría en Ciencias de la Ingeniería Eléctrica, mención Electrónica y Control, Universidad de Cuenca) y sirve para **entrenar y evaluar** el módulo de visión por computadora (OE2).

## 2. Datos clave

| Campo | Valor |
|---|---|
| Nombre | Cuenca-ITS |
| Versión | v0.1 (borrador de ficha) — **[POR DEFINIR]** versión del dataset |
| Tamaño mínimo comprometido | ≥ 3 000 fotogramas anotados |
| Clases | automóvil, camioneta, bus, motocicleta, triciclo |
| Tarea | Detección de objetos y, derivada, conteo por carril y seguimiento |
| Tipo de anotación | Cuadros delimitadores (*bounding boxes*) con clase |
| Cámaras | IP, ≥ 1080p, 25 fps (propias) + grabaciones municipales vía convenio |
| Intersecciones | 2 (ejemplos citados en el protocolo: Av. de las Américas + Ordóñez Lasso; Huayna Cápac + Gran Colombia), sujetas a coordinación con EMOV-EP. Posible tercer punto con cámara municipal |
| Periodo de captura | **[POR DEFINIR]** |
| Formato de etiquetas | *(propuesta)* YOLO (`.txt` por imagen) + `data.yaml`; exportable a COCO |
| Licencia | **[POR DEFINIR]** — ver sección 14 |
| Idioma de la documentación | Español |
| DOI / URL | **[POR DEFINIR]** (se asigna al publicar) |

## 3. Motivación

- Los datasets abiertos de visión vehicular provienen sobre todo de países desarrollados, con flotas y tipologías distintas. En Cuenca circulan autos, camionetas, buses, **motos y triciclos** en el mismo carril, con calzadas inclinadas y condiciones de luz propias de la altura (2 560 m s. n. m.).
- La revisión sistemática del protocolo (53 estudios incluidos) no encontró un dataset latinoamericano de ciudad intermedia con esa mezcla de clases.
- El conteo que produce esta visión es la **fuente de observación directa** de la sombra digital. Su varianza de ruido se estima empíricamente sobre Cuenca-ITS (sesiones de validación con aforo manual), y de ella depende el peso que recibe la cámara en la fusión bayesiana.

## 4. Composición

### 4.1 Clases

El protocolo fija la lista de clases, pero no sus definiciones. *(Propuesta de criterios de anotación.)*

| Clase | Criterio propuesto |
|---|---|
| `automovil` | Vehículo liviano de pasajeros (sedán, hatchback, SUV pequeño) |
| `camioneta` | Camioneta de carga o doble cabina, furgoneta ligera |
| `bus` | Bus urbano o interprovincial, incluidos buses del SIT |
| `motocicleta` | Moto de dos ruedas, con o sin pasajero (el pasajero no se anota aparte) |
| `triciclo` | Vehículo de tres ruedas (motocarro/tricimoto de carga o pasajeros) |

**[POR DEFINIR]:** tratamiento de camiones pesados, bicicletas, peatones y vehículos parcialmente ocluidos o muy lejanos (umbral de tamaño mínimo y de visibilidad).

### 4.2 Estadísticas

Se completan al cerrar la anotación.

| Medida | Valor |
|---|---|
| Número de imágenes | **[POR DEFINIR]** (≥ 3 000) |
| Número de instancias por clase | **[POR DEFINIR]** |
| Instancias por imagen (media, máx.) | **[POR DEFINIR]** |
| Resolución | **[POR DEFINIR]** (cámaras ≥ 1080p) |
| Reparto por intersección | **[POR DEFINIR]** |
| Reparto por franja horaria (pico / valle / noche) | **[POR DEFINIR]** |
| Reparto por condición (soleado / nublado / lluvia) | **[POR DEFINIR]** |

## 5. Proceso de recolección

1. **Fuentes:** cámaras IP propias instaladas en las intersecciones piloto y, si EMOV-EP lo autoriza, grabaciones de cámaras municipales vía convenio institucional.
2. **Captura:** video a ≥ 1080p y 25 fps.
3. **Selección de fotogramas:** *(propuesta)* muestreo espaciado en el tiempo para evitar fotogramas casi idénticos, estratificado por franja horaria, condición de luz e intersección, y con sobremuestreo de escenas con motos y triciclos.
4. **Autorización:** convenio con EMOV-EP para las cámaras municipales. Aval del comité de ética de la Universidad de Cuenca, si lo requiere, antes de iniciar la campaña. **[POR DEFINIR]** número y fecha del convenio y del aval.

## 6. Preprocesamiento y anonimización

Medidas comprometidas en el protocolo (LOPDP, Ecuador 2021):

- Pixelación automática de **matrículas** (detector secundario) y de **rostros de peatones** (detector facial), **antes de cualquier almacenamiento persistente**.
- El **video crudo no se almacena en disco**: los fotogramas se anonimizan al extraerlos.
- Los identificadores de seguimiento (ByteTrack) son seudónimos técnicos secuenciales, sin relación con identidades reales.

Pasos de preprocesamiento del pipeline de visión (CLAHE, corrección gamma, reducción de ruido, máscaras de región de interés, líneas de conteo) se documentan aparte. **[POR DEFINIR]** si las imágenes publicadas son los fotogramas anonimizados sin más cambios o con alguna de esas correcciones aplicada.

## 7. Anotación

- **Herramientas (protocolo):** anotación semiautomática con RoboFlow, VGGAnnotator y SAM: un modelo propone los cuadros y una persona los corrige.
- *(Propuesta)* **Control de calidad:** guía escrita de criterios; segunda revisión independiente sobre una submuestra (por ejemplo 10 %), midiendo el acuerdo entre anotadores con IoU; corrección de las discrepancias.
- **[POR DEFINIR]** número de anotadores, tiempo por imagen, y el porcentaje de imágenes revisadas por una segunda persona.

## 8. Particiones

*(Propuesta)* Entrenamiento / validación / prueba, por ejemplo 70 / 15 / 15, **separadas por sesión o día de captura y no al azar entre fotogramas**, para que fotogramas casi idénticos no queden a ambos lados y no inflen las métricas. La partición de prueba se reserva para la evaluación final de los tres detectores.

**[POR DEFINIR]** proporciones finales y criterio exacto de separación.

## 9. Estructura de archivos *(propuesta)*

```
cuenca-its/
├── images/
│   ├── train/   val/   test/
├── labels/
│   ├── train/   val/   test/      un .txt por imagen: clase cx cy w h (normalizados)
├── data.yaml                      clases y rutas
├── metadata.csv                   imagen, intersección, fecha/hora, condición, cámara, partición
├── README.md                      esta ficha
└── LICENSE
```

## 10. Usos previstos y fuera de alcance

**Usos previstos**
- Entrenar y comparar detectores de vehículos (YOLOv8x, YOLO-NAS, RF-DETR), con métricas mAP50, MOTA, IDF1 y error porcentual de conteo (CPE).
- Estimar la incertidumbre del conteo por visión para la fusión bayesiana.
- Investigación académica sobre tráfico mixto y control semafórico en ciudades andinas.

**Fuera de alcance**
- Identificar personas o vehículos individuales (matrículas, rostros): los datos están anonimizados y no deben usarse para ello.
- Vigilancia, sanción o cualquier uso distinto de la investigación en movilidad.
- Generalizar sin reentrenar a otras ciudades, cámaras o calibraciones.

## 11. Línea base de referencia

A completar con los resultados de la Fase 2. Meta del protocolo: **CPE ≤ 5 %** en hora pico en las 2 intersecciones instrumentadas.

| Modelo | mAP50 | MOTA | IDF1 | CPE (hora pico) | Latencia en Jetson Orin Nano |
|---|---|---|---|---|---|
| YOLOv8x | — | — | — | — | — |
| YOLO-NAS | — | — | — | — | — |
| RF-DETR | — | — | — | — | — |

## 12. Sesgos y limitaciones conocidas

- **Cobertura:** solo 2 intersecciones y las franjas y condiciones efectivamente grabadas; no representa toda la ciudad ni todo el año.
- **Cámara fija:** el punto de vista no cambia entre imágenes de una misma intersección, lo que limita la generalización a otras cámaras.
- **Clases escasas:** motos y triciclos pueden quedar menos representados que autos. Mitigación prevista: más ejemplos y aumento de datos.
- **Topografía andina:** las pendientes afectan la conversión imagen–mundo (homografía plana). El error de posición se mide por intersección; si supera 0,8 m se usa calibración PnP.
- **Iluminación y clima:** noche, lluvia y contraluz pueden estar poco cubiertos. **[POR DEFINIR]** qué condiciones se cubrirán.
- **Anonimización:** la pixelación puede alterar levemente el aspecto de vehículos y peatones cerca de matrículas y rostros.

## 13. Consideraciones éticas y legales

- Datos de vía pública con potencial de identificación personal (matrículas, rostros), tratados bajo la **LOPDP** de Ecuador (2021).
- Anonimización previa al almacenamiento, sin video crudo en disco, identificadores seudónimos y uso exclusivo para esta investigación (ver sección 6).
- Aval del comité de ética institucional, si la Universidad lo requiere, antes de la captura.
- Las grabaciones municipales están sujetas a las condiciones del convenio con EMOV-EP. **Antes de publicar** hay que confirmar que el convenio permite redistribuir los fotogramas; si no, se publica solo lo capturado con cámaras propias.

## 14. Licencia y acceso

**[POR DEFINIR]** con el director y EMOV-EP. *(Propuesta)* Licencia abierta tipo **CC BY 4.0** para imágenes y anotaciones propias, y **Apache-2.0 o MIT** para el código. Alojamiento *(propuesta)*: **Zenodo** para el dataset (con DOI), **GitHub** para el código y los scripts de análisis.

## 15. Cómo citar

```
Alvarado, E. (2027). Cuenca-ITS: dataset de detección de vehículos en intersecciones
de Cuenca, Ecuador (versión [POR DEFINIR]). Universidad de Cuenca. DOI: [POR DEFINIR]
```

El artículo asociado (revista Q1/Q2) se citará aquí cuando exista.

## 16. Autoría, mantenimiento y contacto

- **Autor:** Efraín Alvarado, Maestría en Ciencias de la Ingeniería Eléctrica, mención Electrónica y Control (Cohorte IV), Universidad de Cuenca.
- **Director:** Ph.D. Pablo Andrés Barbecho Bautista.
- **Versionado:** *(propuesta)* una versión por cambio de imágenes o etiquetas, con registro de cambios en este archivo.
- **Contacto:** **[POR DEFINIR]** (correo institucional).

## 17. Campos pendientes antes de publicar

- [ ] Intersecciones definitivas y periodo de captura
- [ ] Convenio con EMOV-EP (alcance de redistribución) y aval de ética
- [ ] Definiciones finales de clases y regla para casos dudosos
- [ ] Formato definitivo de etiquetas y estructura de carpetas
- [ ] Proporciones y criterio de partición
- [ ] Estadísticas y línea base de la sección 4.2 y la sección 11
- [ ] Licencia, plataforma de alojamiento y DOI
- [ ] Contacto institucional
