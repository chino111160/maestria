# Lo visto en M8 (OPC UA, Modbus, MQTT, Docker) aplicado a SynchroCity

Documento de trabajo para tu tesis, escrito en lenguaje sencillo. Parte del protocolo
`MCIE___Efrain_Alvarado_Final.pdf` (versión con las observaciones del director, 1-oct-2026).

> **Lee esto primero.** (1) OPC UA **no aparece** en el protocolo: es una **propuesta** mía para la capa de
> interoperabilidad, no algo ya aprobado; el protocolo habla de MQTT/Kafka y WebSocket. (2) Todo lo que
> corrí es un **prototipo con datos simulados**: los números de tráfico y las desviaciones (σ) son inventados
> para probar la arquitectura, no son aforos de Cuenca. (3) Lo que no se probó está marcado en la sección 6.

---

## 1. SynchroCity en cinco líneas

- Es una **sombra digital**: el mundo físico (tráfico de Cuenca) alimenta una réplica virtual, **solo en un sentido**
  (físico → virtual). La réplica no manda órdenes de vuelta a los semáforos.
- Tres fuentes de datos: **cámaras** (YOLOv8 + ByteTrack en una Jetson Orin Nano), **Google Maps / Waze**
  y **datos históricos** de EMOV-EP / DGM.
- Una **fusión bayesiana** combina las tres: pesa cada fuente por su precisión (ecuación 1 del protocolo,
  `w = 1/σ²`) y, si una falla, renormaliza los pesos (*degradación controlada*).
- Un modelo STGCN/DCRNN estima las intersecciones **sin cámara**.
- Con esa sombra se **evalúan** algoritmos de control semafórico adaptativo (Webster dinámico, RL) en **SUMO/TraCI**
  contra el ciclo fijo actual.

## 2. La idea central

Lo que aprendiste en M8 se ordena en una frase: **una sombra digital es, en la práctica, un sistema de
datos industriales** (sensores → red → servidor → registro → decisión). Lo mismo que hiciste con el tanque
(leer niveles, registrar, controlar) pero con intersecciones en lugar de tanques, y **sin escribir de vuelta**.

La diferencia con la Práctica 3 es justo la diferencia entre **gemelo** y **sombra**:

| | Práctica 3 (tanques) | SynchroCity (tesis) |
|---|---|---|
| Qué es | Gemelo/planta: el cliente **escribe** `CtrlSValve` | Sombra: el cliente solo **lee** |
| Flujo | bidireccional | físico → virtual |
| Variables | `Ctrl*` (escribibles) y `Nivel*` (lectura) | todas de **solo lectura** |
| Control | ON/OFF con histéresis sobre la planta | umbral con histéresis que **decide un plan** y lo manda a SUMO |

El prototipo previo del grupo ([11] del protocolo) era bidireccional; el tuyo, unidireccional. En OPC UA eso se
expresa con algo tan simple como **no llamar a `set_writable()`**: el servidor se niega a recibir escrituras.

## 3. Mapa: lo visto → dónde cae en la tesis

| Lo visto en M8 | Dónde entra en SynchroCity | Estado |
|---|---|---|
| **Espacio de direcciones OPC UA** (objetos, variables, NodeId, unidades) | Un objeto por intersección con sus variables: conteo de visión, flujo externo, histórico, fusionado, incertidumbre, pesos, calidad | Prototipo hecho |
| **AccessLevel** (lectura/escritura) | Todo en solo lectura = sombra unidireccional | Hecho en el prototipo |
| **StatusCode** (Good / Uncertain / Bad) | La *degradación controlada* de la ec. 1 se publica como calidad: 3 fuentes = Good, 1-2 = Uncertain, 0 = Bad | Hecho y probado |
| **Suscripciones** (en vez de polling) | El registrador y los consumidores reciben solo lo que cambia | Hecho y probado |
| **Datalogging a CSV** (Práctica 2) | Es la semilla del dataset de la Fase 3: serie fusionada **con su calidad** | Hecho y probado |
| **ON/OFF con histéresis** (Práctica 3) | Selector de plan Pico/Valle sin "parpadeo" por ruido; sirve de **línea base simple** antes de Webster/RL | Juguete hecho y probado |
| **MQTT** (Taller 3) | Difusión de las series fusionadas al evaluador SUMO y a la web (como ya dice el protocolo: "broker MQTT/Kafka") | Solo propuesto |
| **Modbus** | Posible acceso a controladores de semáforo o contadores de campo **si** hablan Modbus (no lo sé: hay que preguntarlo a EMOV-EP) | Solo hipótesis |
| **Docker / Compose** | Entorno reproducible; la Fase 5 pide un repositorio open source reproducible | Probado: servidor y registrador en contenedores (ver sección 5) |
| **Seguridad** (políticas None/Sign/SignAndEncrypt, certificados) | Cámaras, Jetson y servidor del DEET en redes distintas | Solo propuesto |
| **UaExpert / Wireshark** | Herramientas para inspeccionar y depurar la sombra sin escribir código | Aplicable ya |
| **Pirámide CIM** | Cámara y Jetson = campo/edge; servidor DEET = supervisión y datos; SUMO + visor = análisis | Conceptual |

