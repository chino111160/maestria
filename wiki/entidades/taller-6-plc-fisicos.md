---
tipo: entidad
modulo: [M8]
tags: [plc, controllino, esp32, modbus-tcp, modbus-rtu, rs485, mqtt, tls, wireshark, docker, macvlan, seguridad-ot, taller]
fecha_creacion: 2026-11-18
fecha_actualizacion: 2026-12-05
fuentes: 1
estado: pendiente
---

# Taller 6 — Integración de los PLC físicos (Controllino + ESP32 PLC 14) (M8)

Guía del docente ([[pablo-barbecho]]) de una sesión de **4 horas** sobre el laboratorio `ot-lab` ya en marcha ([[taller-1-docker]], [[taller-5-practicas-guiadas-otlab]]). El archivo se llama `Taller3_PLC_fisicos_INI.pdf` (35 láminas; la web del curso lo muestra como «Taller 3b»), pero el título interno es **«Taller 6 — Integración de los PLC físicos»**: mismo desajuste nombre/título que ya se vio con los Talleres 4 y 5. Fuente cruda: `M8_Informatica Industrial/Taller3b_entrega/Taller3_PLC_fisicos_INI.pdf` (movida el 2026-11-18 a la carpeta única de esta práctica, junto con la plantilla del informe; el PDF está en `.gitignore`).

**Estado: NO hecho.** Es un taller que exige **hardware real** (los dos PLC, fuente de 24 V, switch, adaptador USB-Ethernet y USB-RS485). Solo está leído e ingerido. El banco virtual del docente (Practicas-Banco-Deet, el de L9/L10) tiene un Controllino y un ESP32 PLC emulados, pero con otro flujo de trabajo (se suben sketches por el portal/API) y **sin** cable, relé ni captura de paquetes reales; no sustituye este taller. *(Lectura propia, no confirmada con el docente.)*

## Qué se ha hecho hasta ahora (2026-11-18)

1. **Lectura e ingesta de la guía** (35 láminas): esta página, más las filas en el índice, la bitácora, la página del módulo y `pendientes.md`.
2. **Plantilla del informe** (2026-11-18): `Taller3b_entrega/informe_ieee/Informe_Taller3b_PLC_IEEE.tex` (IEEE, 3 págs.) y `Taller3b_entrega/LEEME.md` con la hoja de evidencias por ejercicio. La web admite **un solo PDF** (máx. 15 MB) en la tarjeta «Taller 3b» (sin fecha límite, informe «Pendiente»), así que todo va en un informe, como el del Taller 5. La plantilla trae solo lo ya redactable (introducción, montaje previsto, descripción de cada bloque, tabla E8–E14 con lo que anticipa la guía) y deja cada dato propio con la marca roja `[POR MEDIR: …]`.
3. **Plan del laboratorio y programas de partida** (2026-11-18, para el jueves 19-nov, con Controllino y ESP32 PLC 14 confirmados): `Taller3b_entrega/PLAN_laboratorio.md` (antes de salir, los cuatro bloques con tiempos, evidencias por ejercicio, imprevistos) y `firmware/` con el esclavo TCP del Controllino y del ESP32 copiados de las láminas 17–18 (**sin probar en placa**). Las partes específicas de Windows con Docker en WSL2 (IP del adaptador, `mbpoll`, sniffer serie sin `socat`, cortafuegos en vez de `nftables`) están marcadas como adaptaciones sin probar. El esclavo RTU del Controllino y el maestro RTU del ESP32 no están en las láminas y no se escribieron.
4. **No se hizo nada con hardware:** ni cableado, ni firmware, ni `mbpoll`, ni capturas, ni E8–E14. No existe ningún dato medido de este taller.

## Qué cambia respecto al Taller 5

