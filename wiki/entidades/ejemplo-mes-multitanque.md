---
tipo: entidad
modulo: [M8]
tags: [mes, opcua, docker, celery, fastapi, multitanque, piramide-cim]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-10-29
fuentes: 1
estado: activo
---

# ejemploMES — MES de una celda para el multitanque (cliente OPC UA)

Proyecto en `M8_Informatica Industrial/OPC UA/ejemploMES/` (README, VALIDATION, código en `mes/`). Parece un ejemplo del curso: un **MES** (nivel 3 de la pirámide CIM) que recibe trabajos por HTTP y los ejecuta contra el servidor OPC UA del multitanque (ver [[entidades/practicas-opcua-prosys-uaexpert]], práctica 3).

## Cómo funciona
FastAPI (API) → SQLite (trabajos, eventos, dueño de la celda) ← worker Celery (con Beat y Redis que solo lo despiertan) → cliente `asyncua` → servidor. Un **trabajo** es una lista de pasos: cuatro mandos (`CtrlBomba`, `CtrlPValve`, `CtrlSValve`, `CtrlBValve`, 0 a 1) y una condición de nivel con `stable_seconds` y `timeout`. No es un regulador (a diferencia del ON/OFF con histéresis de la práctica 3).

- Contrato fijo de 8 NodeIds `ns=3;i=1010…1017`; verifica **nombre y tipo** de cada nodo; un valor `null` es inválido aunque la calidad sea Good; relee los mandos tras escribir.
- Estados `QUEUED → RUNNING → SUCCEEDED / FAILED / UNCERTAIN`. **UNCERTAIN** bloquea la cola hasta que un operador resuelve; no hay reintentos de órdenes físicas; idempotencia por `Idempotency-Key`; un solo dueño de la celda.
- Lee los niveles por **polling** (0,25 s), no por suscripción.

## Lo comprobado (2026-10-29, contra el Prosys local, no contra el laboratorio)
- 30 pruebas del proyecto aprobadas (VALIDATION.md dice 32).
- Con el Prosys del usuario el MES se negó en `State`: en `ns=3;i=1017` está `SetPoint_Alarma` (Double). Se creó `State` (String, `IDLE`) en `ns=3;i=1020` y se pasó el mapa con `MULTITANK_NODE_IDS` → los 8 canales válidos.
- Prueba completa: MES en Docker Compose (proyecto aparte, `host.docker.internal`) + `modelo_multitanque.py cliente` animando los niveles. Trabajo de 2 pasos (llenar T1 a ≥15 con solenoide cerrada; vaciar a ≤8 con solenoide abierta; mandos finales a 0): **SUCCEEDED**, paso 1 de 23,8 s y paso 2 de 12,3 s; mandos en 0 al final. La física es del modelo propio (supuesta), no del equipo real.

### Prueba de fallo (2026-10-29)
Con el mismo montaje: trabajo A (llenar T1 a 25 cm) y, a los ~9 s, `Remote=False` escrito en el Prosys.
- A pasó a **UNCERTAIN** ("Remote no está habilitado; el MES no lo cambia automáticamente") y la celda quedó bloqueada (`/cell` con `active_job_id`).
- El MES **no apagó nada**: la bomba siguió en 1,0 y las válvulas abiertas. Confirma que la parada segura debe venir del equipo.
- Un trabajo B enviado después se quedó en **QUEUED** (10 s de espera) mientras la celda estuvo bloqueada.
- `POST /jobs/{id}/resolve` con `cell_verified_idle=false` devuelve **422**.
- Como operador: mandos a 0, `Remote=True`, `State=IDLE` y resolución de A como FAILED → B arrancó sola y terminó **SUCCEEDED** (celda IDLE).
- Incidente durante la preparación: dos procesos `prosys.py` del usuario (de `practica3/ejercicios/`, NodeIds equivocados) seguían corriendo y escribían ceros en `NivelTanque1` y `CtrlSValve`; se detuvieron a petición del usuario antes de repetir la prueba.

