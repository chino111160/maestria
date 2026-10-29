# Taller 3 · Práctica 2 · Tarea 6 — Ignition como cliente OPC UA

Comprobado el 14-oct-2026 (≈19:43, hora local) en el Gateway de Ignition 8.3.9 (`localhost:8088`, sesión de
administrador iniciada por el estudiante). Solo se leyó y se suscribió: no se creó, editó ni borró ninguna
conexión, y no se escribió ninguna variable.

## 1. Panel Connections → OPC → Connections

Contadores: **Connected Servers 4 / 4 · Errored Connections 0 · Servers Enabled 4 / 4**.

| Conexión | Destino (según su configuración guardada) | Seguridad | Estado |
|---|---|---|---|
| Ignition OPC UA Server | servidor interno de Ignition («loopback») | — | CONNECTED |
| OPC_PLC | `opc.tcp://d1784e44d379:50000/` (opc-plc) | None, anónimo | CONNECTED |
| OPC_PLC_cifrado | `opc.tcp://d1784e44d379:50000/` (opc-plc) | Basic256Sha256 · SignAndEncrypt | CONNECTED |
| opcua-py-lab | `opc.tcp://opcua-py:4840/lab/` | None, anónimo | CONNECTED |

Diferencias con la guía (que pide 3/3 con `OPC_PLC` y `OPC_Python`): aquí hay **cuatro** servidores porque quedó
la conexión cifrada de una práctica anterior (`OPC_PLC_cifrado`), y el servidor Python se llama `opcua-py-lab` en
lugar de `OPC_Python`. El nombre de una conexión es libre. La condición de la práctica (interno + opc-plc + servidor
Python conectados) se cumple.

Nota sobre el Host Override: `OPC_PLC` y `OPC_PLC_cifrado` apuntan al nombre `d1784e44d379`, que es el
identificador interno del contenedor `opc-plc` (no al nombre de servicio) y tienen el Host Override **vacío**.
Funciona hoy porque Docker resuelve ese identificador a `172.28.0.20` dentro de la red `ot-lab` (comprobado desde
el contenedor de Ignition), pero dejaría de funcionar si el contenedor se recrea. La guía recomienda
`opc.tcp://opc-plc:50000` con Host Override `opc-plc`.

## 2. Quick Client (OPC → Quick Client)

Servidor `opcua-py-lab`, variables suscritas con [S] (Monitored Items):

| Dirección en formato Ignition | Valor leído | Calidad |
|---|---|---|
| `nsu=http://lab.local;s=Tanque1.Nivel` | 79,25 (35,65 y 64,35 en lecturas anteriores) | GOOD |
| `nsu=http://lab.local;s=Tanque1.Temperatura` | 18,84 (24,82 y 22,97 antes) | GOOD |
| `nsu=http://lab.local;s=PLC1.Presion` (tarea 7) | 1,4755 | GOOD |

El valor cambia entre lecturas, como la senoide/cosenoide del servidor. El árbol de `opcua-py-lab` muestra además
`PLC1.Reiniciar` como tipo **Method** (el método de la tarea 7) junto a `LED`, `Presion` y `Temperatura`.

El Quick Client ofrece [S] (suscribir), [R] (leer) y [W] (escribir) por variable. Aquí solo se usó [S].

Antes de abrirlo el Gateway mostraba **Trial Expired 0:00:00**; se pulsó **Reset Trial** (la guía lo indica) y
quedó en **Trial Mode 1:59:53**, es decir, dos horas más.

## 3. ¿Por qué Ignition no puede usar `localhost`?

Ignition corre dentro de un contenedor Docker. Para él, `localhost` es su propio contenedor, donde no hay ningún
servidor OPC UA escuchando en el 4840 ni en el 50000. `opc-plc` y `opcua-py` están en otros contenedores de la
red `ot-lab`, así que se alcanzan por su nombre de servicio (`opc-plc`, `opcua-py`) o por su IP (`172.28.0.20`,
`172.28.0.21`). Desde el portátil sí sirve `localhost`, porque Docker publica esos puertos hacia el exterior
(`localhost:4840`, `localhost:50000`).

## 4. Capturas (guardadas el 14-oct, ≈21:57–21:58)

- [capturas/captura_1_ignition_conexiones_4de4.jpg](capturas/captura_1_ignition_conexiones_4de4.jpg): panel Connections → OPC → Connections con **Connected Servers 4 / 4**, **Errored Connections 0**, **Servers Enabled 4 / 4** y las cuatro conexiones en CONNECTED (`opcua-py-lab` con 2 h 43 min de actividad, `OPC_PLC` y `OPC_PLC_cifrado` con 28 min).
- [capturas/captura_2_ignition_quick_client.jpg](capturas/captura_2_ignition_quick_client.jpg): Quick Client de `opcua-py-lab` con **Nivel**, **Temperatura** y **Presion** suscritas (Monitored Items, calidad GOOD, 3 de 3): Nivel 63,02 · Temperatura 24,96 · Presion 0,9999…, todas a las 21:57:44.

Se hicieron con Claude en Chrome (captura guardada como archivo) sobre la sesión de Ignition abierta por el estudiante. El Trial se había agotado de nuevo (2 h) y se volvió a pulsar **Reset Trial** (quedó en 1:59:55) antes de repetir las suscripciones, porque el Quick Client pierde los Monitored Items al caducar. Un clic anterior cayó en [R] (lectura) de `PLC1.Presion` en vez de [S]: solo leyó el valor (1,4755, Good).
