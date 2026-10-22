---
tipo: entidad
modulo: [M8]
tags: [docker, ot-lab, modbus, opc-ua, scada, ignition, wireshark, honeypot, mqtt, node-red, fuxa, taller]
fecha_creacion: 2026-09-30
fecha_actualizacion: 2026-10-07
fuentes: 1
estado: activo
---

# Taller 5 — Prácticas guiadas del laboratorio: Modbus, OPC UA, SCADA, tráfico y honeypot (M8)

Guía del docente para una sesión de 4 horas (+2h extra), sobre el laboratorio `ot-lab` ya instalado ([[taller-1-docker]]). El archivo se llama `Taller2_Practicas_guiadas_otlab_INI.pdf` pero internamente es **"Taller 5"** — mismo desajuste nombre/título interno que ya se vio con `Taller4_otlab_puesta_en_marcha_INI.pdf` (era el cap. 4, no un taller aparte). Recorre la cadena completa **campo → control → SCADA → tráfico → seguridad**, con teoría breve antes de cada práctica (clases 3, 6, 10, 12, 13, 15). Resuelto por el usuario mismo, tecleando cada comando y cada clic, con explicación paso a paso por ser nuevo en el tema — no ejecutado automáticamente.

## Estructura (5 bloques + extra, 70 diapositivas)

| Bloque | Tiempo | Contenido |
|---|---|---|
| 0 — Arranque | 15 min | `docker compose ps`, las 5 marcas del Taller 4 |
| 1 — Modbus TCP | 50 min | Teoría MBAP/PDU a fondo, prácticas 1a (script) y 1b (OpenPLC maestro+esclavo) |
| 2 — OPC UA | 40 min | OPC clásico vs. UA, los 2 servidores, UaExpert (sustituido por cliente en contenedor), Ignition como cliente |
| 3 — SCADA | 50 min | Teoría del SCADA por dentro, Device Connections, tags, vista Perspective |
| 4 — Tráfico | 45 min | Captura con `netshoot`, cifrado vs. claro, estadísticas, `nmap` |
| 5 — Honeypot | 20 min | Reconocimiento y ataque simulado contra Conpot, correlación de logs |
| Extra — FUXA/Node-RED | +2h | MQTT, SCADA alternativo |

## Bloque 1 — Modbus TCP

**Práctica 1a**: configuración del "PLC del ejemplo" (pulsador, LED, ventilador, temperatura, CO2, consigna, umbral) en `modbus/server.json`, verificada por lectura/escritura manual con `pymodbus` en una consola Python interactiva dentro de un contenedor efímero. Los dos retos de la guía resueltos completos:

- **Reto de bits** (4 entradas + 5 salidas): lectura en bloque, arranque de un actuador aislado (`write_coil`), y **parada de emergencia en una sola trama** (`write_coils`, FC 15) — con la reflexión de por qué una escritura atómica es indispensable en una emergencia real (una secuencia de 5 escrituras sueltas puede quedar a medias si la red falla a mitad de camino, dejando el proceso en un estado peligroso).
- **Reto de palabras** (4 medidas + 5 parámetros): lectura en bloque, ajuste de un parámetro aislado, "modo verano" con `write_registers` (FC 16), y la pregunta de cierre resuelta con evidencia real: `write_register(2, 70000)` y `write_register(0, -5)` los rechaza **pymodbus antes de enviar nada** (`struct.error`), mientras que escribir 5 valores desbordando más allá de los registros declarados **sí se acepta sin queja** — Modbus no valida nada en el servidor.

**Práctica 1b**: programa `monito.st` (copiado exacto de la lámina 28) subido a OpenPLC vía su API HTTP (`upload-program` → `upload-program-action` → `compile-program`, sesión autenticada con `curl`, sin usar el diálogo de archivo del navegador), compilado sin errores, lanzado y configurado como maestro del `Slave Device` `ModbusSim` con el mapeo exacto de la lámina 27. Confirmado con `docker logs` en modo `DEBUG` que OpenPLC sondea cada 100 ms. Dos pruebas dinámicas de escritura de vuelta (write-back): apagar el pulsador apaga el LED solo; subir el CO2 sobre el umbral enciende el ventilador solo — ambas verificadas leyendo directamente el coil real de `modbus-sim`, no solo el valor interno de OpenPLC.

