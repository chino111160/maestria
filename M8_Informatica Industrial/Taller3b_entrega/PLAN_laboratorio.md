# Plan para el laboratorio del Taller 3b (jueves 19-nov-2026)

Equipos confirmados: **Controllino** y **ESP32 PLC 14**. Tiempo del taller en la guía: 4 h. Orden de prioridad de la guía: **primero que todo responda Modbus TCP (bloques 1 y 2); si falta tiempo se recorta MQTT antes que RS-485.**

Marca de confianza: lo que viene de la guía está sin marca. Lo que es **deducción mía** (por ser tu equipo Windows con Docker en WSL2, algo que la guía no cubre) lleva *(adaptación, sin probar)*.

## 0. Antes de salir de casa

- [ ] Arduino IDE con los paquetes de placas **Controllino** e **industrialshields-esp32**, y las librerías `ArduinoModbus` (con `ArduinoRS485`), `Ethernet`, Tools40 y `PubSubClient`.
- [ ] **Compilar en casa un ejemplo para el ESP32** (la primera compilación descarga la toolchain y tarda; no lo dejes para el laboratorio).
- [ ] Wireshark, Python con `pymodbus`, y el laboratorio `ot-lab` arrancado (`docker compose ps`: los 9 servicios *Up*).
- [ ] Certificados de Mosquitto: CA y certificado del servidor con `openssl` (guía: «antes de clase, o 10 min extra»). Guardarlos como `ca.crt`, `server.crt` y `server.key`.
- [ ] Un cuaderno o archivo para anotar **modelo exacto** de cada equipo (¿Controllino MAXI, MEGA o MINI?) y si el switch es gestionable. Si el Controllino es MINI, E8, E9 y E12 cambian de equipo (guía, lámina 4).
- [ ] Llevar: portátil y su cargador, adaptador USB-Ethernet, adaptador USB-RS485, 2 resistencias de 120 Ω, cables, destornillador, fuente de 24 V (si no la da el laboratorio), cables USB para programar.
- [ ] Carpeta `Taller3b_entrega/evidencias/` creada y vacía.

## 1. Bloque 1: topología (≈45 min)

1. Conecta la fuente de 24 V **con el banco apagado**, luego los PLC al switch y el USB-Ethernet al portátil.
2. IP del portátil en el adaptador USB-Ethernet: `192.168.10.1`, máscara `255.255.255.0`, **sin puerta de enlace** *(adaptación, sin probar: en Windows se hace desde Configuración de red; la guía usa `ip addr add` de Linux)*.
3. Verifica con `ping 192.168.10.11` y `ping 192.168.10.12` (aún sin firmware no responderán: se repite en el bloque 2).
4. Camino de Docker: usar **bridge con traducción de direcciones**. `macvlan` no funciona en Windows (lo dice la guía).
5. Evidencia: foto del montaje, captura de la configuración de red y de `docker network ls`.

## 2. Bloque 2: firmware (≈70 min)

**Orden recomendado (el más rápido primero):** Arduino IDE con los esqueletos de `firmware/` (copiados de las láminas 17 y 18 de la guía; **sin probar en placa**). Los nombres de pin dependen del modelo exacto de placa: abre `File → Examples → Tools40` y úsalo como base si no compila. OpenPLC Editor (ladder `%QX0.0 := %IX0.0`) es la opción de respaldo si Arduino da problemas, y no exige escribir C++.

1. Sube `firmware/controllino_tcp/controllino_tcp.ino` al Controllino (IP `.11`).
2. Sube `firmware/esp32_tcp/esp32_tcp.ino` al ESP32 (IP `.12`).
3. Verifica con `mbpoll` desde el portátil:
   - Leer cuatro coils: `mbpoll -m tcp -a 1 -t 0 -r 1 -c 4 192.168.10.11`
   - Escribir el coil 0: `mbpoll -m tcp -a 1 -t 0 -r 1 192.168.10.11 1`
   - Lo mismo con `192.168.10.12`.
4. **El éxito es el clic del relé.** Grábalo en un video corto o fotografía el LED de salida.
5. *(adaptación, sin probar)* Si `mbpoll` no corre en Windows, usa `pymodbus` desde Python en Windows (apunta a las mismas direcciones). Anota cuál usaste.
6. Si te sobra tiempo: en el OpenPLC de Docker (`http://localhost:8080`) añade los dos PLC como *Slave Devices* (Generic Modbus TCP, puerto 502) y, en Ignition, como dispositivos Modbus TCP.

## 3. Bloque 3: RS-485 y pasarela (≈40 min)

