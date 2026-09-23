---
tipo: entidad
modulo: [M8]
tags: [docker, compose, ot-lab, taller, entregable]
fecha_creacion: 2026-09-23
fecha_actualizacion: 2026-09-23
fuentes: 1
estado: activo
---

# Taller 1 — Gestión y despliegue de contenedores Docker (M8)

Primer taller de [M8](../modulos/m8-informatica-industrial.md) ([[pablo-barbecho]]). Dos sesiones de 60 min (jueves 17 y lunes 21 de septiembre de 2026), en parejas. Lleva de una imagen propia al laboratorio `ot-lab` completo ([[banco-de-control-ot-lab]]). La teoría que usa está en [[contenedores-docker]].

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

Las 4 comprobaciones: (1) los 9 en *Up*, con ignition y node-red *healthy*; (2) Modbus devuelve `[25, 72, 0]`; (3) OPC UA da `Tanque1.Nivel` entre 20 y 80; (4) Conpot sirve la web "Siemens, SIMATIC, S7-200".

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

## Conexión con IA + automatización / tesis

Compose como **descripción declarativa y versionada de una planta** es el mismo patrón que necesita [[../tesis/protocolo|SynchroCity]] para un entorno reproducible (SUMO/TraCI + broker + servicio de fusión + dashboard) en el OE6 ("repositorio reproducible"). Además, ot-lab ya trae Mosquitto + Node-RED, que sirven directamente como bus de telemetría y orquestador para prototipar la ingesta de datos heterogéneos de la sombra digital.

## Fuentes

- [`M8_Informatica Industrial/Taller1_Docker_otlab_INI.pdf`](<../../M8_Informatica Industrial/Taller1_Docker_otlab_INI.pdf>) (35 diapositivas; se extrajo el texto)
- `M8_Informatica Industrial/taller 1 Gestion de contenedores de docker.pdf`: mismo documento (mismo título interno y número de páginas), pero sin capa de texto; no se leyó aparte
- Repositorio: https://github.com/Pbarbecho/ot-lab

## Ver también

[[contenedores-docker]], [[entorno-ot-lab-docker]], [[banco-de-control-ot-lab]], [[pablo-barbecho]]
