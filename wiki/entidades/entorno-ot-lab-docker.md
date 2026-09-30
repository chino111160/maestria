---
tipo: entidad
modulo: [M8]
tags: [docker, wsl2, instalacion, ot-lab]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-30
fuentes: 5
estado: activo
---

# Registro de instalación: Docker + WSL2 para el OT-Lab

Registro de cómo quedó armado, en el equipo del usuario (ASUS Vivobook, i7-13700H, Windows 11 build 26200), el entorno de [[banco-de-control-ot-lab|el laboratorio OT en Docker]] de M8. **Estado al 30-sep-2026: los 9 servicios de ot-lab en *Up* (ignition y node-red *healthy*) tras corregir un incidente real de 3 servicios caídos — ver más abajo**.

## Estado actual (23-sep-2026)

| Pieza | Valor |
|---|---|
| WSL | 2.7.14, kernel 6.18; distro **Ubuntu 26.04.1 LTS** (usuario `chino111160`), marcada como predeterminada |
| Docker Desktop | 29.8.0, instalado por usuario en `%LOCALAPPDATA%\Programs\DockerDesktop\` (no en `Program Files`) |
| Integración WSL | Activada para Ubuntu en `%APPDATA%\Docker\settings-store.json` (`IntegratedWslDistros: ["Ubuntu"]`); respaldo en `settings-store.json.bak` |
| ot-lab | `~/ot-lab` dentro de Ubuntu, commit `5d225b1` (7-sep-2026), levantado con `docker-compose.windows.yml` + 2 arreglos locales (abajo) |
| Taller 1 | `~/taller1-compose` (Dockerfile, compose.yaml, bitacora.sh); copia de entrega en [`M8_Informatica Industrial/Taller1_entrega/`](<../../M8_Informatica Industrial/Taller1_entrega/>) |
| Wireshark | 4.6.8, instalado 24-sep vía `winget` en `C:\Program Files\Wireshark`. Su instalador silencioso **no incluyó Npcap** (el driver de captura) — se instaló aparte, a mano, desde `npcap.com` |
| Ignition Designer | Instalado 24-sep vía "Ignition Designer Launcher" (protocolo `designer://`, requiere su propio instalador; no viene con Docker) |
| Python nativo en WSL | Python 3.14.4 (venía con Ubuntu 26.04) + `pymodbus` instalado 30-sep con `pip3 install pymodbus --break-system-packages` (Ubuntu moderno bloquea `pip` directo sobre el Python del sistema, PEP 668) — usado para el "ataque" de la [[taller-5-practicas-guiadas-otlab|Práctica 6 del Taller 5]], corriendo **fuera** de la red de contenedores a propósito |
| Taller 5 | [`M8_Informatica Industrial/Taller_2_entrega/`](<../../M8_Informatica Industrial/Taller_2_entrega/>) (el nombre de carpeta sigue el del PDF, `Taller2_...`, aunque el taller es internamente el 5) |

## Incidente del 30-sep-2026: 3/9 servicios caídos por usar el compose equivocado

El usuario pidió verificar si el laboratorio seguía instalado. Docker sí estaba corriendo, pero `docker compose ps` mostró solo 6/9 servicios sanos:

| Servicio | Estado encontrado | Causa real |
|---|---|---|
| `mosquitto` | `Exited (127)` | Referencia de bind mount interna de Docker Desktop/WSL2 colgada (el archivo `mosquitto.conf` en disco estaba intacto; el error era `mount ... not a directory`, típico de una referencia cacheada que quedó inválida tras algún reinicio de Docker Desktop o de WSL) |
| `modbus-sim` | `Exited (127)` | Mismo tipo de referencia de bind mount colgada, sobre `modbus/server.json` |
| `node-red` | `Restarting` en bucle (**96 reinicios**) | `EACCES` al copiar `settings.js` a `/data` — la carpeta `nodered-data` la había creado Docker como propietaria `root:root`, pero Node-RED corre como UID 1000 dentro del contenedor |
| `fuxa` | `Up`, pero mal configurado | Igual que `node-red`: montado como bind mount en vez de volumen con nombre (no crasheaba porque FUXA sí tolera esa carpeta) |

