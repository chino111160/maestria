---
tipo: entidad
modulo: [M8]
tags: [docker, wsl2, instalacion, ot-lab]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Registro de instalación: Docker + WSL2 para el OT-Lab

Documento propio del usuario (9 de septiembre de 2026, equipo ASUS Vivobook, Windows 11 build 26200), registrando la puesta a punto completa del entorno usado por [[banco-de-control-ot-lab|el laboratorio OT en Docker]] de M8. **Estado final: 100% operativo** — Ubuntu-22.04 + Docker Desktop + Mosquitto + Node-RED, verificado en vivo.

## Qué se instaló

1. Verificación de requisitos (build Windows, RAM, virtualización VT-x) — todos OK sin tocar BIOS.
2. WSL2 + Ubuntu-22.04 (usuario `chino`).
3. Docker Desktop (con "Use WSL2 instead of Hyper-V").
4. Integración WSL↔Docker (Settings → Resources → WSL Integration).
5. Verificación con `hello-world`.
6. Primer stack real del ot-lab: **Mosquitto** (MQTT, puerto 1883) + **Node-RED** (puerto 1880) vía `docker-compose.yml`, con publicación/suscripción MQTT probada de extremo a extremo.

## Dos problemas reales resueltos

1. **Node-RED no arrancaba (`EACCES: permission denied`)** — Docker creó el volumen `./nodered-data` como propietario `root:root`, pero Node-RED corre como UID 1000 dentro del contenedor sin permiso de escritura. Solución: `chown -R 1000:1000` sobre la carpeta montada. Anotado como "primer sospechoso" para cualquier `EACCES` futuro con volúmenes.
2. **Docker dejó de responder en Ubuntu tras aplicar `.wslconfig`** — `wsl --shutdown` también apaga la distro interna `docker-desktop`, que tarda 1-2 min en reconectar. No hay pérdida de configuración, solo hay que esperar.

## Ajuste de recursos

`.wslconfig`: `memory=8GB, processors=4, swap=4GB` (ajustado proporcionalmente para un equipo de 15.6GB/20 núcleos, frente al `4GB` que sugiere la guía base del curso para equipos de 8GB).

## Extensiones de VS Code

WSL (`ms-vscode-remote.remote-wsl`), Docker (`ms-azuretools.vscode-docker`), Dev Containers (`ms-vscode-remote.remote-containers`, uso futuro opcional).

## Tres hábitos para el semestre

1. **Trabajar siempre dentro de Linux** (`~/ot-lab` en Ubuntu), nunca en `/mnt/c/Users/...` — cruzar el límite Windows↔WSL es más lento y da problemas de permisos.
2. **Apagar lo que no se usa**: `docker compose down` al terminar, `wsl --shutdown` si se usa batería.
3. **Cuatro comandos bastan** para el 90% de las prácticas: `docker ps`, `docker logs -f`, `docker exec -it ... bash`, `docker compose up -d`/`down`.

Cuando el profesor publique el `docker-compose.yml` completo del `ot-lab`, los diez servicios de la sesión S1 (OpenPLC, Ignition, FUXA, Node-RED, Mosquitto, modbus-sim, Conpot, herramientas de captura) quedarán operativos con un solo `docker compose up -d`.

## Fuentes

- [`M8 Informatica Industrial/docker/Instalacion Docker y WSL2 - OT-Lab (registro).docx`](<../../M8 Informatica Industrial/docker/Instalacion Docker y WSL2 - OT-Lab (registro).docx>)

Nota técnica: `docker/Docker y WSL2 para el OT-Lab.html` (y su carpeta `_files/`) es un guardado roto de un Artifact de Claude (shell de la app, sin contenido real) — igual que el `Calendario Modelado e identificación.html` de M7. El contenido real está en el `.docx` de arriba.

## Ver también

[[banco-de-control-ot-lab]], [[pablo-barbecho]]
