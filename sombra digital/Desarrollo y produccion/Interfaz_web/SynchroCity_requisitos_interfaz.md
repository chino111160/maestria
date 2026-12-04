# SynchroCity: requisitos de la interfaz web

> **Borrador del 2026-11-19.** Corresponde a la actividad 4.3 del protocolo («Desarrollo de la interfaz visual de SynchroCity», etapas E2–E3). La columna **Origen** distingue lo que dice el protocolo (**P**) de lo que es una **propuesta** (**Prop**) que debe acordarse con el director. Las prioridades usan MoSCoW: **M** (debe), **S** (debería), **C** (podría).

## 1. Qué dice el protocolo sobre la interfaz

- «Interfaz web interactiva y de código abierto que visualizará el estado de la red en tiempo real, habilitando ajustes preventivos y coordinados sin intervenir sobre la infraestructura física.»
- Tecnologías listadas: Three.js y Leaflet.js. La telemetría de simulación se difunde por **WebSocket** hacia la capa de visualización, y las series de flujo se publican a un bróker **MQTT/Kafka** que las distribuye al evaluador y al módulo de visualización.
- La sombra es **unidireccional** (físico → virtual): nada de lo que se haga en la interfaz actúa sobre los semáforos reales.
- Red: grafo de 5 nodos (2 con cámara propia y 3 estimados), sobre OpenStreetMap.
- Datos agregados en ventanas de 1 y 5 minutos. Cada estimación tiene una incertidumbre y las fuentes pueden fallar (degradación controlada).
- Privacidad (LOPDP): no se guarda video crudo y los identificadores de seguimiento son seudónimos.

## 2. Usuarios *(propuesta)*

| Usuario | Qué necesita |
|---|---|
| **Tesista** | Ver si la sombra funciona, depurar fuentes, correr y comparar experimentos |
| **Director y tribunal** | Entender de un vistazo el sistema y ver una demostración fiable en la defensa |
| **Técnico de EMOV-EP o del GAD** | Ver el estado de la red y la confianza de cada dato, sin poder alterar nada |
| **Lector del artículo y del repositorio** | Reproducir y explorar los resultados |

## 3. Principios de diseño *(propuesta)*

1. **Solo lectura hacia lo físico.** La interfaz nunca emite órdenes a semáforos reales.
2. **La incertidumbre es parte del dato.** Ninguna cifra aparece sin su error o su calidad.
3. **Lo simulado y lo medido se distinguen siempre**, con etiqueta visible. Esto evita repetir el problema del póster anterior, cuyas cifras de ilustración parecían resultados.
4. **Privacidad desde el diseño:** la interfaz solo recibe conteos y métricas, nunca imágenes.
5. **Reproducible:** cualquiera debe poder levantarla con un solo comando y datos de ejemplo.

## 4. Requisitos funcionales

### A. Mapa de la red

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-01 | Mostrar el grafo de 5 nodos sobre un mapa base de OpenStreetMap, con las aristas viales | M | P |
| RF-02 | Distinguir visualmente los nodos **observados** (con cámara) de los **estimados** | M | P |
| RF-03 | Colorear cada nodo por nivel de servicio según el retraso (escala A–F). Umbrales de referencia: los del HCM para intersecciones semaforizadas (A ≤ 10 s … F > 80 s); a confirmar | S | Prop |
| RF-04 | Zoom, desplazamiento y selección de nodo con clic | M | Prop |
| RF-05 | Vista 2D y, si es viable, 3D (calles y edificios) | C | Prop |
| RF-06 | Mostrar los vehículos en movimiento de la simulación SUMO en la red | S | P |

### B. Panel de nodo

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-07 | Al elegir un nodo, mostrar flujo por carril y por clase (automóvil, camioneta, bus, moto, triciclo) en la ventana actual | M | P |
| RF-08 | Mostrar la **estimación fusionada ± error** (σ) y la hora de la última actualización | M | P |
| RF-09 | Mostrar el **peso** que recibe cada fuente en la fusión (cámara, histórico, regresión) | M | P |
| RF-10 | Gráfica de la serie temporal (1 min y 5 min) con banda de incertidumbre | M | P |
| RF-11 | Indicar velocidad media por carril cuando la visión la entregue | S | P |