**Causa raíz común, encontrada con `docker inspect`**: en algún momento alrededor del 26-sep, `node-red` y `fuxa` se recrearon usando `docker-compose.yml` (la versión para Linux/macOS, que monta `./nodered-data` y `./fuxa-data` como **bind mount**) en vez de `docker-compose.windows.yml` (la versión correcta para este equipo, que usa **volúmenes con nombre** `ot-lab_nodered-data` / `ot-lab_fuxa-data` precisamente para evitar el problema de permisos de UID en Windows/WSL2). Confirmado comparando fechas de creación de contenedores (`ignition`/`mosquitto`/`modbus-sim` del 23-sep, `node-red`/`fuxa` del 26-sep) y tipos de mount (`docker inspect --format '{{range .Mounts}}...'`).

**Verificación de que no había trabajo real en riesgo antes de corregir**: se comparó el contenido de la carpeta bind `fuxa-data/` (creada 26-sep) contra el volumen con nombre `ot-lab_fuxa-data` (creado 23-sep, sin usar desde entonces) — mismos archivos, tamaños casi idénticos (176 KB) y marcas de tiempo a menos de 2 horas de distancia el mismo día: ambos eran proyectos FUXA recién inicializados de fábrica, sin dashboards creados por el usuario. `nodered-data` (bind) estaba vacía salvo por la carpeta raíz. Con eso confirmado, se corrigió sin riesgo de pérdida de datos:

```bash
cd ~/ot-lab
docker compose -f docker-compose.windows.yml up -d --force-recreate mosquitto modbus-sim node-red fuxa
```

Resultado verificado: 9/9 en *Up*, `ignition` y `node-red` en `(healthy)` a los ~30 s de arrancar.

**Lección de proceso, reforzando la ya anotada el 23-sep con Conpot**: cualquier `docker compose up`/`down`/`stop` sobre este proyecto debe llevar siempre `-f docker-compose.windows.yml` explícito — omitir el flag hace que Compose caiga al `docker-compose.yml` por defecto (la versión Linux/macOS), que usa bind mounts donde debería usar volúmenes con nombre, reintroduciendo el mismo problema de permisos. Quedaron dos carpetas huérfanas y vacías (`nodered-data/`, `fuxa-data/`, las bind mount viejas) sin usar — no se borraron, el usuario decide si limpiarlas.

## Captura de tráfico en Windows/WSL2: qué funciona y qué no (24-sep-2026)

- **El tráfico a `localhost` es invisible para cualquier captura del lado Windows**, incluida la interfaz especial de loopback de Npcap (al menos sin reiniciar el equipo tras instalarlo) — WSL2 reenvía ese tráfico por un mecanismo interno que nunca se convierte en un paquete de red capturable. `vEthernet (WSL (Hyper-V firewall))` tampoco lo ve, porque esa interfaz solo lleva tráfico Windows↔VM por IP real, no conexiones a `localhost`.
- **La captura real hay que hacerla dentro de la red Docker** (`nicolaka/netshoot` + `tcpdump`), tal como recomienda la guía del taller para Windows/macOS (lámina 6). Requiere `--cap-add=NET_ADMIN --cap-add=NET_RAW` (sin eso, tcpdump falla en silencio, 0 paquetes).
- **Un contenedor de captura en la misma red bridge no ve tráfico entre otros dos contenedores** — cada uno tiene su propia interfaz virtual y solo ve lo suyo. Hace falta compartir la red de uno de los dos extremos: `--network container:<nombre_del_contenedor>`.
- Detalle completo y ejemplo con Modbus en [[../conceptos/protocolos-modbus-opcua-practica]].

