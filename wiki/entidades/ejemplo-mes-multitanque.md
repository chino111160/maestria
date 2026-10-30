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

## Observaciones
- El trabajo de `examples/multitank-job.json` pone `CtrlPValve` en 0 y vacía con la válvula de bola; según el manual de la práctica 3 (bomba, bola y proporcional en 1,0; nivel con la solenoide) probablemente no sube ni baja el nivel. No se probó.
- VALIDATION.md dice que un timeout pone los mandos a cero; README, código y prueba dicen que **no**: con un timeout la bomba puede quedar encendida.
- Sin ejecutar contra el sistema real: servidor del laboratorio devolvía `null` en la validación original; la seguridad con certificados nunca se ensayó.
- La API usa una clave compartida de demostración; solo para local.

Relacionadas: [[sintesis/m8-aplicada-a-synchrocity-opcua]] (patrón cola + estados + "incierto" aplicable a un evaluador de planes), [[conceptos/protocolos-modbus-opcua-practica]].