El laboratorio deja de ser simulado: Ignition, FUXA y el OpenPLC de Docker leen y escriben en **hardware de nivel 0/1** por Modbus TCP, Modbus RTU (RS485) y MQTT. El SCADA no nota la diferencia; el cable y Wireshark, sí. Es la primera vez en el curso que una escritura Modbus tiene efecto físico: **el relé hace clic**.

## Los dos equipos

| | Controllino (MAXI/MEGA) | ESP32 PLC 14 (Industrial Shields) |
|---|---|---|
| MCU | ATmega2560, 16 MHz | ESP32 doble núcleo, 240 MHz |
| Ethernet | Sí (W5100, 10/100, solo 4 sockets) | Sí (RJ45) |
| Inalámbrico | No | WiFi + BLE |
| Serie industrial | RS485 | RS485 half-duplex |
| Rol | Esclavo Modbus TCP «clásico»: cableado, lento, determinista | Esclavo TCP, **pasarela RTU→TCP** y publicador MQTT; Ethernet vs WiFi |

Si el banco trae un Controllino **MINI** (sin Ethernet ni RS485): se conecta por USB como esclavo RTU y el ESP32 hace de pasarela; E8, E9 y E12 cambian de sujeto (usar el ESP32).

## Plan de 4 horas (5 bloques)

| Hora | Bloque | Contenido |
|---|---|---|
| 0:00–0:20 | 0 Arranque | equipos sobre la mesa y mapa del taller |
| 0:20–1:05 | 1 Topología y direccionamiento | cableado (20 min) + IPs y redes Docker (25 min) |
| 1:05–2:15 | 2 Firmware | OpenPLC Editor (25 min) + Arduino IDE (45 min) |
| 2:25–3:05 | 3 Modbus RTU sobre RS485 | teoría 10 + pasarela 30 |
| 3:05–3:35 | 4 MQTT desde el ESP32 | publicar 15 + TLS 15 (claro vs TLS, Ethernet vs WiFi) |
| 3:35–3:55 | 5 Ejercicios E8–E14 | E8 en clase, el resto de tarea |

Criterio: primero que todo responda Modbus TCP (bloques 1–2); si falta tiempo se recorta el bloque 4 antes que el 3. La primera compilación para ESP32 descarga la toolchain: lanzarla en el minuto 0.

## Bloque 1 — Topología

- **Dos redes:** Docker `172.28.0.0/24` (niveles 2–3: Ignition :8088, FUXA, Node-RED :1880, OpenPLC :8080, Mosquitto, `modbus-sim` :5020) y la **red física `192.168.10.0/24`** (niveles 0–1) en una **NIC dedicada** (`eth1`, USB-Ethernet). Direcciones: `.1` host · `.11` Controllino · `.12` ESP32.
- **Sin puerta de enlace en los PLC:** un dispositivo de nivel 0/1 sin ruta de salida es una decisión de seguridad, no una carencia. Alimentación a 24 V; el USB solo para programar y monitor serie.
- **Port mirroring:** con un switch gestionable se copia el puerto del PLC a una tercera NIC **sin IP** (`eth2`): es la posición de un IDS industrial (sensor pasivo). Sin switch gestionable, se captura en `eth1`.
- **Dos caminos desde los contenedores hasta los PLC:** *bridge + NAT* (por defecto; los contenedores salen por el host) o *macvlan + `ot-shim`* (solo Linux; los contenedores reciben `.128–.254` en la misma red física). Ver [[contenedores-docker]].

## Bloque 2 — Firmware

- **OpenPLC Editor** (ladder) y **OpenPLC en Docker** con *Slave Devices* apuntando a los PLC físicos.
- **Arduino IDE** con paquetes de placas y librerías. **ESP32:** librería **Tools40** (esclavo TCP y maestro RTU). **Controllino MAXI:** `ArduinoModbus` + `Ethernet`, `ModbusTCPServer` con `configureCoils/DiscreteInputs/HoldingRegisters(0, 8)`; los pines se usan con nombre (`CONTROLLINO_D0` = salida a relé, `CONTROLLINO_A0` = entrada digital a 24 V); el `loop` acepta el cliente, hace `poll()` y copia entrada→discrete input y coil→salida.
- **Verificación con `mbpoll`** desde el host: `mbpoll -m tcp -a 1 -t 0 -r 1 -c 4 192.168.10.11` (lee 4 coils) y `... -r 1 192.168.10.11 1` (escribe el coil 0). Mismos comandos contra `.12`. El éxito no está en la pantalla sino en el **relé**. Si ambos responden, el bloque 2 está completo.