**Hallazgo real — interferencia de dos maestros simultáneos**: al reconfigurar `server.json` para el reto de bits/palabras sin detener antes el programa `monito` de OpenPLC (que seguía sondeando cada 100 ms), una lectura de coils mostró `[True, False]` en vez del `[False, False]` declarado — porque OpenPLC, con su lógica `led := pulsador`, reescribió el coil casi al instante después de que `modbus-sim` arrancara con la nueva configuración. Lección real y no buscada de cómo compiten varios maestros por el mismo esclavo — se resolvió deteniendo el PLC (`Stop PLC`) antes de cada reto.

**Reto de captura completa en Wireshark (07-oct-2026).** La web del curso (`pbarbecho.com/docencia/informatica-industrial/`, versión de **78 láminas**; el PDF local tiene 70) añade en este bloque un reto en parejas (lámina 32): repetir las nueve peticiones de los dos tableros en una sola sesión de Python, con Wireshark capturando, y rellenar una tabla (FC, dónde van los datos, bytes de la PDU, valor). Entregable: la tabla, una captura de pantalla con los 9 pares visibles y `tableros.pcapng`. Resuelto paso a paso por el usuario, que leyó los bytes de cada paquete; detalle completo en [`RETO_wireshark_tableros_resultado.md`](<../../M8_Informatica Industrial/Taller_2_entrega/RETO_wireshark_tableros_resultado.md>).
- **Montaje:** `server.json` con los dos tableros a la vez (bits y palabras, antes solo estaba el de palabras), OpenPLC detenido, `tableros.py` (las 9 peticiones en **una** conexión) y `capturar_tableros.sh` (recrea `modbus-sim`, captura en segundo plano con `netshoot` + `tshark`, ejecuta las peticiones y espera).
- **Lección de proceso:** una captura debe estar *escuchando antes* del tráfico que se quiere ver. Dos intentos fallaron porque el script se ejecutó cuando la captura ya había terminado (una sola terminal, ocupada); el archivo solo traía el sondeo de Ignition, FUXA y Node-RED. Se resolvió automatizando el orden (captura en segundo plano → acción → espera).
- **Reglas de lectura que salieron del reto:** `PDU = Length − 1` y `Len de TCP = 7 + PDU`; lecturas con datos en la Response (bits empaquetados con el primero en el bit menos significativo, relleno con ceros), escrituras con datos en la Query; un coil encendido es `FF00`; la escritura simple repite todo en la Response (eco) y la múltiple solo `FC + inicio + cantidad`; los registros son enteros de 16 bits, byte alto primero.
- **Fila 9 (`write_registers(3, [1,2,3,4,5])`) sin excepción:** escribe los registros 3 a 7 aunque solo estaban declarados 0 a 4, porque `initializeUndefinedRegisters: true` crea los no declarados. Un servidor sin esa propiedad respondió lo mismo con `0x90` y excepción 2 (dirección ilegal): rechazar o no es decisión del dispositivo, el protocolo no valida rangos.
- **Statistics → Conversations:** una sola conexión TCP de la sesión (`172.28.0.1:36278 ↔ 172.28.0.30:5020`, 26 paquetes en 4,9 ms; el origen es la puerta de enlace del bridge por el NAT de Docker) y Transaction ID de 1 a 9, uno por petición. Contraste con `modbus_reg.py`, que abre una conexión por ejecución y siempre empieza en 1.
- **Estado de la entrega:** tabla completa y comprobada contra la salida del script y contra la captura; pendientes, a cargo del usuario, la captura de pantalla y exportar `tableros.pcapng` (si exporta solo sus 18 paquetes, con otro nombre para no sobrescribir la captura completa).
- **Informe IEEE del reto (7-oct-2026):** `Taller_2_entrega/Informe_Reto_Wireshark_Tableros_IEEE.pdf` (`IEEEtran`, 3 páginas), con fuente y figura en `Taller_2_entrega/informe_reto_wireshark/`. Contiene la tabla de las 9 peticiones, una figura con la anatomía de una Query (paquete 44) y de una Response (paquete 49) dibujada con los bytes reales, el método de lectura, el análisis de la conexión única y del Transaction ID, la fila 9 sin excepción y las implicaciones de seguridad. Declara el apoyo de Claude como guía y verificador. No incluye la captura de pantalla de Wireshark, que el usuario aún no ha tomado.