### C. Estado de las fuentes y calidad del dato

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-12 | Panel con el estado de cada fuente: **activa / degradada / caída**, última lectura y σ actual | M | P |
| RF-13 | Aviso visible cuando una fuente cae y el sistema pasa a modo degradado, indicando el aumento del error | M | P |
| RF-14 | Mostrar una insignia de **calidad** por nodo (buena, degradada, mala), por ejemplo según cuántas fuentes están activas | S | Prop |

### D. Simulación y control

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-15 | Elegir el esquema de control: tiempo fijo, Webster dinámico o RL (PPO/DQN) | M | P |
| RF-16 | Iniciar, pausar y reanudar la simulación, y cambiar su velocidad | M | Prop |
| RF-17 | Elegir escenario (demanda, hora pico, semilla) | S | Prop |
| RF-18 | Mostrar por intersección la fase actual, el tiempo en fase y, para el RL, la acción elegida | S | P |
| RF-19 | Mostrar que los límites de seguridad se cumplen (verde mínimo 5 s, máximo 90 s, despeje de 3 s) | C | P |

### E. Comparación de controles

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-20 | Comparar los tres esquemas lado a lado con retraso medio (s/veh), longitud de cola (m), tiempo de viaje y emisiones de CO₂ | M | P |
| RF-21 | Mostrar el **intervalo de confianza del 95 %** y el resultado de la prueba de Wilcoxon pareada de las ≥ 30 réplicas | M | P |
| RF-22 | Marcar el umbral del 20 % de reducción como **hipótesis de trabajo**, y reportar igual si no se alcanza | M | P |
| RF-23 | Exportar tablas (CSV) y gráficas (PNG) | S | Prop |

### F. Robustez y ablación

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-24 | Permitir **simular la caída de una fuente** (cámara, histórico) en modo simulación o reproducción y ver el efecto en la estimación | M | P |
| RF-25 | Mostrar las configuraciones de la ablación: (A) visión + históricos, (B) solo históricos, (C) solo regresión | S | P |
| RF-26 | Dejar claro que esta función **no afecta a la entrada real**: solo opera sobre datos simulados o grabados | M | Prop |

### G. Validación de la visión

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-27 | Mostrar el error de conteo (CPE) frente al aforo manual por intersección y franja horaria | S | P |
| RF-28 | Mostrar la validación leave-one-out del modelo (MAPE por nodo) | S | P |

### H. Histórico y reproducción

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-29 | Reproducir sesiones grabadas, con control de tiempo (línea de tiempo) | S | Prop |
| RF-30 | Consultar un rango de fechas y horas | S | Prop |

### I. Modo presentación *(propuesta)*

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RF-31 | Modo de demostración con datos simulados, rotulado de forma permanente como «Datos simulados» | S | Prop |
| RF-32 | Vistas predefinidas para la defensa: red, caída de una fuente, comparación de controles | C | Prop |

## 5. Interfaces de datos

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RD-01 | Recibir los conteos agregados por MQTT o Kafka (el protocolo deja abierta la elección) | M | P |
| RD-02 | Recibir la telemetría de simulación por WebSocket | M | P |
| RD-03 | Cada mensaje de nodo incluye: id de nodo, fuente, fin de ventana, duración (s), valor, `sigma` y calidad. El prototipo `synchrocity-lab` ya usa `sigma`, `periodo_s` y `fuente_id` | M | Prop |
| RD-04 | Marcas de tiempo en ISO 8601 con zona horaria (−05:00) | S | Prop |
| RD-05 | La interfaz **no recibe video ni imágenes**, solo conteos y métricas | M | P |
| RD-06 | Reconexión automática si se cae el WebSocket o el bróker, con aviso en pantalla | S | Prop |

Ejemplo de mensaje *(ilustrativo, formato propuesto)*:

