---
tipo: entidad
modulo: [M8]
tags: [docker, compose, ot-lab, taller, entregable]
fecha_creacion: 2026-09-23
fecha_actualizacion: 2026-10-07
fuentes: 3
estado: activo
---

# Taller 1 — Gestión y despliegue de contenedores Docker (M8)

Primer taller de [M8](../modulos/m8-informatica-industrial.md) ([[pablo-barbecho]]). Dos sesiones de 60 min (jueves 17 y lunes 21 de septiembre de 2026), en parejas. Lleva de una imagen propia al laboratorio `ot-lab` completo ([[banco-de-control-ot-lab]]). La teoría que usa está en [[contenedores-docker]].

**`Taller4_otlab_puesta_en_marcha_INI.pdf`** (36 diapositivas) es una guía del docente distinta pero sobre el **mismo cap. 4** (mismo laboratorio, mismos 9 servicios): más detallada, pensada para explicar paso a paso a alguien nuevo, y con una comprobación que el Taller 1 no tenía formalmente (comprobación 5, Ignition). Se trata como la misma fuente ampliada, no como un taller aparte.

## Estructura (4 bloques, 35 diapositivas)

| Bloque | Contenido | Práctica |
|---|---|---|
| A — Conceptos | VM vs. contenedor; cliente/daemon/registro; imagen y capas; Docker Hub; CLI; Dockerfile | Construir `ubuntu_ot:v1` y publicarla |
| B — Datos y red | Volúmenes (nombrado, bind mount, tmpfs); redes bridge con DNS; publicar puertos | **Ejercicio 1**: 5 Ubuntu en `red_ot` que se hacen ping por nombre, con retos A/B |
| C — Compose | YAML (anclas `&nodo`/`*nodo`), ciclo de vida de `docker compose`, logs | **Ejercicio 2**: el Ej. 1 en un `compose.yaml` · **Ejercicio 3**: `bitacora.sh` que genera `T1_evidencias.tgz` |
| D — ot-lab | Cap. 4 de la guía: requisitos, plataforma, instalación, 9 servicios, 4 comprobaciones, fallos típicos | Levantar ot-lab y verificarlo |

## Entregable (aula virtual)

1. Enlace a la imagen `USUARIO/ubuntu_ot:v1` en Docker Hub.
2. Dockerfile y `compose.yaml` del Ejercicio 2.
3. `T1_evidencias.tgz` del Ejercicio 3.
4. Captura de `docker compose ps` con los 9 servicios en *Up*.
5. Captura de las 4 comprobaciones y del ingreso a Ignition (`admin / lab1234!`, elegir *start from scratch*).

## Los 9 servicios de ot-lab

Red bridge `172.28.0.0/24`, IP fija por servicio:

| Servicio | Imagen | IP | Puerto host |
|---|---|---|---|
| openplc | tuttas/openplc_v3 (solo amd64) | .10 | 8080, 502 |
| opc-plc | mcr.microsoft.com/iotedge/opc-plc | .20 | 50000 (**4850** en este equipo) |
| opcua-py | build `./opcua` (asyncua; `Tanque1.Nivel/Temperatura/Valvula`) | .21 | 4840 |
| modbus-sim | oitc/modbus-server | .30 | 5020 |
| ignition | inductiveautomation/ignition (volumen `ignition-data`) | .50 | 8088 |
| fuxa | frangoteam/fuxa | .51 | 1881 |
| node-red | nodered/node-red | .52 | 1880 |
| mosquitto | eclipse-mosquitto:2 | .60 | 1883 |
| conpot | honeynet/conpot (solo amd64), honeypot que simula un S7-200 | .90 | 10502/10102/10080/10161 (ver arreglo) |

Las comprobaciones: (1) los 9 en *Up*, con ignition y node-red *healthy*; (2) Modbus devuelve `[25, 72, 0]`; (3) OPC UA da `Tanque1.Nivel` entre 20 y 80; (4) Conpot sirve la web "Siemens, SIMATIC, S7-200"; (5, según `Taller4_otlab_puesta_en_marcha_INI.pdf`) entrar a Ignition (`localhost:8088`, `admin/lab1234!`, rechazar Quick Start) y ver el contador de **Trial Mode** (2 h, con módulos completos; al llegar a 0 se detienen los módulos —no el Gateway— y "Reset Trial" los devuelve sin límite de veces).

