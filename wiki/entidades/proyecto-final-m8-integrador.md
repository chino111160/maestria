---
tipo: entidad
modulo: [M8]
tags: [proyecto-final, modbus, rs-485, hmi, lorawan, mqtt, thingsboard, seguridad-ot, iec-62443, banco-de-control]
fecha_creacion: 2026-11-28
fecha_actualizacion: 2026-11-28
fuentes: 1
estado: activo
---

# Proyecto final M8: producto académico integrador sobre el banco de control

> **Actualización 2026-12-02:** este enunciado (Sesión 16) quedó superado por la guía oficial del proyecto en el sitio del curso, ingerida en [[guia-pf-m8-del-campo-al-erp]] (Modbus TCP, OPC UA, LoRaWAN en sub-banda 2 con ChirpStack, Node-RED y Odoo; sin HMI ni RS-485). Lo de esta página se conserva como contexto: la rúbrica de 30 %, la defensa y la prueba U5–U7 siguen siendo de la sesión; la «Propuesta de arquitectura» de abajo **ya no corresponde** a lo que pide la guía.

Fuente: [`Clase12_Cierre_Proyecto_INI.pdf`](<../../M8_Informatica Industrial/Clase12_Cierre_Proyecto_INI.pdf>). Es la **sesión 16 de 16** (cierre del curso, 59 láminas) de [[pablo-barbecho]]. El nombre del archivo dice «Clase12», pero el título interno es «Sesión 16», el mismo desfase que en otros PDF del curso. La sesión tiene tres bloques: repaso del curso (RA1–RA4), la **prueba escrita U5–U7** y el **enunciado del proyecto final**, que vale **30 % de la nota** del módulo.

## El encargo

Diseñar, configurar, asegurar y defender una red de comunicación industrial completa sobre el [[banco-de-control-ot-lab|banco de control]]. El proyecto se hace en los mismos grupos de laboratorio, con demo en vivo sobre el tablero, y debe cubrir los cuatro resultados de aprendizaje:

| RA | Qué cubre en el proyecto |
|---|---|
| RA1 | Describir la arquitectura |
| RA2 | Configurar los PLC y el HMI |
| RA3 | Diseñar y justificar la red |
| RA4 | Aplicar y analizar los protocolos |

### Piso mínimo (obligatorio, 8 %)

Una red **Modbus RTU sobre RS-485** entre los dos PLC del tablero, con tres elementos:

- **ESP32 PLC 14 (esclavo remoto):** lee un sensor de temperatura en una entrada analógica y la publica en un *holding register*, que el maestro lee con la función 03 (FC03).
- **Controllino Mega (maestro central):** lee ese registro, aplica la lógica de control y activa un relé con una carga (un foco LED de 24 V).
- **HMI Stone STWC050WT-01:** se conecta por RS-232 (Serial2 del Controllino) y muestra en tiempo real la temperatura, el estado del relé y las alarmas.

**Regla:** la temperatura viaja **solo** por Modbus RTU; nada de atajos por USB, WiFi o cable directo dentro del lazo de control. Era el proyecto final de la edición anterior; ahora es el punto de partida y lo que puntúa alto son las extensiones. **Sin piso mínimo funcionando no se evalúan las extensiones.**

### Menú de extensiones (mínimo dos, funcionando a la vez que el piso)

1. **Modbus TCP por Ethernet**: un PLC como servidor en el puerto 502, a través del switch del tablero. Evidencia: captura de la cabecera MBAP desglosada y tiempo de respuesta comparado con el lazo RTU. Clientes libres (QModMaster, `mbpoll`), no Modbus Poll.
2. **MQTT nativo a ThingsBoard**: el propio ESP32 PLC 14 publica en `v1/devices/me/telemetry` con el *Access Token*, sin scripts intermedios. Evidencia: tablero con la telemetría, estado del relé y captura MQTT.
3. **Enlace LoRaWAN remoto**: el RN2903 del ESP32 PLC 14 con antena de 915 MHz, OTAA, plan TTN_US (canales 8–15 de la **sub-banda 2** y 64–71), con The Things Stack y luego MQTT hacia ThingsBoard. Evidencia: unión OTAA verificada en la consola, una **trama binaria compacta propia con su tabla de campos** y el decodificador documentado. Solo para telemetría, no para control.
4. **Seguridad: TLS y segmentación**: MQTT por TLS (8883) con autenticación, un segmento o VLAN para OT y monitoreo pasivo. Evidencia: comparación antes/después en Wireshark (payload legible frente a cifrado) y análisis IEC 62443 con el diagrama de zonas y conductos. No puede degradar el lazo de control.
5. **HMI de varias páginas y sensores reales**: proceso, tendencias y alarmas en el Stone (es la «Práctica 8» que el manual del tablero dejó en blanco). Incluye un sensor físico en lugar del valor simulado. Opción avanzada: un SCADA abierto o un servidor OPC UA como capa de supervisión.