## Bloque 2 — OPC UA

**Práctica 2a**: verificados los dos servidores con el cliente mínimo en contenedor (alternativa que la propia guía ofrece a UaExpert, que exige cuenta): `opcua-py` (propio, `Tanque1.Nivel/Temperatura/Valvula`) y `opc-plc` (simulador oficial de Microsoft, árbol de 9 nodos bajo `Objects` — mucho más rico, confirma su rol de "estresar" con volumen).

**Práctica 2b**: `Valvula` confirmada como la única variable escribible (`write_value(True)`/`write_value(False)`, verificado por lectura posterior) — `Nivel` y `Temperatura` son de solo lectura por diseño del servidor.

**Práctica 2c**: agregada la conexión `OPC_PLC` en Ignition (`opc.tcp://opc-plc:50000`, seguridad `None/None`, autenticación `Anonymous`, certificado confiado) usando el asistente completo paso a paso; reutilizada `opcua-py-lab` (ya existente de la sesión del 24-sep) en vez de duplicarla. Resultado: **3/3 Connected Servers**.

## Bloque 3 — SCADA con Ignition

**Práctica 3a**: dos Device Connections Modbus TCP creadas — `OpenPLC` (172.28.0.10:502) y `ModbusSim` (172.28.0.30:5020), ambas `CONNECTED`.

**Práctica 3b**: proyecto nuevo `Practica_Modbus` creado en el Designer; tres tags OPC creados a mano (`HR1`/`HR2`/`HR3` → `[ModbusSim]HR1..3`), leyendo en vivo. Se explicó la ruta completa: `modbus-sim` (esclavo) → Device Connection (Práctica 3a) → servidor OPC UA interno de Ignition (traductor universal de protocolos) → tag con nombre (Práctica 3b).

**Práctica 3c**: vista Perspective `PRINCIPAL` creada, con los 3 tags arrastrados como componentes `Label` (equivalente en Perspective al "Numeric Label" de Vision que menciona la guía). Verificado en una **sesión web real** (`localhost:8088/data/perspective/client/Practica_Modbus`, en el navegador, sin el Designer de por medio) que los tres valores se actualizan solos — incluida una escritura en vivo desde Python (`write_register(1, 999)`) que se reflejó en la pantalla sin refrescar, el criterio de éxito exacto de la lámina 43.

**Incidente durante el bloque**: el módulo de prueba de Ignition (`Trial Mode`) expiró dos veces durante la sesión (cada ventana dura 2h) — resuelto ambas veces con "Log In to Reset" desde el panel web.

## Bloque 4 — Captura de tráfico

**Práctica 4a**: capturado el tráfico Modbus de OpenPLC hacia `modbus-sim` con `netshoot --net container:openplc` + `tshark -d tcp.port==5020,mbtcp` (mismo fix de puerto/disector que documenta la guía, ya visto también en la sesión del 24-sep). Confirmada la "firma" de sondeo: transacciones cada ~100 ms exactos, alternando FC 2/3/4.