> Nota de enlace: la librería del ESP32 aquí es **Tools40**, no `modbus-esp8266` ni la que use el banco virtual. Al portar un sketch del banco a hardware real hay que reescribir la parte Modbus.

## Bloque 3 — Modbus RTU sobre RS485 y pasarela RTU→TCP

- **Capa física:** par diferencial A/B, multipunto, half-duplex, hasta 1200 m y 32 nodos por segmento; **120 Ω en ambos extremos** y masa común (tres hilos entre los PLC).
- **El silencio es protocolo:** en RTU no hay cabecera de inicio; el silencio entre tramas delimita los mensajes (un analizador reconstruye por tiempo o por CRC). Cabecera distinta de Modbus TCP (MBAP), mismo PDU.
- **Pasarela:** Ignition → Modbus TCP :502 → **ESP32** (esclavo TCP + maestro RTU, `ModbusRTUMaster` de Tools40) → RS485 a 19200 8N1 → **Controllino** (esclavo RTU, ID 1, `ModbusRTUServer` de ArduinoModbus). El ESP32 copia los registros leídos a su propia tabla TCP. Es lo que hacen los gateways Moxa o Anybus.
- **Sniffer serie:** adaptador USB-RS485 *en paralelo* al bus (tercer oyente, no tercer nodo; la versión serie del port mirroring). Wireshark no lee serie: bytes crudos con `pymodbus` (`ModbusSerialClient`, `framer='rtu'`) o `socat -d -d pty,raw,echo=0 tcp-listen:5555,reuseaddr` y *Decode As → mbrtu*. Buscar: ID, código de función, CRC y el silencio entre tramas.

## Bloque 4 — MQTT desde el ESP32

- `PubSubClient` publica `ot/esp32/nivel` cada 1 s y se suscribe a `ot/esp32/cmd` contra el Mosquitto del compose. Publica a `192.168.10.1:1883` (puerto publicado en el host), no a `172.28.0.60`. Consumen Node-RED (`mqtt in`) e Ignition (MQTT Engine). **El patrón se invierte:** en Modbus el SCADA pregunta; en MQTT el dispositivo publica y quien necesita el dato se suscribe. Ver [[mqtt-publicar-suscribir]].
- **1883 en claro vs 8883 con TLS:** capturar el PUBLISH en claro (tópico y payload legibles); habilitar un listener 8883 en `mosquitto.conf` (`cafile`, `certfile`, `keyfile`, certificado autofirmado; trabajo previo: generar CA y certificado con `openssl` antes de clase, o 10 min extra); apuntar el ESP32 al 8883 y repetir.
- **Ethernet vs WiFi:** mismo firmware, dos medios; en Wireshark *Statistics → I/O Graph* con filtro `mqtt`. Por cable el espaciado es una línea regular; por WiFi «respira». Por eso el WiFi sirve para telemetría y no para lazos de control con plazo.

## Ejercicios E8–E14 (E8 en clase; E9–E14 de tarea, en pareja)