Fallos típicos que documenta la guía: `exec format error` en imágenes solo amd64 (Mac ARM); `conpot` no está en PATH (usar la ruta completa y `-f`); `modbus-sim KeyError: 'logging'` porque la imagen `latest` cambió de esquema (**fijar versiones**); bind mount vacío sobre `/data` de Ignition (usar un volumen con nombre). Particularidades de Windows: clonar dentro de WSL, `mosquitto.conf` con fin de línea LF y el puerto 50000 reservado.

## Resultado propio (23-sep-2026)

Hecho en `~/taller1-compose` (WSL) y copiado a [`M8_Informatica Industrial/Taller1_entrega/`](<../../M8_Informatica Industrial/Taller1_entrega/>):

- **Imagen** `ubuntu_ot:v1`: 120 MB en disco (30.4 MB de contenido), capas `ubuntu:24.04` (87.6 MB) + `RUN apt-get` (2.45 MB) + `WORKDIR` + `CMD`. **Publicada (23-sep)** como [`chino111160/ubuntu_ot:v1`](https://hub.docker.com/r/chino111160/ubuntu_ot) (repo público, digest `sha256:1dbe389e…`); verificada borrando la copia local y bajándola de Hub.
- **Ejercicio 1**: ub1–ub5 en `172.18.0.2–.6`, `ping ub5` con 0 % de pérdida (por nombre y por IP). **Reto A**: al sacar ub5 de la red, el ping por nombre falla con `No address associated with hostname`; el DNS interno ya no tiene el nombre. **Reto B**: `ubX` en la bridge por defecto (`172.17.0.2`) no se resuelve por nombre, y por IP da **100 % de pérdida**; las redes bridge distintas están aisladas entre sí, no solo sin DNS.
- **Ejercicio 2/3**: `bitacora.sh` genera 00–08 + `99_sesion.log`; `T1_evidencias.tgz` pesa 7.4 KB.
  - **Hallazgo**: con `command: sleep infinity`, tal cual la diapositiva, `07_compose.log` queda **vacío**, porque `sleep` no escribe nada en stdout y `docker compose logs` solo ve stdout/stderr (la lección de la diapositiva 20). Se cambió el comando a `bash -c 'echo "nodo $(hostname) listo en red_ot"; exec sleep infinity'` para que el log tenga marcas de tiempo, como pide la diapositiva 22.
- **Diferencia con Docker 29**: `docker inspect -f '{{.NetworkSettings.IPAddress}}'` ya no existe para contenedores en la bridge por defecto; hay que usar `.NetworkSettings.Networks.bridge.IPAddress`.
- **ot-lab**: 9/9 en *Up* y 4/4 comprobaciones superadas, además del pub/sub MQTT y las webs con HTTP 200. Ver [[entorno-ot-lab-docker]] para los 3 arreglos del compose.
- **Ingreso a Ignition** (quinta comprobación): automatizado con Playwright desde un contenedor en la red `ot-lab_ot-lab`. El login de Ignition 8.3 tiene dos pasos (usuario → *Continue* → contraseña). Entró como `admin` a un gateway vacío. **En 8.3.9 no apareció el diálogo de *Quick Start***, así que no hubo que rechazarlo: el gateway ya está "from scratch".
- **Capturas**: `Taller1_entrega/capturas/` tiene capturas reales de ventanas de Windows Terminal (`docker compose ps` y `./verificar.sh`) y la del gateway de Ignition con la sesión iniciada.

## Recorrido explicado del cap. 4 con `Taller4_otlab_puesta_en_marcha_INI.pdf` (23-sep-2026)

El usuario pidió recorrer este PDF "paso a paso, muy detallado", explícitamente como alguien nuevo en el tema — sobre el laboratorio que ya estaba en marcha desde la sesión anterior (9/9 contenedores llevaban 5-10 h `Up`). En vez de reinstalar, se usó el PDF para reverificar y explicar en vivo cada comprobación:

- **Comprobación 1** (`docker compose ps`): 9/9 `Up`, `ignition` y `node-red` con `(healthy)`; se aprovechó para explicar qué es un healthcheck.
- **Comprobación 2** (Modbus): `[25, 72, 0]` de nuevo. Se explicó con calma el desfase de uno entre `server.json` (claves `"0","1","2"` = `1234,25,72`) y lo que realmente devuelve el offset 0 (`25`, es decir la clave `"1"`) — la misma trampa histórica del prefijo `4xxxx` (offset 1-based) frente a las librerías modernas (offset 0-based).
- **Comprobación 3** (OPC UA): `Tanque1.Nivel = 75.81` (dentro de 20-80). Se explicó la diferencia conceptual con Modbus: OPC UA navega por nombre (`Objects → Tanque1 → Nivel`) con tipo de dato, Modbus son casillas numeradas sin contexto.
- **Comprobación 4** (Conpot honeypot): **hallazgo real** — el archivo `docker-compose.windows.yml` ya tenía el mapeo correcto de la guía (`"18800:8800"`, con comentario explicando el bloqueo `ERR_UNSAFE_PORT` de Chrome en el 10080), pero el contenedor *corriendo* seguía con el mapeo viejo (`10080:8800`) de antes de esa corrección — nunca se había recreado tras editar el archivo. Se corrigió con `docker compose -f docker-compose.windows.yml up -d --force-recreate conpot` (sin tocar los otros 8 servicios) y se reverificó: la web falsa "Siemens, SIMATIC, S7-200" responde y ahora sí es visible en `localhost:18800` desde Chrome. Ver [[entorno-ot-lab-docker]] para el detalle técnico del fix.
- **Comprobación 5** (Ignition, nueva en este PDF): **confirmada por el usuario** — entró a `localhost:8088` con `admin/lab1234!` sin problema.

**Las 5 comprobaciones de la lámina 27 quedan superadas.**

Lección de proceso para el propio wiki: **un archivo `docker-compose*.yml` corregido no basta** — si el servicio ya estaba corriendo con la versión vieja, hay que recrearlo explícitamente (`--force-recreate <servicio>`) para que tome el cambio. Vale la pena revisarlo la próxima vez que se edite cualquier mapeo de puertos de ot-lab.

## Capítulo 5 — prácticas explicadas paso a paso (24-sep-2026)

Continuación natural del recorrido anterior: el propio cierre del PDF (lámina 36) anuncia el capítulo 5 como "prácticas de Modbus TCP, OPC UA, SCADA, captura de tráfico y honeypot" — el usuario pidió explorarlas todas, ya, sobre el laboratorio en marcha, explicado paso a paso por ser nuevo en el tema. Detalle técnico de protocolos en [[../conceptos/protocolos-modbus-opcua-practica]]; de seguridad en [[../conceptos/seguridad-en-redes-ot]]. Resumen operativo:

**1. Modbus/OPC UA a fondo**: lectura y escritura reales (`Tanque1.Valvula` aceptada, `Tanque1.Nivel` rechazada con `BadUserAccessDenied`; un `write_register` a mano sobre `modbus-sim` aceptado sin ninguna verificación — la lección central de por qué Modbus necesita seguridad externa). Petición Modbus armada a mano en bytes crudos (sin librería) desde un socket TCP en PowerShell.

**2. SCADA con Ignition — primera pantalla construida de punta a punta**: se instaló el Designer (vía `designer://` + Ignition Designer Launcher, que no venía instalado), se creó el proyecto `TanqueLab`, una conexión OPC UA nueva (`opcua-py-lab`, autodescubierta correctamente por el asistente con seguridad None/None), un tag `Nivel` y una `Numeric Label` en una ventana `TanqueView` mostrando el valor en vivo. Dos errores reales resueltos en el camino: el tag quedó en `Error_Configuration` la primera vez por no completar la navegación al nodo OPC (faltaba seleccionar y confirmar en el árbol, no solo abrirlo); y un intento de arrastrar el tag falló por tener 2 tags seleccionados a la vez con tipos de dato distintos (`Alarm Metrics` + `Nivel`). Se guió únicamente con capturas de pantalla del usuario, sin acceso directo a esa aplicación de escritorio.

**3. Wireshark**: instalado en Windows vía `winget` (Wireshark 4.6.8), pero **el instalador silencioso se saltó Npcap** (el driver de captura) — hubo que descargarlo aparte de `npcap.com` e instalarlo a mano (el intento de automatizarlo con `Start-Process -Verb RunAs` no funcionó, el UAC no se puede automatizar a ciegas). **Hallazgo de red real**: el tráfico a `localhost` en WSL2 no pasa por ninguna tarjeta de red capturable (ni siquiera por la interfaz de loopback especial de Npcap sin reiniciar el equipo) — Windows lo reenvía por un mecanismo interno invisible a nivel de paquete. Se resolvió capturando **dentro** de la red Docker con un contenedor `nicolaka/netshoot` + `tcpdump`, con dos intentos fallidos antes de dar con la técnica correcta: hace falta compartir la red de uno de los dos extremos de la conversación (`--network container:modbus-sim`), no solo estar en la misma red bridge — un capturador con su propia interfaz en la misma red bridge **no ve tráfico entre otros dos contenedores**. El `.pcap` resultante se abrió en el Wireshark recién instalado; con "Decode As → MBTCP" (necesario porque el puerto 5020 no es el 502 estándar) se vieron los 10 paquetes de la conversación completa (handshake TCP, petición/respuesta Modbus, cierre) ya decodificados con nombre.

**4. Seguridad con Conpot**: `nmap -sV` desde un contenedor de la propia red `ot-lab` (usando los puertos **internos** de Conpot — 5020/8800/10201 — no los publicados al host, primer error real del ejercicio) encontró los puertos pero no identificó el servicio con certeza. El escaneo dejó conexiones Modbus/S7comm a medio terminar que **colgaron por completo el servicio HTTP** de Conpot (arquitectura de un solo hilo cooperativo) — recuperado con `docker compose restart conpot`, sin afectar los otros 8 servicios. El log de Conpot quedó como evidencia clara de la firma de un escaneo automatizado (HTTP/1.0 sin ningún header, frente al `curl` legítimo con `User-Agent` y HTTP/1.1).

## Informe IEEE (7-oct-2026)

La web del curso (`pbarbecho.com/docencia/informatica-industrial/`) ofrece, en la tarjeta de cada taller, un recuadro «Informe» con un PDF de máximo 15 MB. Se redactó el del Taller 1 en formato IEEE a dos columnas (`IEEEtran`, español, 3 páginas): `Taller1_entrega/Informe_Taller1_OT-Lab_IEEE.pdf`, con fuente LaTeX y figuras en `Taller1_entrega/informe_ieee/`. Cubre los cuatro bloques con las evidencias ya guardadas (Dockerfile y capas de la imagen, ping por nombre y por IP, retos A y B, `compose.yaml`, el hallazgo de `sleep` y el registro vacío, las 5 comprobaciones de ot-lab) y los dos defectos del repositorio comunicados al profesor. Todas las cifras se contrastaron con los archivos de `evidencias/`; se precisó el consumo mínimo de memoria de un nodo (772 KiB = 0,75 MiB) y que el contador de Trial Mode de 1:11:49 sale de la captura de Ignition. Las 4 referencias (Merkel, documentación de Docker, el repositorio de ot-lab y la especificación Modbus) están hechas de memoria y deben verificarse. **Versión sencilla (21-oct-2026):** a pedido del usuario se reescribió con lenguaje más llano y sin mencionar al docente (se quitaron su nombre del encabezado y la frase sobre comunicarle los defectos; la referencia al repositorio queda sin autor, aunque la dirección web conserva el usuario de GitHub). Mismo contenido, cifras y figuras, 3 páginas. La versión entregada el 12-oct se conserva en `Taller1_entrega/informe_ieee/version_entregada/`. La tarjeta del Taller 1 no tiene fecha límite y ofrece «Reemplazar informe», de modo que esta versión sí se puede subir.

## Conexión con IA + automatización / tesis

Compose como **descripción declarativa y versionada de una planta** es el mismo patrón que necesita [[../tesis/protocolo|SynchroCity]] para un entorno reproducible (SUMO/TraCI + broker + servicio de fusión + dashboard) en el OE6 ("repositorio reproducible"). Además, ot-lab ya trae Mosquitto + Node-RED, que sirven directamente como bus de telemetría y orquestador para prototipar la ingesta de datos heterogéneos de la sombra digital.

## Fuentes

- [`M8_Informatica Industrial/Taller1_Docker_otlab_INI.pdf`](<../../M8_Informatica Industrial/Taller1_Docker_otlab_INI.pdf>) (35 diapositivas; se extrajo el texto)
- `M8_Informatica Industrial/taller 1 Gestion de contenedores de docker.pdf`: mismo documento (mismo título interno y número de páginas), pero sin capa de texto; no se leyó aparte
- [`M8_Informatica Industrial/Taller4_otlab_puesta_en_marcha_INI.pdf`](<../../M8_Informatica Industrial/Taller4_otlab_puesta_en_marcha_INI.pdf>) (36 diapositivas; guía del docente ampliada del mismo cap. 4, con la comprobación 5 de Ignition)
- Sesión con Claude del 24-sep-2026 (prácticas de capítulo 5: Modbus/OPC UA, SCADA en Ignition, Wireshark, seguridad con Conpot)
- Repositorio: https://github.com/Pbarbecho/ot-lab

## Ver también

[[contenedores-docker]], [[entorno-ot-lab-docker]], [[banco-de-control-ot-lab]], [[pablo-barbecho]], [[../conceptos/protocolos-modbus-opcua-practica]], [[../conceptos/seguridad-en-redes-ot]], [[../conceptos/sumo-traci]]