**Práctica 4b**: comparación cifrado vs. claro con dos capturas reales (no con UaExpert, con Ignition):
- **Sin cifrar** (conexión `opcua-py-lab`, `None/None`): filtro `-Y opcua` reconoce `PublishRequest`/`PublishResponse`; inspección de un paquete (`-V`) muestra el valor real en texto plano: `Double: 76.8887457065281`.
- **Cifrado** (conexión nueva `OPC_PLC_cifrado`, `Basic256Sha256`/`SignAndEncrypt`, con `OPC_PLC` deshabilitada temporalmente para no mezclar tráfico): el filtro `-Y opcua` no reconoce nada; Wireshark ni siquiera etiqueta el protocolo como `OpcUa` en el resumen, solo `TCP` genérico. El volcado hexadecimal (`-x`) muestra las 4 letras legibles `MSGF` (cabecera del mensaje: "es un mensaje OPC UA completo") seguidas de bytes sin ningún patrón reconocible — ni un solo valor legible.

**Práctica 4c**: en el Wireshark real de Windows (no `tshark`), **Statistics → Conversations** confirmó una sola conversación TCP persistente (se suele decir que Modbus, a diferencia de OPC UA, abre y cierra conexiones, pero la comparativa del bloque extra mostró que Ignition, FUXA y Node-RED también mantienen una conexión TCP persistente contra Modbus: es una decisión del cliente, no del protocolo); **Statistics → I/O Graph** mostró dos fases claras: un pico inicial (handshake: Hello, OpenSecureChannel, CreateSession...) y un patrón ondulado estable después (el sondeo periódico de 1 s) — la "línea base" contra la que se compararía cualquier anomalía en una red real.

**Práctica 4d**: `nmap -sT` sobre `172.28.0.0/24` identificó los 9 servicios correctamente por nombre DNS y puerto. Dos hallazgos reales:
1. **Node-RED aparece "sin puertos abiertos"** — no porque esté caído, sino porque la lista de puertos de la guía (`502,5020,102,4840,50000,8080,1881,8088,1883`) **nunca incluyó el 1880** real de Node-RED.
2. El host `172.28.0.1` con casi todos los puertos "abiertos" no es un contenedor — es la **puerta de enlace del bridge de Docker**, un artefacto del mecanismo NAT que usa Docker para publicar puertos al host.

Los scripts NSE (`modbus-discover` contra `openplc`) devolvieron `ILLEGAL FUNCTION`: el servidor Modbus interno de OpenPLC solo implementa las 8 funciones básicas del curso, no la función de diagnóstico 17 (Report Server ID) que usa el script para identificar fabricante/modelo — a diferencia de un PLC real de marca, que normalmente sí la soporta (y por eso revela su identidad a cualquier escaneo).

## Bloque 5 — Honeypot Conpot

**Práctica 5**: `nmap --script modbus-discover,s7-info` contra Conpot en sus puertos **internos reales** (5020 Modbus, 10201 S7comm — no los estándar 502/102 que sugiere la guía, mismo ajuste de puerto que en el resto del taller) encontró los puertos abiertos pero los scripts no imprimieron resultado — el log de Conpot reveló por qué: `Connection reset by peer`, la conexión de `nmap` se cortó a medio protocolo. El log igual registró la sesión completa (IP origen, hora, tipo de error) — la lección: **aunque el atacante no saque nada útil, el defensor ya tiene una huella**.

**Práctica 6**: "ataque" real con un script Python (`pymodbus` instalado nativo en WSL con `pip3 install pymodbus --break-system-packages`, corriendo **fuera** de la red de contenedores, como pide la guía) contra el puerto publicado al host (`127.0.0.1:10502`). Resultado: `ExceptionResponse(function_code=134, exception_code=2)` — exactamente `128+6` (excepción sobre la función 06) y "dirección de datos ilegal". Correlacionado byte a byte con el log de Conpot (`request: 0001000000060106000004d2`, desglosado campo por campo contra la teoría del MBAP del Bloque 1 — el valor `04d2` hex = 1234 decimal, el mismo que se mandó).

**Hallazgo que conecta con la Práctica 4d**: el origen registrado en el log de Conpot es `172.28.0.1` (la puerta de enlace del bridge), no la IP real del script — mismo mecanismo de NAT que ya se había visto como "host fantasma" en el escaneo de `nmap`, ahora entendido en contexto: cualquier conexión que entra desde fuera de la red de contenedores (el host) hacia un puerto publicado aparece, del lado del contenedor, como si viniera de esa puerta de enlace.

