---
tipo: entidad
modulo: [M8]
tags: [opc-ua, ot-lab, ignition, uaexpert, asyncua, suscripcion, taller, seguridad]
fecha_creacion: 2026-10-14
fecha_actualizacion: 2026-10-14
fuentes: 1
estado: activo
---

# Taller 3 — OPC UA, UaExpert e Ignition (Práctica 2 de la guía «Clase 2»)

Guía del docente `M8_Informatica Industrial/Taller3_OPCUA_INI.pdf` (29 páginas; «Taller 5 · Clase 2 · OPC UA», Ph.D. Pablo Barbecho). Es la continuación del [[taller-5-practicas-guiadas-otlab]] sobre el mismo laboratorio, ahora con el **Explorador OPC UA** (`localhost:8600`) y el **Explorador Modbus** (`localhost:8500`) que el profesor añadió a `ot-lab`. En la web de la asignatura aparece como «Taller 3 · OPC UA: prácticas guiadas», sin fecha límite.

Teoría de la guía: de OPC clásico (COM/DCOM, solo Windows) a OPC UA (IEC 62541, puerto 4840), clientes y servidores, espacio de direcciones con ocho clases de nodo, NodeId y tabla de namespaces, secuencia de servicios (HEL/ACK → GetEndpoints → OpenSecureChannel → CreateSession → ActivateSession → servicios), suscripción frente a sondeo, y seguridad (modo, política, autenticación en dos niveles, permisos por nodo). Comparación con [[../conceptos/protocolos-modbus-opcua-practica]].

## Las siete tareas y su estado (14-oct-2026)

| # | Tarea | Quién | Estado |
|---|---|---|---|
| 1 | Terminal: `comprobacion3_opcua.sh` (leer Nivel dos veces, escribir Válvula, intentar escribir Nivel) | el usuario | hecha: Nivel 79,99 → 39,73; `Valvula = True`; `Nivel` → `BadUserAccessDenied` |
| 2 | Explorador: conectar con None/anónimo, atributos, escribir Válvula y LED | Claude, a petición | hecha; `WriteRequest` 100 B (Válvula) y 93 B (LED), `WriteResponse Good` 64 B; tabla de 30 mensajes en CSV |
| 3 | Endpoints y apertura de sesión | Claude, a petición | hecha: 8 mensajes, 1 585 B, ≈7 ms; `opcua-py` 1 endpoint (None) frente a 7 de `opc-plc` |
| 4 | Suscripción en `opc-plc` (FastUInt1 / SlowUInt1, Sampling, Deadband) | Claude, a petición | hecha: 60 / 30 / 10 notificaciones en 60 s (ver abajo) |
| 5 | UaExpert | el usuario | hecha (14-oct, ~21:45): instalado 2.0.2 (firma Unified Automation GmbH verificada), conectado a `localhost:4840/lab/`, 4 variables en Good, `Valvula ← true` Good, `Nivel` → `BadUserAccessDenied` (el servidor no cambió) |
| 6 | Ignition como cliente OPC UA | Claude, con la sesión que abrió el usuario | hecha: 4/4 conectadas, Quick Client con Nivel, Temperatura y Presion en GOOD |
| 7 | Reto: `PLC1.Presion` (bar, senoide 1 ± 0,5, 30 s, rango 0–2) y método `Reiniciar()` | Claude, a petición; lectura en UaExpert del usuario | hecha: UaExpert muestra `EngineeringUnits = bar` (String) y `EURange` Low 0 / High 2, y `Reiniciar` devuelve `Int32 = 1` |

Evidencias (archivos, no versionados en git salvo petición): `M8_Informatica Industrial/Taller_3_entrega/evidencias/` → `tabla_mensajes_opcua_tarea2.csv`, `tarea3_apertura_sesion.md`, `tarea4_suscripcion_opc-plc.md`, `suscripcion_fastuint1.py`, `tarea5_uaexpert.md`, `tarea6_ignition.md`, `tarea7_reto_presion.md`. **Faltan las capturas de pantalla**, que debe tomar el usuario (el navegador integrado no guarda imágenes como archivo).

## Hallazgos que conviene recordar