## 4. Arquitectura propuesta

```mermaid
flowchart LR
  subgraph Campo["Campo / edge"]
    CAM["Cámaras IP"] --> JET["Jetson Orin Nano\nYOLOv8 + ByteTrack"]
  end
  subgraph Externas["Fuentes externas"]
    GM["Google Maps / Waze"]
    HIS["Históricos EMOV-EP / DGM"]
  end
  JET -->|conteos| ETL
  GM --> ETL
  HIS --> ETL
  subgraph DEET["Servidor DEET (Docker)"]
    ETL["ETL 1-5 min"] --> FUS["Fusión bayesiana\n(ec. 1) + STGCN"]
    FUS --> OPC["Servidor OPC UA\nsolo lectura, con calidad"]
    OPC --> LOG["Registrador por suscripción\n→ dataset Cuenca-ITS"]
    OPC --> BRK["Broker MQTT / Kafka"]
  end
  BRK --> SUMO["SUMO / TraCI\nWebster, RL vs ciclo fijo"]
  BRK --> WEB["Visor web SynchroCity"]
```

La pieza nueva respecto al protocolo es el recuadro **Servidor OPC UA**: da un punto único, **autodescriptivo** (se
explora con UaExpert, sin leer código) y con **calidad por dato**, entre la fusión y quienes la consumen. Si el
director prefiere no añadir OPC UA, el resto del diseño (ETL, fusión, MQTT, SUMO) no cambia.

## 5. Qué hace cada pieza del prototipo

Carpeta: `M8_Informatica Industrial/OPC UA/sombradigital/`

| Archivo | Para qué sirve |
|---|---|
| `fusion.py` | La ecuación 1: media ponderada por `1/σ²`; si falta una fuente, su peso es 0 y las demás se renormalizan. También calcula la incertidumbre resultante `1/Σw` (esto último lo añado yo: el protocolo no da esa fórmula) |
| `sombra_servidor.py` | Servidor OPC UA con 3 intersecciones **simuladas**, solo lectura. Admite `--falla-camara DESDE HASTA` para simular la caída de la cámara de la intersección 1 |
| `registrador_suscripcion.py` | Cliente que se **suscribe** a flujo fusionado, fuentes activas y calidad, y guarda un CSV con valor + calidad OPC UA + hora de la fuente |
| `csa_umbral_demo.py` | Selector de plan por umbral con histéresis; compara con y sin histéresis y vuelve a `TIEMPO_FIJO` si la calidad es Bad |
| `Dockerfile`, `docker-compose.yml` | Servidor y registrador en una red propia (el registrador llega por el nombre `sombra`, no por `localhost`) |
| `pruebas_en_casa/` | CSV de la prueba y la gráfica |

### Prueba con Docker

Con `docker compose up --build` se levantaron dos contenedores en una red propia. El registrador llegó al servidor
por el **nombre** `sombra` (no por `localhost`), y desde este PC el cliente de Python también leyó el servidor
del contenedor por el puerto publicado (`Calidad = BUENA`). La primera conexión del registrador fue rechazada
porque el servidor aún arrancaba (`depends_on` solo ordena el arranque); `restart: on-failure` lo reintentó solo y
registró 120 s: 370 notificaciones y 40 muestras Uncertain (cámara caída 40-80 s). CSV en
`pruebas_en_casa/sombra_log_docker.csv`.

### Qué muestra la prueba (datos simulados, 240 s)

![prueba](pruebas_en_casa/grafica_pruebas.png)

- **Degradación controlada visible.** Con la cámara caída (t = 40–80 s) o el servicio externo caído (100–120 s),
  la calidad pasó de Good a Uncertain (59 muestras marcadas en el registro de 130 s) y la serie se ve **más
  ruidosa**, porque la cámara era la fuente más precisa (peso ≈ 0,83 con σ = 3). Con las tres fuentes la
  incertidumbre calculada fue ≈ 2,7 veh/min; sin cámara (solo externa + histórica) ≈ 6,7. Eso es exactamente
  lo que el protocolo pide verificar en la Act. 3.3.
- **Histéresis.** Sobre el mismo flujo, el selector sin histéresis cambió de plan **23 veces**; con histéresis de
  4 veh/min, **7**. Mismo principio que evitar que la solenoide se abra y cierre sin parar.