### Prueba de timeout (2026-10-29)
Trabajo C: llenar T1 a 40 cm con solo 8 s de plazo y `final_commands` a cero.
- C terminó **UNCERTAIN** ("Timeout del paso 1…") a los ~8,2 s; la celda quedó bloqueada.
- **No se enviaron los comandos finales**: el historial no tiene "Enviando comandos finales" y, 8 s después, la bomba seguía en 1,0 y `NivelTanque1` subió de 6,2 a 11,6 cm. Confirma README y código y **contradice VALIDATION.md** (que habla de "puesta a cero" tras un timeout).
- Recuperación igual que en la prueba de fallo: mandos a 0 a mano y `resolve` como FAILED → celda IDLE.

### Prueba de FAILED con servidor caído (2026-10-29)
El "servidor caído" se simuló apuntando el MES a un puerto donde no escucha nadie (53999), no apagando el Prosys del usuario.
- Dos trabajos seguidos (D, E) terminaron **FAILED** a los ~0,4 s: "OPC UA multitanque: ConnectionRefusedError; sin mandos enviados". La celda **no se bloquea** y la cola avanza sola (E se ejecutó tras D sin intervención).
- Al apuntar de nuevo al Prosys (mismo volumen SQLite) y lanzar F, terminó **SUCCEEDED**; el historial conservó D y E como FAILED.
- Contraste con UNCERTAIN: FAILED = no se alcanzó a mandar nada (seguro reintentar con otro trabajo); UNCERTAIN = se mandó algo y no se sabe en qué quedó el equipo (exige inspección humana).

### Prueba de seguridad con certificados (2026-10-29)
El MES usa `Basic256Sha256 + SignAndEncrypt` con tres archivos: certificado y clave del cliente, y el certificado del servidor **fijado a mano** (no se descarga). La URI del cliente (`OPCUA_APPLICATION_URI`) debe coincidir con la del certificado.
- **Contra el Prosys del usuario:** Prosys ofrece esa política, pero rechazó al MES con `BadSecurityChecksFailed` porque no confía en su certificado (quedó en `~/.prosysopc/.../PKI/CA/rejected/`). El usuario prefirió no tocar la confianza de su Prosys, así que esta parte **no se completó**.
- **Contra un servidor de prueba propio** (asyncua, mismos 8 nodos `ns=3;i=1010…1017`, solo Basic256Sha256 + SignAndEncrypt, con lista de clientes confiables):
  - Cliente confiable + certificado de servidor correcto → conecta, lee los 8 canales válidos y, **desde Docker**, un trabajo de dos pasos termina SUCCEEDED.
  - Cliente "intruso" (certificado no confiado) → el servidor responde `BadCertificateUntrusted`.
  - MES con un certificado de servidor falso fijado → no conecta; el MES solo informa **TimeoutError** (no dice "certificado distinto").
  - Conexión sin seguridad (política None) → rechazada: el servidor solo ofrece el endpoint cifrado.
- No se capturó tráfico para ver el cifrado; se deduce de que el servidor solo ofrece SignAndEncrypt.
- Detalle de herramientas: `TrustStore` de asyncua 1.1.8 espera una **carpeta** de certificados confiables, no un archivo (un archivo deja la lista vacía y rechaza a todos).

## Observaciones
- El trabajo de `examples/multitank-job.json` pone `CtrlPValve` en 0 y vacía con la válvula de bola; según el manual de la práctica 3 (bomba, bola y proporcional en 1,0; nivel con la solenoide) probablemente no sube ni baja el nivel. No se probó.
- VALIDATION.md dice que un timeout pone los mandos a cero; README, código y prueba dicen que **no**, y la prueba de timeout lo confirmó: la bomba queda encendida y el nivel sigue subiendo.
- Estados probados: SUCCEEDED, UNCERTAIN (Remote perdido y timeout) y FAILED (servidor caído simulado); seguridad con certificados probada contra un servidor de prueba propio (no contra el Prosys). Sin ejecutar contra el sistema real: el servidor del laboratorio devolvía `null` en la validación original.
- La API usa una clave compartida de demostración; solo para local.

Relacionadas: [[sintesis/m8-aplicada-a-synchrocity-opcua]] (patrón cola + estados + "incierto" aplicable a un evaluador de planes), [[conceptos/protocolos-modbus-opcua-practica]].