- **OPC UA decide por nodo.** `Nivel` solo tiene `AccessLevel 1 · Read`: el Explorador ni ofrece la casilla «Nuevo valor» y el script recibe `BadUserAccessDenied`. En Modbus no existe ese control ([[../conceptos/seguridad-en-redes-ot]]).
- **Apertura de sesión (opcua-py, None):** Hello 63 B, Acknowledge 28, OpenSecureChannel 132/135, CreateSession 293/678, ActivateSession 160/96. `GetEndpoints`: 608 B (1 endpoint) frente a 9 043 B en `opc-plc` (7 = 3 políticas cifradas × Sign y SignAndEncrypt + None). La explicación (opcua-py no configura política ni certificado, y cada endpoint cifrado lleva el certificado) se dedujo del `server.py` y la **confirma el registro de `opcua-py`**: «Endpoints other than open requested but private key and certificate are not set».
- **Suscripción frente a sondeo** (nodo `ns=3;s=FastUInt1`, sube 1 por segundo; medido a la vez, 60,0 s): muestreo por defecto → 60 notificaciones; Sampling 2000 ms → 30; Deadband 5 → 10. `SlowUInt1` ≈ 6 por minuto. Frente a las ≈600 lecturas por minuto de OpenPLC a 100 ms, son 10 y 60 veces menos mensajes de datos (no se contaron los `PublishRequest` ni keep-alive).
- **Fallo del Explorador con Deadband.** El cliente web lanza `TypeError: Subscription.subscribe_data_change() got an unexpected keyword argument 'datachange_filter'` y la petición no se envía; la web mostró 0 cambios, que no es una medición real. Un script `asyncua` propio sí creó el item con deadband (`Good`). Conviene avisar al profesor (lámina 16f, paso 5).
- **Ignition 8.3 guarda la configuración en JSON** (`config/resources/core/ignition/opc-connection/...`), no en `config.idb` (que está vacío de conexiones). Las conexiones del Taller 5 siguen ahí: `OPC_PLC`, `OPC_PLC_cifrado` (Basic256Sha256 · SignAndEncrypt) y `opcua-py-lab`. `OPC_PLC` apunta al identificador interno del contenedor con Host Override vacío: funciona mientras `opc-plc` no se recree. Ignition no puede usar `localhost` porque corre en un contenedor; usa el nombre de servicio o la IP de la red `ot-lab`.
- **Tarea 7.** «Guardar y reiniciar opcua-py» reescribe `opcua/modelo.json` y `opcua/server.py` (quedan modificados en git, también con formato nuevo del editor) y recrea el contenedor: lo escrito en las variables vuelve al valor inicial. El método `Reiniciar()` devolvió `CallResponse Good`, «reiniciadas 1» (LED ON → OFF).

## Actualización del laboratorio (14-oct) — lo que no era trivial

El bloque 0 de la guía manda `git pull`, pero el profesor **reescribió el historial** de `Pbarbecho/ot-lab` (`forced update`): la rama local ya no compartía ningún commit con GitHub, y además `docker-compose.windows.yml` desapareció (compose único) y FUXA y Node-RED pasaron de volúmenes Docker a carpetas locales (`./fuxa-data`, `./nodered-data`). Se resolvió sin perder nada: rama `respaldo-local` con los 3 commits antiguos, copia de `modbus/server.json` (`.mio`), copia de los datos de los dos volúmenes a las carpetas nuevas (`chown 1000:1000` para Node-RED), `chown -R` del repositorio (ficheros de `root` creados por Docker rompían `git reset`), `git reset --hard origin/main` y `docker compose up -d --build`. Tras el reset, **`mosquitto` y `modbus-sim` fallaron** por referencias obsoletas de bind-mount de Docker Desktop (`no such file or directory` al montar `mosquitto.conf`); se arreglaron con `docker compose up -d --force-recreate mosquitto modbus-sim` y `modbus-explorer` hubo que arrancarlo aparte. Resultado: 11 contenedores en `Up`.

El `server.json` nuevo del profesor es un tablero **mínimo** (1 entrada discreta, 2 bobinas, 1 registro de entrada, 1 de retención, `initializeUndefinedRegisters: false`): leer 5 registros da la excepción 2. El tablero de los retos del Taller 5 (4+5 y 4+5) está en `modbus/server.json.mio`.

## Pendiente

- Capturas de pantalla: las de Ignition están en `Taller_3_entrega/evidencias/capturas/`; las de UaExpert y el Explorador estaban ya guardadas por el usuario en `Pictures/Screenshots` (14-oct, 21:38–21:55) y se usaron para el informe.
- Opcional: repetir la conexión de UaExpert con `localhost:50000` (los 7 endpoints de `opc-plc`).
- **Informe de la práctica 2: redactado el 21-oct-2026** (`Taller_3_entrega/Informe_Taller3_OPCUA_IEEE.pdf`, IEEE, 6 páginas, ≈0,9 MB; fuente en `informe_ieee/`). Incluye la tarea 7 y la tabla de 30 mensajes de la tarea 2 como anexo, cinco figuras y siete referencias hechas de memoria, a verificar. A pedido del usuario (que es nuevo en el tema) se reescribió con **lenguaje más sencillo** y **sin mencionar a Claude ni al docente**; la versión anterior, más técnica y que declaraba qué tareas ejecutó cada uno, se conserva en `informe_ieee/version_tecnica/`. El usuario indicó haber subido la primera versión a la tarjeta «Taller 3 · OPC UA» de la web; esta puede reemplazarla.
- Avance del bloque 4 de la guía: conectar a `opc-plc` con Basic256Sha256 · SignAndEncrypt y comparar la pestaña Mensajes.