## Bloque Extra — FUXA y Node-RED con MQTT

Hecho en una sesión aparte (01-oct-2026), tras un reinicio del equipo a mitad de camino — los 9 servicios de `ot-lab` se recuperaron solos salvo `modbus-sim` y `mosquitto` (quedaron `Exited`, recuperados con `docker compose -f docker-compose.windows.yml up -d`); el resto de la configuración (FUXA, Node-RED) sobrevivió intacta porque vive en volúmenes Docker.

**FUXA** (`localhost:1881`, SCADA open-source alternativo a Ignition): conexión ModbusTCP añadida vía Settings → Connections, tag `Nivel` enlazado a un componente Circular Gauge (insertado con doble clic porque el arrastre no respondía), probado en la vista `/lab` en vivo leyendo `72` directo del simulador.

**Node-RED** (`localhost:1880`, pasarela/orquestación): paquetes `node-red-contrib-modbus` y `node-red-contrib-opcua` instalados vía Manage palette. Construida la cadena completa **Modbus/OPC UA → Node-RED → MQTT → suscriptor**, documentada en detalle (incluido el hallazgo real sobre el nodo `OpcUa-Client` y sus 3 salidas sin conectar) en [[../conceptos/mqtt-publicar-suscribir]].

Por la fricción del editor visual de Node-RED (nombres de nodo duplicados, confusión de tipo de campo `payload` vs. `topic`, una pérdida accidental de un nodo), la parte final (duplicar lecturas para Temperatura/Valvula, nodo `function` de consolidación, nodos `mqtt out`/`mqtt in`) se completó con Claude operando el navegador directamente — a pedido explícito del usuario tras varios intentos fallidos a mano — vía la API HTTP de administración de Node-RED (`POST /flows`), con verificación final por un suscriptor MQTT externo (`mosquitto_sub` contra el contenedor `mosquitto`, fuera del propio flujo) que confirmó el JSON `{"nivel":..., "temperatura":..., "valvula":...}` llegando real al tópico `ot/nodered/tanque1`.

**Entregable extra: MQTT en claro (02-oct-2026).** Capturados 25 s del puerto 1883 en el espacio de red de `mosquitto`: `PUBLISH` con cabecera `0x30` (QoS 0, sin retención) hacia `ot/nodered/tanque1` y el JSON del tanque legible tal cual en el volcado hexadecimal (`{"temperatura":18.19…,"valvula":false,"nivel":70.86…}`); 18 `PUBLISH` en total (9 de Node-RED al bróker y 9 devueltos a su propio suscriptor). La guía propone el tópico `ot/nodered/nivel`; aquí se publicó el objeto consolidado, de ahí la diferencia. Cierra el argumento de seguridad: el 1883 va sin TLS y el bróker aceptó a Node-RED sin credenciales.

**Incidente: la cadena MQTT se perdió y se restauró.** Al reactivar "Lectura Tanque" en la mañana del 02-oct, el editor de Node-RED del navegador tenía una copia anterior a los cambios hechos por la API y, al desplegar, sobrescribió la función de consolidación, el bróker, `mqtt out/in` y las lecturas de Temperatura y Valvula. Se detectó al ver que la captura de MQTT salía vacía; se listaron los tipos de nodo con `GET /flows`, se reaplicó la cadena sobre el flujo actual y se verificó la reconexión al bróker. Lección: recargar el editor antes de tocar un flujo que se haya modificado por otra vía.

### Comparativa de frecuencia de sondeo (02-oct-2026)

Captura de 60 s (`netshoot` pegado a la red de `modbus-sim`, `tshark`) con los tres clientes sondeando a la vez, analizada con `tshark` y con el Wireshark de Windows (`Decode As… TCP 5020 → Modbus/TCP`, filtro `mbtcp`, I/O Graphs):

| Cliente | Peticiones/60 s | Periodo | Unit ID |
|---|---|---|---|
| Ignition (172.28.0.50) | 60 | 1.00 s | 0 |
| FUXA (172.28.0.51) | 21 | 3.00 s | 1 |
| Node-RED (172.28.0.52) | 6 | 10.00 s | 1 |
| OpenPLC (172.28.0.10) | 0 | — (sigue en "Stop PLC") | — |