- **Suscripción.** En 245 s con 9 variables vigiladas llegaron **743 notificaciones** frente a **≈ 2 205 lecturas**
  que habría hecho un polling a 1 Hz (≈ 66 % menos). Ojo: el flujo fusionado cambia **todos los segundos** porque
  la simulación tiene ruido; la ganancia viene sobre todo de las variables que casi no cambian (fuentes activas,
  calidad). No probé *deadband*, que reduciría más.

## 6. Límites: lo que NO está probado

- **Los datos son inventados.** Forma de onda + ruido gaussiano. Las σ (3, 8 y 12 veh/min) son supuestas; en la
  tesis salen del dataset Cuenca-ITS y de la calibración de cuatro semanas.
- **No hay YOLO, Google Maps, Waze ni STGCN** en el prototipo: solo la **arquitectura de datos** y la ec. 1.
- **La ruta `TIEMPO_FIJO`** (calidad Bad = ninguna fuente) está programada pero **no se ejercitó**: en la prueba
  nunca fallaron las tres fuentes a la vez.
- **Docker:** probado el 29-oct-2026 con `docker compose up --build` (ver sección 5). Falta probarlo en el
  servidor del DEET y en la Jetson (arquitectura ARM: la imagen habría que reconstruirla allí).
- **Seguridad:** el prototipo usa política *None* en `localhost`. En la práctica real: `SignAndEncrypt`, certificados,
  cuentas de solo lectura y segmentación de red. Sin eso, no exponer el servidor.
- **Modbus y MQTT:** no implementados aquí. Qué protocolo hablan los semáforos de EMOV-EP es una pregunta abierta.
- **El plan Pico/Valle es un juguete**, no Webster ni RL. Su valor es mostrar el patrón (umbral + histéresis +
  degradación) y servir de línea base muy simple.
- **Versión del protocolo:** tomé el PDF `MCIE___Efrain_Alvarado_Final.pdf` (v3, con observaciones del director).
  El wiki cita otra versión como vigente (`..._Final_4_corregido.pdf`); si difieren en algo que uses, manda la
  que tenga el director.

## 7. Cómo ejecutarlo

Requiere `pip install asyncua`. Tres terminales, en la carpeta `sombradigital`:

```bash
python sombra_servidor.py --falla-camara 40 80
```

```bash
python registrador_suscripcion.py --duracion 240 --csv sombra_log.csv
```

```bash
python csa_umbral_demo.py --duracion 240 --csv csa_decisiones.csv
```

Para **verlo con UaExpert** (lo mejor para explicarlo al director): añade el servidor
`opc.tcp://localhost:14850/synchrocity/`, expande `Objects → SynchroCity → Interseccion_01`, arrastra
`FlujoFusionado_vehmin` y `Calidad` a la *Data Access View* y mira cómo cambia la columna *Status* cuando la
cámara cae. Intenta escribir un valor: lo rechaza con `BadUserAccessDenied` (lo comprobé con un cliente de Python; en UaExpert no lo probé).

Con **VS Code**: abre esta carpeta (`sombradigital`) como raíz y usa `Ctrl+Shift+B` (tarea «Sombra: TODO»: levanta el servidor,
espera a que esté listo y lanza registrador y demo de control, cada uno en su terminal). *Terminal → Run Task* ofrece también
las tareas de Docker, y *Run and Debug* permite depurar cada script. Necesita las extensiones Python y, para Docker, Docker.
Configuración en `.vscode/` (no probada desde la interfaz de VS Code: solo validé que los JSON son correctos y que los comandos funcionan por terminal).

Con Docker: `docker compose up --build`; el CSV queda en la carpeta `datos/`. Se puede abrir desde UaExpert igual que sin Docker (puerto 14850 publicado).

## 8. Cómo usarlo en la tesis

1. **Fase 3 (OE3), Act. 3.2–3.3:** el servidor y el registrador son un esqueleto reutilizable para publicar la
   fusión con calidad y verificar la degradación controlada. Reemplazar `sombra_servidor.py` por la salida real
   del ETL.
2. **Fase 4, Act. 4.1:** el umbral con histéresis es una línea base barata para comparar con Webster/RL
   (y para probar la conexión sombra → TraCI).
3. **Fase 5 (OE4):** el repositorio Docker reproducible que pide el protocolo.
4. **Pregunta al director / EMOV-EP:** ¿se acepta una capa OPC UA entre la fusión y el broker? ¿qué protocolo hablan los
   controladores semafóricos de Cuenca (Modbus, NTCIP, propietario)?

## 9. Siguiente paso sugerido

Abrir la sombra con UaExpert (con o sin Docker) y llevar
una captura al director. Después, cuando haya datos reales de la Act. 2.2, cambiar la simulación por conteos
reales y recalcular las σ.
