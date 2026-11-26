# Datos reales del laboratorio, 25-nov-2026

Primera sesión con **radio real** en LoRaWAN: nodo 2 (Heltec V3, DevEUI `1051DBFFFE51B28C`, firmware del docente `NodoHeltecL10.ino`) y la pasarela común HT-M7603 (`40d63cfffe8411db`). Todo a pocos metros, dentro del laboratorio. La distancia no se midió.

> **Qué es real y qué no.** Son reales la radio, las tramas, los contadores, los tiempos en el aire, la unión OTAA, el RSSI y el SNR. **Temperatura y nivel no lo son**: el firmware del docente los simula (`USE_POTS 0`). Sirven para comprobar el decodificador, no como medida física.

Archivos:
- `serie/nodo2_20261125_*.log` y `.csv`: lo que imprime el nodo por USB (registrador).
- `tx_nodo2_20261125.csv`: las 21 transmisiones del día en una tabla, sin duplicados.
- `tramas_chirpstack_20261125.csv`: 23 tramas que recibió el ChirpStack propio, exportadas de Redis con `../chirpstack_guia/tramas_redis.py`.
- `../informe_ieee/tablas_reales_20261125.tex`: las tablas de abajo en LaTeX, listas para `\input`.

## 1. Tabla 11.8: contenedores del ChirpStack propio (20:43)

Red Docker `iot_net` (172.22.0.0/16). Los cinco contenedores estaban *Up* desde las 19:23, sin reinicios.

| Contenedor | Imagen (versión) | IP en `iot_net` | Puerto publicado en el PC | Función |
|---|---|---|---|---|
| `postgres` | postgres:14-alpine (14.24) | 172.22.0.2 | — (5432 interno) | Base de datos de ChirpStack |
| `redis` | redis:7-alpine (7.4.12) | 172.22.0.3 | — (6379 interno) | Sesiones, métricas y tramas recientes |
| `mi_mqtt` | eclipse-mosquitto:2 (2.1.2) | 172.22.0.4 | 1883/tcp | Broker MQTT |
| `chirpstack-gateway-bridge` | chirpstack/chirpstack-gateway-bridge:4 (4.1.2) | 172.22.0.5 | 1700/udp | Semtech UDP → MQTT (`us915_0/gateway/...`) |
| `chirpstack` | chirpstack/chirpstack:4 (4.20.0) | 172.22.0.6 | 8080/tcp | Servidor de red y de aplicaciones, interfaz web |

## 2. Unión OTAA (nodo 2, tras `sb 1`, sub-banda 1)

| Hora | Evento |
|---|---|
| 19:45:18 | JoinRequest, intento 1 → sin JoinAccept (`-1116`), reintento en 38 s |
| 19:46:03 | JoinRequest, intento 2 |
| 19:46:08 | JoinAccept OK (5 s después, ventana RX1): DevAddr `008F6BB0` |
| 19:46:19 | Hora de red sincronizada (DeviceTimeAns) y primer ascendente, FCnt 0, con bajada |

**Unión: 49,6 s desde el primer JoinRequest.**

Esta unión la atendió el **servidor del docente** (`192.168.8.101`), no el propio: en ese momento otro grupo había devuelto la pasarela a su servidor. Hubo una segunda unión hacia las 20:36, tras `sb 1`, también con el servidor del docente; ese reinicio no quedó registrado.

## 3. Ascendentes vistos por el nodo (`tx_nodo2_20261125.csv`)

| DR (US915) | Modulación | Frecuencia | Tramas (FCnt) | ToA que informa el nodo | ToA de la ecuación | Intervalo entre envíos |
|---|---|---|---|---|---|---|
| DR3 | SF7 / 125 kHz | 903,9 y 904,9 MHz (sub-banda 2) | 2 (64–65) | 56 ms | 56,6 ms (22 B) | — |
| DR4 | SF8 / 500 kHz | 903,0 MHz (canal 64) | 13 (0–12) | 25 ms (28 ms en FCnt 0–1) | 25,7 ms (22 B) / 28,3 ms (23 B) | 71,9 s de media (64,1–82,1; n = 12) |
| DR0 | SF10 / 125 kHz | 902,3 MHz (canal 0) | 6 (3–8) | 370 ms | 370,7 ms (22 B) | 76,5 s de media (65,5–81,5; n = 5) |