| Ej. | Qué pide | Qué debe salir |
|---|---|---|
| E8 | Simulado vs real: Ignition sondea `modbus-sim`, OpenPLC y el Controllino a la vez; comparar `tcp.time_delta` | El Controllino (AVR 16 MHz + W5100) un orden de magnitud más lento; el periodo de sondeo no puede bajar del tiempo de respuesta del esclavo más lento, o se acumulan colas y timeouts |
| E9 | Port mirroring: capturar Ignition→Controllino desde el puerto espejo y comparar con `eth1` | El espejo ve solo el tráfico del puerto del Controllino; `eth1` ve además lo del host (ARP, ESP32, MQTT); el espejo ve tráfico que no pasa por el host |
| E10 | Ethernet vs WiFi con el mismo firmware; latencia, jitter, `tcp.analysis.retransmission`; repetir con interferencia | WiFi acepta telemetría, no lazos con plazo |
| E11 | Pasarela RTU→TCP: medir el tiempo extra frente a consulta TCP directa | ≈ round-trip RS485 completo (a 19200 8N1, varios ms por trama) + proceso del ESP32. Si sale «cero», se lee la copia en caché: escribir y leer de vuelta |
| E12 | Segmentación real con `nftables` en el host: solo TCP 502 desde la IP de Ignition hacia `192.168.10.0/24`; verificar con `nmap` desde otro contenedor y con un intento de escritura desde la red doméstica | Regla en **FORWARD**, no en INPUT (error típico) |
| E13 | Escritura no autorizada con efecto físico desde un tercer host; regla de detección (Zeek/Suricata) que alerte de escrituras | Alertar por FC 5, 6, 15, 16 hacia el 502 desde una IP distinta del SCADA; es la versión física del honeypot del Taller 5 |
| E14 | MQTT en claro vs TLS | Con TLS siguen visibles tamaño, periodicidad y SNI: cifrar no es ocultar que se habla, es ocultar qué se dice |

**Entregable de cada ejercicio** (mismo formato que E1–E7 del Taller 5): (1) captura `.pcap/.pcapng` con filtro de visualización guardado, (2) pantallazo de Wireshark con campos señalados, (3) un párrafo de conclusiones, (4) fragmento de configuración o firmware tocado (no el archivo completo). **Fecha de entrega: sin fijar en el material** («fijar la fecha de entrega» en la última lámina de dudas).

Material solo para el docente (láminas 33–35, no proyectadas): Ethernet industrial en tiempo real (PROFINET con TIA Portal + PLCSIM Advanced o `p-net`; EtherNet/IP con OpENer; EtherCAT con SOEM + esclavo real; no van en Docker porque trabajan en capa 2 con ciclos de ms), pistas de corrección E8–E14 y checklist del banco (fuente 24 V, firmware precompilado, USB-RS485 y dos resistencias de 120 Ω por banco, switch gestionable en al menos un banco).

## Conexión con automatización + IA y tesis

- **E8/E10 (latencia y jitter medidos):** son los números que hacen falta para decidir la frecuencia de muestreo de una sombra digital: en [[synchrocity-algoritmos-m5]] y la tesis el dato físico→virtual llega por canales con retardo y jitter distintos; esto enseña a medirlo en vez de suponerlo.
- **MQTT del ESP32 (pub/sub):** es el patrón natural para publicar detecciones y conteos de nodos de borde hacia el modelo virtual.
- **E12–E14 (segmentación, detección, TLS):** ver [[seguridad-en-redes-ot]]; un detector de escrituras Modbus anómalas es un caso simple de IA/detección de anomalías en OT.
- **Banco E1 del gemelo (2026-12-05):** el Controllino de este taller es el «controlador» del banco de hardware en el lazo del gemelo complementario (`fase7_gemelo/banco_hil/` de [[repositorio-gemelos-digitales]]): mismo esclavo TCP con 8 registros holding, un sketch de semáforo con relés D0 a D5 (sin probar en placa) y SUMO de planta. Ver [[../sintesis/gemelo-digital-complemento-synchrocity]].
- **Pasarela RTU→TCP:** mismo patrón que el nodo LoRa del [[laboratorio-l10-lora]] (dispositivo de campo + pasarela + SCADA), con otra capa física. Ver también [[protocolos-modbus-opcua-practica]] y [[banco-de-control-ot-lab]].