```json
{"nodo": "N1", "fuente": "vision", "fin_ventana": "2026-11-19T07:35:00-05:00",
 "duracion_s": 300, "flujo_veh": 42, "sigma": 2.0, "calidad": "ok"}
```

## 6. Requisitos no funcionales

| ID | Requisito | Prio. | Origen |
|---|---|---|---|
| RN-01 | **Código abierto**, con licencia explícita y repositorio público | M | P |
| RN-02 | Funciona en los navegadores actuales de escritorio; diseño adaptable a celular | S | Prop |
| RN-03 | Latencia desde que llega un dato hasta que se ve en pantalla de pocos segundos. Valor exacto por medir | S | Prop |
| RN-04 | Accesible: la escala de colores se acompaña de texto o patrón, para quienes no distinguen colores | S | Prop |
| RN-05 | Interfaz en **español** | M | Prop |
| RN-06 | **Solo lectura** hacia lo físico: ningún comando a semáforos reales | M | P |
| RN-07 | Despliegue reproducible con un comando (por ejemplo, `docker compose up`) y datos de ejemplo | S | Prop |
| RN-08 | Sin credenciales ni secretos en el cliente; comunicación cifrada (TLS) fuera de pruebas locales | S | Prop |
| RN-09 | Cumple la LOPDP: no se muestra ni guarda información identificable (placas, rostros) | M | P |
| RN-10 | Documentación mínima: cómo instalar, qué significa cada panel, cómo agregar una fuente | S | Prop |

## 7. Fuera de alcance

- **Control de semáforos reales** o cualquier comunicación hacia la infraestructura (sería un gemelo digital, que la tesis deja como trabajo futuro).
- Autenticación y gestión de usuarios.
- Aplicación móvil nativa.
- Otras ciudades o toda la red de Cuenca (el alcance son los 5 nodos).
- Predicción a largo plazo.

## 8. Criterios de aceptación *(propuesta)*

| Requisito | Cómo se verifica |
|---|---|
| RF-02, RF-12, RF-13 | Se apaga una cámara simulada: el nodo pasa a «degradado» y aparece el aviso en pocos segundos |
| RF-08, RF-09 | Con σ_cámara = 2 y σ_histórico = 6, la interfaz muestra pesos 90 % / 10 % y una estimación fusionada coherente con la fórmula |
| RF-20, RF-21 | Con 30 réplicas de ejemplo, aparecen las tres columnas con intervalo de confianza y el valor p de Wilcoxon |
| RF-26, RN-06 | Auditoría de código y red: ningún mensaje de salida llega a semáforos o al bróker de entrada real |
| RD-05, RN-09 | Revisión de los mensajes: no hay imágenes ni campos con datos personales |
| RN-07 | Una persona ajena levanta el sistema en otro equipo siguiendo solo el README |

## 9. Plan por etapas *(propuesta)*

| Etapa | Entregable |
|---|---|
| **E2 (mar–jul 2027)** | MVP: mapa de 5 nodos, panel de nodo, estado de fuentes, recepción por MQTT/WebSocket y despliegue con Docker (RF-01 a RF-04, RF-07 a RF-10, RF-12, RF-13, RD-01 a RD-05) |
| **E3 (ago–dic 2027)** | Simulación y control, comparación con estadística, ablación interactiva, reproducción y modo presentación (RF-15 a RF-26, RF-29 a RF-32) |
| **Cierre** | Documentación, licencia y publicación en el repositorio (RN-01, RN-10) |

## 10. Preguntas abiertas

1. ¿Leaflet + Three.js (como en el protocolo) o MapLibre, que maneja 3D y muchos objetos en movimiento de forma nativa? Es una decisión de implementación.
2. ¿MQTT o Kafka? Para unos pocos mensajes por minuto, MQTT sobra.
3. ¿El visor corre en el servidor de la universidad o se aloja de forma pública? Esto afecta a la seguridad y al acceso a los datos de EMOV-EP.
4. ¿Qué parte de la red de simulación de Cuenca del grupo (y de SUMO-GEO, si es del mismo grupo) se puede reutilizar?
5. ¿Qué umbrales exactos definen los niveles A–F?