## Reinstalación del 23-sep-2026

El entorno del registro original (9-sep, Ubuntu 22.04, usuario `chino`, ver abajo) **ya no existía**: WSL no tenía ninguna distro, y los componentes *Plataforma de máquina virtual* y *Subsistema de Windows para Linux* estaban deshabilitados. Docker Desktop respondía con error 500 porque el motor no podía arrancar. No se averiguó la causa (¿restablecimiento de Windows o actualización?). Pasos que lo resolvieron:

1. `wsl --install --no-distribution` como administrador y reinicio. La virtualización ya estaba activa en la BIOS (VT-x/SLAT), así que no hubo que tocarla.
2. **Después del reinicio Docker Desktop no arranca solo**: los errores `dockerDesktopLinuxEngine: The system cannot find the file specified` solo significaban que la app estaba cerrada.
3. `wsl --install -d Ubuntu` (interactivo: crear usuario y contraseña).
4. **Docker no aparecía dentro de Ubuntu** (`The command 'docker' could not be found in this WSL 2 distro`). Con solo cambiar la distro predeterminada no bastó; hubo que activar la integración en `settings-store.json` y reiniciar Docker Desktop.

## Problemas del compose de ot-lab (resueltos en la copia local)

1. **Puerto 50000 reservado por Windows.** `netsh interface ipv4 show excludedportrange protocol=tcp` muestra el rango 50000–50059 reservado por Hyper-V/WSL. Se cambió el mapeo de OPC PLC a `"4850:50000"` (en UaExpert: `opc.tcp://localhost:4850`). La guía ya preveía este caso.
2. **Los puertos de Conpot no apuntaban a nada** (error del repositorio, presente en los 3 compose). Se publicaban `502/102/80/161`, pero `docker logs conpot` muestra que escucha en **5020 (Modbus), 10201 (S7comm), 8800 (HTTP) y 16100 (SNMP)**. Corregido a `"10502:5020", "10102:10201", "10080:8800", "10161:16100/udp"`.
   - **Actualización 23-sep (sesión con `Taller4_otlab_puesta_en_marcha_INI.pdf`)**: el mapeo HTTP se volvió a corregir de `10080` a **`18800`**, siguiendo la advertencia explícita de esa guía: Chrome bloquea el puerto 10080 por seguridad (`ERR_UNSAFE_PORT`, coincide con un protocolo antiguo marcado como peligroso), así que la web nunca habría cargado en el navegador aunque el contenedor respondiera bien por `curl`. El archivo `docker-compose.windows.yml` ya tenía escrito `"18800:8800"` (con comentario explicando el porqué), pero el contenedor **corriendo** seguía usando el mapeo `10080` de antes de ese cambio — nunca se había recreado tras editar el YAML. Docker no aplica cambios de `ports:` a un contenedor ya creado con solo editar el archivo; hace falta `docker compose -f docker-compose.windows.yml up -d --force-recreate conpot`. Verificado después: `18800->8800` en `docker compose ps` y la web falsa accesible en `localhost:18800`.
3. **La red se llama `ot-lab_ot-lab`, no `ot-lab`.** Compose antepone el nombre del proyecto, así que los `docker run --network ot-lab` de la diapositiva 31 y de `docs/guia-lab-redes-industriales.md` fallan con `network ot-lab not found`. Mientras el repositorio no fije `name: ot-lab` en la red, hay que usar `--network ot-lab_ot-lab`.

Los puntos 2 y 3 se documentaron en una nota para el profesor (`Taller1_entrega/Nota_ot-lab_para_profesor.md`), acompañada del diff `ot-lab_cambios_windows.diff`.

## Operación diaria

```bash
wsl                       # entra directo a Ubuntu
cd ~/ot-lab
docker compose -f docker-compose.windows.yml stop    # al terminar
docker compose -f docker-compose.windows.yml start   # al retomar
./verificar.sh            # las 4 comprobaciones + MQTT + webs (script propio)
```