1. Cableado: A con A, B con B, **masa común** (tres hilos) y **120 Ω en ambos extremos**. Con el banco apagado.
2. Controllino: esclavo Modbus RTU de identificador 1 a 19200 8N1 (`ModbusRTUServer` de ArduinoModbus). ESP32: maestro RTU (`ModbusRTUMaster` de Tools40) que copia lo leído a sus propios holding registers TCP. **Estos dos programas no están en las láminas: parte de los ejemplos de las librerías** (no los escribí para no inventar la API).
3. Prueba: consulta por Modbus TCP al `.12` y comprueba que devuelve lo del Controllino.
4. Sniffer: USB-RS485 en paralelo al bus (tercer oyente). En Windows, vuelca los bytes crudos en hexadecimal con Python (`pymodbus` con `framer='rtu'` o `serial.read()`); la vía `socat` + Wireshark de la guía es de Linux *(adaptación, sin probar)*. Busca el ID, el código de función, el CRC y el silencio entre tramas.

## 4. Bloque 4: MQTT (≈30 min; se recorta primero si falta tiempo)

1. El ESP32 publica `ot/esp32/nivel` cada segundo contra `192.168.10.1:1883`, **no** contra `172.28.0.60`. El 1883 debe estar publicado en el portátil.
2. *(adaptación, sin probar)* Si no llega nada, revisa el cortafuegos de Windows para el 1883 en ese adaptador de red.
3. Captura en el adaptador USB-Ethernet con el filtro `mqtt`; abre un PUBLISH y comprueba que el tópico y el valor se leen.
4. Añade el listener `8883` con `cafile`, `certfile` y `keyfile` en `mosquitto.conf`, publica el puerto, apunta el ESP32 al 8883 y repite la captura.
5. Ethernet frente a WiFi: mismo firmware, I/O Graph de Wireshark con filtro `mqtt`; añade interferencia durante la captura WiFi.

## 5. Ejercicios: qué dejar capturado antes de salir

Cada ejercicio termina con cuatro cosas: **`.pcapng` con filtro de visualización guardado, pantallazo con campos señalados, un párrafo y el fragmento de configuración.** Lo ideal es dejar las capturas hechas en el laboratorio y redactar en casa.

| Ej. | Qué dejar hecho en el laboratorio | Dato clave |
|---|---|---|
| E8 (en clase) | Ignition sondeando a la vez `modbus-sim`, OpenPLC y Controllino; captura con la columna `tcp.time_delta` | Los tres tiempos. El Controllino debería salir más lento |
| E9 | Captura en el puerto espejo y en la NIC del portátil, del mismo tráfico | **Requiere switch gestionable.** Si no hay, anótalo y se explica |
| E10 | Mismo firmware por cable y por WiFi, con y sin interferencia; `tcp.analysis.retransmission` | Latencia, *jitter*, retransmisiones |
| E11 | Consulta al ESP32 de un registro del Controllino frente a consulta directa al Controllino | Escribe y lee de vuelta, para no medir una copia en caché |
| E12 | Regla de cortafuegos que solo permita TCP 502 desde Ignition hacia `192.168.10.0/24` | La guía usa `nftables` en el anfitrión (Linux); en Windows habría que usar el cortafuegos de Windows *(adaptación, sin probar; consultarlo con el docente)* |
| E13 | Escritura no autorizada desde un tercer equipo y una regla de detección | Alertar por códigos de función 5, 6, 15 y 16 |
| E14 | PUBLISH en claro frente a TLS | Qué sigue visible con TLS: tamaños, periodicidad y metadatos |

## 6. Cuando pase algo imprevisto

- El PLC no responde al `ping`: revisa IP del portátil, cable, switch y que el firmware sea el cargado.
- No se compila el ESP32: abre el ejemplo de Tools40 de tu modelo, no el sketch de `firmware/`.
- RS-485 sin respuesta: lo más habitual es A y B invertidas, falta de masa común o de la resistencia de 120 Ω.
- No llega MQTT: dirección (`192.168.10.1`, no la del contenedor), puerto publicado y cortafuegos.

## 7. Al volver

1. Pasa las capturas y fotos a `evidencias/`, con el nombre del ejercicio.
2. Llena la plantilla `informe_ieee/Informe_Taller3b_PLC_IEEE.tex`: cada `[POR MEDIR: …]` con tu dato; si algo no se hizo, dilo con el motivo.
3. Sube **un solo PDF** a la tarjeta «Taller 3b». Antes de enviar, revisa: la web no deja quitar una entrega.
