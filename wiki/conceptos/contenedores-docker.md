---
tipo: concepto
modulo: [M8]
tags: [docker, contenedores, compose, redes, infraestructura]
fecha_creacion: 2026-09-23
fecha_actualizacion: 2026-09-23
fuentes: 1
estado: activo
---

# Contenedores Docker

Un contenedor virtualiza **solo el espacio de usuario**: comparte el kernel del anfitrión y se aísla con *namespaces* y *cgroups*. Una máquina virtual, en cambio, virtualiza el hardware completo con su propio SO invitado. En números del [[taller-1-docker]], un contenedor arranca en menos de 1 s y ocupa de 5 MB a 1 GB; una VM tarda 1-3 min y ocupa 2-20 GB. Las 9 imágenes de ot-lab suman ~3 GB, frente a ~60 GB que ocuparían 9 VMs equivalentes.

## Piezas

- **Cliente / daemon / registro.** `docker` (la CLI) solo envía peticiones REST a `dockerd`, que construye imágenes, arranca contenedores y administra redes y volúmenes. Las imágenes se bajan de un registro (Docker Hub). En Windows, el daemon vive dentro de WSL 2 (Docker Desktop). Si el daemon no corre, ningún comando funciona.
- **Imagen vs. contenedor.** La imagen es una plantilla de solo lectura hecha de capas; cada instrucción del Dockerfile genera una capa. El contenedor es una instancia con una capa escribible propia, que desaparece con `docker rm`. De una imagen salen muchos contenedores que comparten las capas en disco.
- **Dockerfile.** `FROM`, `RUN`, `COPY`, `WORKDIR`, `ENV`, `EXPOSE`, `CMD`/`ENTRYPOINT`. Por la caché de capas conviene poner primero lo que casi no cambia (`apt-get`) y al final el código propio.
- **Un contenedor vive mientras vive su PID 1.** Por eso `ubuntu` sin comando muere al instante y se usa `sleep infinity` o `-dit`.

## Datos

| Forma | Uso |
|---|---|
| Volumen con nombre (`-v datos:/ruta`) | Datos que administra Docker: bases de datos, flujos de Node-RED, gateway de Ignition. Sobrevive a `rm` y a `compose down`; **no** sobrevive a `down -v` |
| Bind mount (`-v ./dir:/ruta`) | Archivos que se editan desde el host (`mosquitto.conf`, `server.json`). En Windows sobre NTFS es lento y no conserva UIDs |
| tmpfs | Datos temporales que no deben tocar el disco |

Un bind mount **vacío** oculta lo que la imagen trae en esa ruta (el caso de Ignition). Un volumen con nombre, en cambio, se inicializa con ese contenido en el primer arranque.

## Red

- En la **bridge por defecto** (`172.17.0.0/16`) los contenedores no tienen DNS entre sí.
- En una **bridge propia** el nombre del contenedor resuelve a su IP (DNS interno en `127.0.0.11`). Dentro de la red se usan los nombres (`mosquitto`, `http://node-red:1880`), porque las IPs cambian en cada arranque.
- **Redes distintas están aisladas** incluso por IP: verificado en el Reto B, con 100 % de pérdida.
- `-p HOST:CONT` publica un puerto al anfitrión. Si sale *port is already allocated*, se cambia solo el lado izquierdo.
- Compose nombra la red `<proyecto>_<red>` salvo que se fije `name:`. Por eso la red de ot-lab se llama `ot-lab_ot-lab`.

## Compose

Es una descripción **declarativa y versionable** del estado final: servicios, redes y volúmenes en un YAML. Las anclas `&nodo`/`*nodo` evitan repetir bloques y `docker compose config` valida el archivo antes de levantar. Ciclo de vida: `up -d` → `stop`/`start` (conserva todo) → `down` (borra contenedores y red) → `down -v` (también borra los volúmenes, sin vuelta atrás).

**Logs**: Docker solo captura el stdout/stderr del PID 1. Lo que el proceso escribe en un archivo no aparece en `docker logs`.

**Lección de mantenimiento**: fijar las versiones de las imágenes (`oitc/modbus-server:1.4.0`, no `latest`), porque un `compose pull` rompió modbus-sim de un semestre a otro. Antes de sobrescribir `command`, conviene revisar con `docker inspect <img> --format '{{.Config.Entrypoint}} {{.Config.Cmd}}'` qué ejecuta la imagen.

## Conexión con IA + automatización

- **Reproducibilidad**: un compose versionado en git garantiza que 13 laptops (o un revisor de la tesis) levanten exactamente el mismo entorno. Es la base del "repositorio reproducible" del OE6 de [[../tesis/protocolo|SynchroCity]].
- **Planta virtual para entrenar y probar**: ot-lab reproduce los niveles 0-2 de la [[piramide-cim-y-modelo-purdue|pirámide CIM]] en contenedores (PLC, OPC UA, SCADA, MQTT). Es el sustrato natural para probar un agente de IA o un pipeline de datos industriales sin hardware.
- **Despliegue en el edge**: el mismo modelo de imagen permite llevar un servicio de inferencia a un gateway industrial ([[industria-4-0]], arquitectura IIoT de 4 eslabones).

## Ver también

[[taller-1-docker]], [[entorno-ot-lab-docker]], [[banco-de-control-ot-lab]], [[redes-de-control-vs-redes-de-datos]]
