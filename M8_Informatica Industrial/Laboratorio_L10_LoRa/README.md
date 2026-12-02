# Práctica L10 — IIoT de largo alcance con LoRaWAN (M8 Informática Industrial)

Repositorio de la práctica L10: un ESP32 PLC 14 lee un Controllino por Modbus RTU (RS-485) y envía
temperatura, nivel y alarmas por LoRaWAN hasta un tablero MQTT. Incluye además el enlace LoRa punto a
punto de la Parte 0, una red LoRaWAN con radio real y las pruebas de distancia y de ADR.

**Informe:** [`informe_ieee/`](informe_ieee/) (`Informe_L10_LoRa_IEEE.tex` y su PDF).
**Guía de la práctica:** `ii-l10-guia-v2.pdf`. El resumen de la guía está en `wiki/entidades/guia-l10-lorawan-oficial.md`.

## Autores

- Efraín Adolfo Alvarado Plasencia, Maestría en Ciencias de la Ingeniería Eléctrica (Cohorte IV), Universidad de Cuenca.
- Segundo integrante: *por definir* (la guía pide trabajo en parejas; el historial de git refleja solo a un autor).

## Hardware

| Pieza | Detalle |
|---|---|
| Nodo de campo | ESP32 PLC 14 (Industrial Shields) con módulo **RN2903** en el slot LORA, con antena de 915 MHz **conectada antes de energizar** |
| Esclavo Modbus | Controllino Mega, RS-485 con DE/nRE de la placa, dirección 1, 19 200 baudios, 8N1 |
| Nodos Heltec | Heltec WiFi LoRa 32 V3 (ESP32-S3 + SX1262), con el programa del docente `NodoHeltecL10.ino` |
| Pasarela | HT-M7603 de 8 canales, *packet forwarder* UDP 1700 |
| Servidor de red | ChirpStack v4 (en Docker en el portátil y el del laboratorio) |
| Tablero | Node-RED con bróker MQTT (L9) |

## Contenido

| Carpeta o archivo | Para qué |
|---|---|
| `programas_banco/` | Programas del **banco virtual** (nodo, barrido de SF, SF12, reto de excepción) y flujo `nodered_flujo_l10.json` |
| `programas_reales/` | Programas para equipos reales: `controllino_esclavo_l10/` (esclavo Modbus), `esp32plc14_modbus_lorawan/` (maestro Modbus + nodo OTAA, trama de 9 B), `Nodo_PLC14/` (programa base con traza completa del RN2903, trama de 4 B), `codec_rn2903_plc14.js` (decodificador ChirpStack) |
| `p2p_nodo/` | Firmware P2P propio de la Parte 0 (PlatformIO) |
| `resultados/` | Datos y scripts de las pruebas reales del 25 y 28 de noviembre (distancia y ADR) |
| `informe_ieee/` | Informe en LaTeX IEEE, figuras y tablas |
| `chirpstack_guia/` | Despliegue del ChirpStack propio en Docker y exportación de tramas |

## Claves: lo que NO está en el repositorio

La **AppKey** y las claves de sesión no se suben. En los programas reales la AppKey vive en
`credenciales.h`, que está excluido por [`programas_reales/.gitignore`](programas_reales/.gitignore).
Para compilar, copiar `credenciales.ejemplo.h` como `credenciales.h` y poner la clave propia.
El ejemplo trae ceros como marcador.

## Mapa de registros Modbus (esclavo: Controllino Mega, id 1)

Registros de mantenimiento (*holding registers*), 10 en total, leídos con la función 03 desde la dirección 0.

| Reg. | Contenido | Rango y conversión |
|---|---|---|
| 0 | A0 (potenciómetro P1, temperatura) | 0–1023 cuentas; décimas de °C = `c·1000/1023` |
| 1–7 | Sin uso en esta práctica (valen 0) | — |
| 8 | A1 (potenciómetro P2, nivel) | 0–1023 cuentas; décimas de % = `c·1000/1023` |
| 9 | Palabra de estado | b0 = alarma de temperatura (fuera de 5 a 30 °C); b1 = alarma de nivel (fuera de 20 a 90 %) |

Las entradas analógicas del banco leen 0–24 V y dan 0–1023 cuentas. El ESP32 PLC 14 es el **maestro**: una consulta por segundo
y no envía una lectura más vieja de 5 s.

## Trama de aplicación LoRaWAN (9 B, puerto 10, big-endian)

| Bytes | Campo | Codificación |
|---|---|---|
| 0 | Versión y alarmas | b7–b4 `VER` = 1 · b3 alarma de temperatura · b2 alarma de nivel · b1–b0 reservados |
| 1–2 | `TEMP` | `uint16`, décimas de °C |
| 3–4 | `NIV` | `uint16`, décimas de % |
| 5–8 | Marca de tiempo | `uint32`, segundos Unix UTC (0 si el reloj no se puso en hora) |

Con la trama completa (13 B de encabezado y firma) la carga física es de 22 B. Cabe en los 11 B de DR0.
Ejemplo: `18 01 56 02 19 6A F5 2E 08` es versión 1, alarma de temperatura, 34,2 °C, 53,7 % y 2026-11-12T03:10:00Z.
El decodificador es [`programas_reales/codec_rn2903_plc14.js`](programas_reales/codec_rn2903_plc14.js). Reconoce también la trama de 4 B del programa base
(contador y Vdd del RN2903, en mV).

## Plan de frecuencias y parámetros de radio

Región **US915**, canales de subida de 125 kHz: `902,3 + 0,2·n` MHz (n = 0–63) y de 500 kHz: `903,0 + 1,6·m` MHz (m = 0–7, canales 64–71).

| Sub-banda | Canales de subida | Se usó en |
|---|---|---|
| 1 | 0–7 (902,3–903,7 MHz) y 64 (903,0 MHz) | Pruebas con radio real (25 y 28 de noviembre), región `us915_0` de ChirpStack |
| 2 | 8–15 (903,9–905,3 MHz) y 65 (904,6 MHz) | Banco virtual, región `us915_1` |

| DR | Modulación | Carga útil máxima |
|---|---|---|
| 0 | SF10 / 125 kHz | 11 B |
| 1 | SF9 / 125 kHz | 53 B |
| 2 | SF8 / 125 kHz | 125 B |
| 3 | SF7 / 125 kHz | (mayor) |
| 4 | SF8 / 500 kHz | (mayor) |

OTAA, clase A, LoRaWAN 1.0.4 (Heltec) o 1.0.2 revisión B (RN2903). La subida de US915 no admite SF11 ni SF12 (tiempo de permanencia de 400 ms).
El DR0 es el más lento permitido.

## Cómo reproducir

1. Levantar ChirpStack (`chirpstack_guia/LEEME.md`), registrar la pasarela por su EUI y crear el perfil de dispositivo (región según la sub-banda, OTAA, clase A) con el decodificador `codec_rn2903_plc14.js`.
2. Cargar `controllino_esclavo_l10.ino` en el Controllino y conectar A/B del RS-485 al PLC 14.
3. Copiar `credenciales.ejemplo.h` a `credenciales.h`, poner la AppKey, y cargar `esp32plc14_modbus_lorawan.ino` en el ESP32 PLC 14 (placa «14 IOS PLC Family», módulo de extensión 1 = «LoRa (America)»).
4. Comandos por el monitor serie (115200): `enviar`, `estado`, `dr <0-4>`, `periodo <s>`, `adr on|off`, `hora <unix>`, `unir`.
5. Para las pruebas del 28 de noviembre: `resultados/prueba_distancia_219_20261128.py` y `resultados/prueba_adr_219_20261128.py`.