### Valores «canónicos» (manual del tablero §7)

| Elemento | Valor |
|---|---|
| Alimentación | 24 V DC |
| RS-485 | Controllino Mega, borneras A(+)/B(−); el ESP32 PLC 14 lo trae integrado |
| HMI | Stone, 5″, 800×480, RS-232 por conversor TTL↔RS232 |
| Relés | Controllino: 4 y 5 (SPST) y 8+9+CMN (SPDT). ESP32 PLC 14: REL-A y REL-B |
| LoRa | RN2903, TTN_US sub-banda 2, OTAA |
| MQTT | Bróker local, tópico de ThingsBoard |
| Modbus TCP | Puerto 502, IP del segmento de cada grupo |
| Librerías | ArduinoModbus o modbus-esp8266. No Mudbus |

## Rúbrica (30 %) y entregables

| Criterio | % |
|---|---|
| Piso mínimo funcionando | 8 |
| Integración de las extensiones (mínimo dos, sin romper el lazo) | 5 |
| Diagnóstico con evidencia (Wireshark de cada protocolo, desglosado) | 2 |
| HMI o tablero de visualización | 4 |
| Seguridad aplicada (al menos una contramedida real, antes/después) | 3 |
| Informe técnico (LaTeX IEEE a doble columna) | 5 |
| Presentación y defensa | 3 |

**Entregables:**
- el sistema funcionando, evaluado sobre el tablero y no con capturas;
- el **informe IEEE**;
- un **repositorio** con el código comentado, un README de réplica, el proyecto de STONE Designer y las capturas `.pcapng`; regla del docente: «lo que no está en el repositorio, no existe»;
- un **video corto de respaldo** de la demo (plan B obligatorio).

Informe y repositorio se suben al aula virtual **24 h antes de la defensa**.

**Cronograma:**
1. Hoy (S16): enunciado y formación de grupos.
2. Semana 1: propuesta de arquitectura, con visto bueno del docente.
3. Semana 2: piso mínimo funcionando.
4. Semana 3: extensiones integradas y borrador del informe.
5. Entrega: defensa.

**Las fechas exactas se publican en el aula virtual; la clase no las trae.**

**Defensa:** 12 min cronometrados más 2–3 min de preguntas del jurado. Exponen todos los integrantes, la demo es en vivo y se usan máximo 8 diapositivas. Hay 30 min antes para montar el hardware; no se depura durante la defensa.

## Prueba escrita U5–U7 (en la misma sesión)

Escrita, individual, **15 min, sin apuntes**, con preguntas cortas y el desglose de una trama campo a campo. Cubre tres unidades:

- **U5:** tramas Modbus RTU/TCP, comparación de protocolos y selección por caso. También HART, Profibus/PROFINET, DeviceNet, AS-i, BACnet, DNP3, IEC 61850 (GOOSE/SV) y OPC UA.
- **U6:** QoS de MQTT, OTAA frente a ABP en LoRaWAN, y seguridad y diseño WiFi.
- **U7:** IEC 62443 (zonas, conductos, SL1–SL4), defensa en profundidad y las contramedidas del taller S15.

Pista del docente: identificar primero el protocolo por su «firma»: `0x0564` es DNP3, el puerto 502 es Modbus TCP y un tópico indica MQTT. Las 5 preguntas de calentamiento de la clase (unit ID del MBAP, GOOSE, QoS 1, OTAA, zonas y conductos) sirven como repaso.

## Qué ya está hecho en este vault y sirve