Hallazgos:
- **El periodo es configuración del cliente, no del protocolo**: tres herramientas distintas contra el mismo esclavo y la misma función (FC 3) generan 1, 1/3 y 1/10 lecturas por segundo. Con mínimo = máximo = media al centésimo, no hay variación visible: son temporizadores de reloj.
- **Patrón compuesto de 30 s**: en el I/O Graph los tres relojes se superponen y el tráfico total se repite cada 30 s (mínimo común múltiplo de 1, 3 y 10). En los segundos 9 y 39 coinciden los tres y el gráfico marca el máximo (6 paquetes Modbus por segundo). Es la "línea base" de este banco: cualquier lectura fuera de ese ritmo sería un cliente nuevo o una anomalía.
- **Conexión persistente**: 0 `SYN` en 60 s y 3 conversaciones TCP en total, una por cliente. Matiza lo observado en la Práctica 4c.
- **Unit ID distinto por cliente**: Ignition usa 0 y FUXA 1, y `modbus-sim` responde igual a ambos — confirmación real de que un servidor Modbus TCP puro no filtra por Unit ID.
- **Transaction ID como huella**: cada cliente lleva su propio contador (Ignition ~10 118, FUXA ~41 al inicio de la captura); como cuenta peticiones de esa conexión, delata cuánto lleva conectado cada uno.
- **OpenPLC ausente**: por seguir detenido desde el Bloque 1, no aparece; su sondeo de 100 ms (Práctica 4a) generaría ~600 peticiones por minuto, 10 veces el de Ignition.

Dos incidentes de proceso: `tshark` no puede escribir en una carpeta montada tras soltar privilegios (se capturó en `/tmp` y se copió con `cp`), y la tabla de la ventana I/O Graphs de Wireshark resultó incómoda de editar (la ventana se cerró varias veces al intentar separar las tres series), por lo que la gráfica por cliente se generó con Python/matplotlib a partir de los mismos tiempos. Evidencia en `Taller_2_entrega/` (`COMPARATIVA_sondeo_resultado.md`, `capturas/sondeo_modbus_3_clientes.pcap` y `_grafica.png`).

## Script de línea de comandos para leer o escribir un registro (07-oct-2026)

[`Taller_2_entrega/evidencias/modbus_reg.py`](<../../M8_Informatica Industrial/Taller_2_entrega/evidencias/modbus_reg.py>) automatiza desde la terminal lo que en la Práctica 1a se hacía a mano en una consola de `pymodbus`: `python3 modbus_reg.py leer --dir 0 --cantidad 3` o `escribir --dir 1 --valor 999`, con `--tipo holding|input|coil|discrete`, `--host`, `--puerto` y `--unidad`. Valida antes de enviar (registro 0–65535, bobina 0/1, no escribir en tablas de solo lectura), relee tras escribir y devuelve código de salida 0/1/2. Compatible con `pymodbus` ≥ 3.10 (`device_id`) y anteriores (`slave`). Probado con un servidor de prueba (3.11.4) y contra `modbus-sim` real (3.15.0, lectura y escritura).

**Hallazgos del uso real:**
- **El estado de partida no era `[25, 72, 0]`.** `modbus/server.json` conserva la configuración del «reto de palabras» (`holdingRegister` `"1":260,"2":500,"3":800,"4":40,"5":0`), así que la lectura desde el offset 0 da `[260, 500, 800]` (el desfase de uno de siempre: claves desde 1, lectura desde 0). La instrucción de «restaurar» con `72` era errónea: el valor original de HR1 es **500** (el cambio vive solo en la memoria del simulador; el archivo no se tocó).
- **Captura de una lectura del script** (9 s, `netshoot` en el espacio de red de `modbus-sim`): 10 paquetes en 0,86 ms desde `172.28.0.1` (la puerta de enlace del bridge, el mismo NAT de `nmap` y Conpot). Petición `0001 0000 0006 01 03 0000 0003` y respuesta `0001 0000 0009 01 03 06 0104 01f4 0320`. A diferencia de Ignition, FUXA y Node-RED, que mantienen su conexión, el script abre y cierra una TCP por ejecución (SYN … FIN) y su Transaction ID empieza en 1 (el de Ignition iba por ~1145). Quedó **sin capturar** la escritura; la predicción es FC 06 `0001 0000 0006 01 06 0001 01f4` con eco como respuesta.
- `modbus-sim` aceptó escribir 999 en una consigna de humedad (99,9 %): el script solo valida el rango del tipo, y el protocolo no valida más.