**Nunca `down -v`**: borra los volúmenes con nombre (`ignition-data`, `fuxa-data`, `nodered-data`) y con ellos el gateway de Ignition y los flujos de Node-RED. Docker Desktop hay que abrirlo antes de usar `docker`, salvo que se active *Start Docker Desktop when you sign in*.

## Registro original (9-sep-2026, documento del usuario)

Primera puesta a punto: WSL2 + Ubuntu-22.04 (usuario `chino`), Docker Desktop con backend WSL2, integración WSL↔Docker, `hello-world`, y un primer stack propio de **Mosquitto (1883) + Node-RED (1880)** con pub/sub MQTT probado de extremo a extremo. Problemas resueltos en esa sesión:

1. **Node-RED con `EACCES: permission denied`.** El bind mount `./nodered-data` quedaba como `root:root`, pero Node-RED corre con UID 1000. Solución: `chown -R 1000:1000`. El compose de Windows de ot-lab evita este problema con volúmenes con nombre.
2. **Docker deja de responder tras `wsl --shutdown`.** También se apaga la distro `docker-desktop`, que tarda 1-2 min en volver. Solo hay que esperar.

`.wslconfig` usado entonces: `memory=8GB, processors=4, swap=4GB`. No se volvió a verificar en la reinstalación. Extensiones de VS Code: WSL, Docker, Dev Containers.

Hábitos que siguen vigentes: trabajar dentro de Linux (`~/…`, no `/mnt/c/…`); apagar lo que no se usa (`stop`, `wsl --shutdown` con batería); y los comandos básicos `docker ps`, `docker logs -f`, `docker exec -it`, `docker compose up -d`/`stop`.

## Fuentes

- [`M8_Informatica Industrial/docker/Instalacion Docker y WSL2 - OT-Lab (registro).docx`](<../../M8_Informatica Industrial/docker/Instalacion Docker y WSL2 - OT-Lab (registro).docx>) — registro del 9-sep
- [`M8_Informatica Industrial/Taller1_Docker_otlab_INI.pdf`](<../../M8_Informatica Industrial/Taller1_Docker_otlab_INI.pdf>) — cap. 4 de la guía (instalación de ot-lab), ver [[taller-1-docker]]
- [`M8_Informatica Industrial/Taller4_otlab_puesta_en_marcha_INI.pdf`](<../../M8_Informatica Industrial/Taller4_otlab_puesta_en_marcha_INI.pdf>) — versión ampliada del mismo cap. 4, origen del segundo fix del puerto de Conpot
- Sesión con Claude del 23-sep-2026 (reinstalación y verificación en vivo)
- Sesión con Claude del 24-sep-2026 (Wireshark/Npcap, Ignition Designer, captura de tráfico en WSL2)
- Sesión con Claude del 30-sep-2026 (repaso completo de [[taller-1-docker|Bloques A-D del Taller 1]] explicado paso a paso, y diagnóstico/corrección en vivo de 3 servicios caídos por compose equivocado)
- [`M8_Informatica Industrial/Taller2_Practicas_guiadas_otlab_INI.pdf`](<../../M8_Informatica Industrial/Taller2_Practicas_guiadas_otlab_INI.pdf>) — Taller 5 completo (Modbus, OPC UA, SCADA, tráfico, honeypot), ver [[taller-5-practicas-guiadas-otlab]]

Nota técnica: `docker/Docker y WSL2 para el OT-Lab.html` (y su carpeta `_files/`) es un guardado roto de un Artifact de Claude, sin contenido real.

## Ver también

[[banco-de-control-ot-lab]], [[taller-1-docker]], [[taller-5-practicas-guiadas-otlab]], [[contenedores-docker]], [[pablo-barbecho]], [[../conceptos/protocolos-modbus-opcua-practica]]