- **Extensión 3 (LoRaWAN)**, casi lista desde el [[laboratorio-l10-lora|L10]] del 28-nov: el ESP32 PLC 14 con RN2903 se unió por OTAA a ChirpStack. Ya existen la trama de 9 B con su tabla de campos y el decodificador (`Laboratorio_L10_LoRa/programas_reales/codec_rn2903_plc14.js`), además de las pruebas de distancia y de ADR del informe del L10.
- **Formato del informe:** el del L10 (`Laboratorio_L10_LoRa/informe_ieee/`) ya es LaTeX IEEE a doble columna y sirve de plantilla.
- **Piso mínimo y extensiones 1, 2 y 4:** el [[taller-6-plc-fisicos|Taller 6]] (leído, sin hacer) cubre justamente Controllino + ESP32 PLC 14 con RS-485, la pasarela RTU→TCP y MQTT con TLS. Los conceptos están en [[../conceptos/protocolos-modbus-opcua-practica]], [[../conceptos/mqtt-publicar-suscribir]] y [[../conceptos/seguridad-en-redes-ot]].

## Propuesta de arquitectura (hito 1, borrador del 28-nov-2026)

[`Proyecto_Final_M8/propuesta/Propuesta_Arquitectura_M8.pdf`](<../../reciclaje/M8_Informatica Industrial/Proyecto_Final_M8/propuesta/>) (retirada a `reciclaje/` el 11-dic-2026): 3 págs. en LaTeX IEEE, pendiente del visto bueno del docente. Decisiones:

- **Alcance:** piso mínimo más las extensiones **3 (LoRaWAN)** y **4 (seguridad)**. La 2 queda como opcional, porque la 4 ya monta el MQTT con TLS.
- **Proceso simulado:** un recinto con ventilación. El relé 4 (SPST) hace de ventilador, con un control todo-nada con histéresis de 2 °C.
- **Alarmas:** alta temperatura (SP + 5 °C), falla del sensor y falla de comunicación (3 consultas fallidas o el latido parado). Ante una falla, el relé pasa a un estado seguro.
- **Mapa Modbus del esclavo** (ESP32 PLC 14, id 1, 19 200 8N1):
  - registros 0–3, que lee el maestro con FC03: temperatura en décimas de °C, lectura cruda del ADC, estado y latido;
  - registros 10–11, que escribe el maestro con FC06: estado del relé y alarmas, y la consigna. Así el PLC 14 puede incluirlos en su trama LoRaWAN sin que la telemetría salga del maestro.
- **Trama LoRaWAN v2** (9 B, puerto 10, cabe en DR0): versión y bits de estado, temperatura, consigna y marca de tiempo. Extiende el codec del L10.
- **Zonas IEC 62443:**
  - zona OT (todo el lazo, SL objetivo 2, sin IP expuesta);
  - zona de supervisión (servidor LoRaWAN, bróker MQTT con TLS 8883 y token, ThingsBoard; SL 1);
  - **único conducto entre ellas: LoRaWAN**, cifrado y solo de subida, así que nada de la supervisión escribe en el lazo.
- **Preguntas al docente** (sección VIII): ChirpStack y sub-banda 1, el sensor y su borne, el estado seguro del relé, cómo evidenciar el RS-485 y los integrantes y fechas.

## Diferencias que hay que aclarar con el docente

- **Sub-banda:** la clase fija TTN_US en la sub-banda 2. La pasarela HT-M7603 del laboratorio estuvo el 28-nov en la **sub-banda 1** (canales 0–7 y 64), y los nodos se pasaron a esa.
- **Servidor de red:** la clase usa The Things Stack y ThingsBoard; en el L10 se usaron ChirpStack (el propio y el del laboratorio, 192.168.8.219) y Node-RED. Hay que confirmar si ChirpStack vale para la extensión 3.
- **Roles de Modbus invertidos:** `programas_reales/esp32plc14_modbus_lorawan/` hace al ESP32 PLC 14 **maestro** que lee al Controllino. En el piso mínimo es al revés: el PLC 14 es **esclavo** y el Controllino Mega el maestro. Para reutilizarlo hay que invertir los papeles.

## Conexión con la tesis / IA + automatización

Es el patrón «pasarela para PLC heredados» (campo, control, supervisión y nube) que el docente presenta con los casos de DataLights. Es la misma arquitectura de capas que necesita la sombra digital de [SynchroCity](../tesis/protocolo.md):
- sensores de campo con calidad del dato;
- un enlace de telemetría (LoRaWAN o MQTT) separado del lazo de control;
- seguridad por zonas y conductos.

La regla «LoRaWAN para telemetría, no para control» del proyecto coincide con la decisión de la sombra digital, que es unidireccional (físico→virtual) y no manda sobre los semáforos. Ver [[../sintesis/m8-aplicada-a-synchrocity-opcua]].