## Entregable

Evidencia completa (scripts, salidas de comandos, capturas de pantalla, archivos `.pcap`) guardada en [`M8_Informatica Industrial/Taller_2_entrega/`](<../../M8_Informatica Industrial/Taller_2_entrega/>), junto con el informe de la entrega, `Informe_Taller5_OT-Lab.docx` (8 páginas: los 5 bloques, el extra, tabla de problemas y conclusiones). El informe declara qué tramos ejecutó Claude directamente (final de Node-RED y gráfica por cliente) en vez de a mano. Versión para entregar en **formato IEEE** (`IEEEtran`, dos columnas, 4 páginas, en español): `Informe_Taller5_OT-Lab_IEEE.pdf`, con su fuente LaTeX en `Taller_2_entrega/informe_ieee/`. **Entregado en el aula virtual el 14-oct-2026** (según el usuario; el límite era ese día a las 21:02). Antes de subirlo se comprobó que cubre los entregables de la guía de 70 láminas, pero no la versión web de 80 láminas, más nueva. La continuación OPC UA está en [[taller-3-opcua-ot-lab]]. **Versión sencilla (21-oct-2026):** a pedido del usuario se reescribió el informe con lenguaje más llano y sin mencionar a Claude (`Taller_2_entrega/Informe_Taller5_OT-Lab_IEEE.pdf` y `informe_ieee/Informe_Taller5_IEEE.pdf`, 4 páginas, mismas tablas, cifras y figuras). La versión realmente entregada, que declaraba el uso de Claude como guía, se conserva en `informe_ieee/version_entregada/`. El plazo de la web ya había cerrado (la tarjeta no ofrece «Reemplazar informe»), así que esa versión nueva no se puede subir por ahí.

## Conexión con IA + automatización / tesis

Los mismos patrones de este taller — captura y comparación cifrado/claro, correlación de logs de un honeypot, inventario de red con `nmap` — son exactamente el tipo de datos heterogéneos (tráfico de red, logs de eventos, telemetría de protocolos industriales) que [[../tesis/protocolo|SynchroCity]] necesita fusionar para su sombra digital. La lección de "un solo maestro compitiendo con otro por el mismo esclavo" (Bloque 1) es además un caso concreto y ya vivido de un problema de consistencia entre fuentes de datos heterogéneas — relevante para el diseño de la capa de fusión bayesiana de la tesis.

## Fuentes

- [`M8_Informatica Industrial/Taller2_Practicas_guiadas_otlab_INI.pdf`](<../../M8_Informatica Industrial/Taller2_Practicas_guiadas_otlab_INI.pdf>) (70 diapositivas; título interno "Taller 5")
- Sesión con Claude del 30-sep-2026 (Bloques 1-5, recorrido completo, hecho por el usuario mismo con guía paso a paso)
- Sesión con Claude del 01-oct-2026 (Bloque Extra, FUXA + Node-RED + MQTT)
- Sesión con Claude del 02-oct-2026 (comparativa de frecuencia de sondeo, captura y análisis)

## Ver también

[[contenedores-docker]], [[entorno-ot-lab-docker]], [[banco-de-control-ot-lab]], [[taller-1-docker]], [[pablo-barbecho]], [[../conceptos/protocolos-modbus-opcua-practica]], [[../conceptos/seguridad-en-redes-ot]], [[../conceptos/mqtt-publicar-suscribir]]
