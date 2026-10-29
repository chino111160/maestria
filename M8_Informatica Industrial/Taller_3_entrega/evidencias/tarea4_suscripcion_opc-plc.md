# Taller 3 · Práctica 2 · Tarea 4 — Suscripción en opc-plc

Hecho el 14-oct-2026 contra `opc-plc` (`opc.tcp://172.28.0.20:50000`, política None, anónimo), nodos
`ns=3;s=FastUInt1` (UInt32, «Constantly increasing value(s)») y `ns=3;s=SlowUInt1`. Solo se leyó: no se
escribió ningún nodo. Publishing interval de la suscripción: 500 ms.

Se hicieron dos tandas de medición:

- **Explorador OPC UA** (pestaña «Cliente asyncua», `localhost:8600`), una configuración tras otra.
- **Script `asyncua` propio** ([suscripcion_fastuint1.py](suscripcion_fastuint1.py)), con las tres
  configuraciones a la vez sobre el mismo nodo, para compararlas en igualdad de condiciones.

## 1. Cambios recibidos en 60 s

| Caso | Explorador (web) | Script (3 casos a la vez, 60,0 s) |
|---|---|---|
| FastUInt1, sampling 0 ms (por defecto) | 63 cambios en 63,6 s (valor 1996 → 2059) | **60** notificaciones (valor 2358 → 2417) |
| FastUInt1, sampling 2000 ms | 29 cambios en 59,3 s (valor 2125 → 2183) | **30** notificaciones (valor 2358 → 2416) |
| FastUInt1, deadband absoluto 5 | **no medible desde la web** (ver §3) | **10** notificaciones (valor 2358 → 2412) |
| SlowUInt1, sampling 0 ms | 6 cambios en 63,6 s (valor 199 → 205) | no medido en el script |

Lectura:

- FastUInt1 sube de 1 en 1 cada segundo, y con el muestreo por defecto el servidor notifica cada
  cambio: unos 60 por minuto.
- Con sampling 2000 ms el servidor mira el nodo cada 2 s; cada notificación avanza el valor en 2 y
  llegan la mitad (30 por minuto).
- Con deadband 5 solo se notifica cuando el valor se aleja más de 5 del último notificado: cada 6
  incrementos, es decir 10 por minuto, aunque el valor siga cambiando cada segundo.
- SlowUInt1 cambia una vez cada 10 s (opción `--sr=10` del compose): unos 6 por minuto.

Los números del Explorador y del script coinciden dentro de ±1 (el recuento depende del instante
exacto en que se lee el contador). Los del script comparten ventana de tiempo, por eso son la
referencia para comparar los tres ajustes.

## 2. ¿Qué ahorra la suscripción frente al sondeo Modbus de la práctica 1?

Con Modbus el cliente pregunta aunque el dato no haya cambiado: OpenPLC sondeaba cada 100 ms (unas
600 peticiones y 600 respuestas por minuto, medido en el Taller 5) e Ignition cada 1 s (60 por
minuto). Con una suscripción OPC UA el cliente deja pendientes unas pocas `PublishRequest` y el
servidor responde solo cuando hay algo que decir:

- Un nodo que cambia cada segundo (FastUInt1) genera ~60 notificaciones por minuto, frente a 600
  lecturas Modbus a 100 ms: unas 10 veces menos mensajes de datos para la misma información.
- Con deadband 5 son 10 por minuto: 60 veces menos que el sondeo a 100 ms, y el cliente solo recibe
  los cambios que importan.
- Un nodo lento (SlowUInt1) genera ~6 por minuto, en lugar de 600 lecturas casi todas repetidas.

Salvedad: no se contaron aquí las `PublishRequest` del cliente ni los keep-alive, que también
viajan; la comparación es de notificaciones de datos, no del total de paquetes.

## 3. Incidencia: Deadband en el Explorador

Con Deadband 5 el Explorador mostró 0 cambios en 60 s y el valor vacío. Causa: el cliente web lanzó

    TypeError: Subscription.subscribe_data_change() got an unexpected keyword argument 'datachange_filter'

es decir, la petición `CreateMonitoredItems` con deadband ni siquiera se envió (no aparece en la
pestaña Mensajes). Es un fallo del cliente web con la versión de `asyncua` del contenedor, no del
servidor: el script propio sí creó el item con deadband (`CreateMonitoredItems → Good`) y recibió 10
notificaciones. Conviene avisar al profesor, porque la guía pide repetir FastUInt1 con Deadband 5 en
el Explorador (lámina 16f, paso 5).

## 4. Pendiente

La guía también pide anotar cuántas `PublishResponse` llegan en un minuto con cada ajuste
(pestaña Mensajes, sin «ocultar el tráfico de fondo»). No se contaron: lo medido son las
notificaciones de cambio de dato, que es lo que pide el entregable.