- **El ToA que informa el nodo no es una medida.** El firmware lo toma de `node->getLastToA()`, que RadioLib calcula con la longitud de la trama y la modulación. Coincide con la ecuación de Semtech (CR 4/5, preámbulo de 8, CRC, cabecera explícita) con menos de 1 ms de diferencia.
  - Lo que sí confirma es la longitud de cada trama y su modulación: 22 B con 9 B de carga.
  - FCnt 0 y 1 dan 28 ms porque la trama lleva 1 B más: un comando MAC en FOpts, probablemente la petición de hora (DeviceTimeReq).
  - Para medir el ToA de verdad haría falta cronometrar la transmisión, como en el P2P, donde salían 7–8 ms de más.
- **El intervalo** (periodo de 60 s + 0–20 s aleatorios) da una media de 71,9 s. Lo esperado es 70 s, más el ToA y la espera de las ventanas RX1 y RX2.
- **ADR:** los dos *joins* en la sub-banda 1 empezaron en DR4 (SF8/500) y en DR0 (SF10/125). Con 6 ascendentes en DR0 (FCnt 3–8) el servidor no llegó a subir el DR.
- **Las 21 tramas de 9 B** se decodifican con el decodificador del L10 y dan la temperatura y el nivel que imprime el nodo (0 discrepancias).

## 4. Tramas recibidas por el ChirpStack propio (20:24–20:28, `tramas_chirpstack_20261125.csv`)

**Ascendentes del nodo 2** (sesión `008F6BB0`, del servidor del docente; el propio las descarta con «No device-session»):

| Hora | Tipo | FCnt | Frecuencia | DR | RSSI | SNR | PHYPayload |
|---|---|---|---|---|---|---|---|
| 20:26:06 | UnconfirmedDataUp | 33 | 903,0 MHz | SF8/500 | −44 dBm | 15,8 dB | 22 B |
| 20:27:12 | UnconfirmedDataUp | 34 | 903,0 MHz | SF8/500 | −45 dBm | 15,0 dB | 22 B |
| 20:28:30 | UnconfirmedDataUp | 35 | 903,0 MHz | SF8/500 | −44 dBm | 14,3 dB | 22 B |

El FCnt 33–35 confirma que el nodo siguió transmitiendo después de las 20:00. Entre las 20:00 y las 20:28 el registrador dejó de mostrar líneas, pero el nodo no se detuvo.

**JoinRequest de nodos de otros grupos** (23 B; el ChirpStack propio los rechaza con «Unknown device»):

| Nodo (DevEUI) | Tramas | DR | Canales | RSSI medio (rango) | SNR medio (rango) |
|---|---|---|---|---|---|
| `3c0f02fffeecb26c` | 9 | SF10/125 | 0, 2, 3, 4, 5, 7 | −40,8 dBm (−47 a −35) | 13,3 dB (10,3 a 14,8) |
| `aca704fffe092f5c` | 6 | SF10/125 | 0, 1, 4, 7 | −53,2 dBm (−59 a −49) | 13,2 dB (12,8 a 14,0) |
| `0004a30b0114531a` | 2 + 3 | SF10/125 y SF8/500 | 1, 6 y 64 | −24,5 / −23 dBm | 14,4 / 11,6 dB |

Muestran el reparto de los JoinRequest por los canales de 125 kHz de la sub-banda 1 (0–7, 902,3–903,7 MHz), alternando con el de 500 kHz (canal 64, 903,0 MHz), como manda RP002 para US915.

## 5. Qué falta para la Tabla 11.9 de la guía
- La unión y los ascendentes en el **ChirpStack propio**, con un turno pactado de la pasarela: JoinRequest, JoinAccept y 5 ascendentes descifrados, con temperatura y nivel en *Events*.
- Las capturas de pantalla (Regions, pasarela *online*, LoRaWAN frames).
- La prueba de ADR alejando el nodo.

Las tramas del apartado 4 ya dan DevAddr, FCnt, RSSI y PHYPayload reales. Sirven como sustituto parcial si no hay otro turno.
