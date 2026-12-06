---
tipo: sintesis
modulo: [M8, M4]
tags: [tesis, synchrocity, opcua, mqtt, modbus, docker, fusion-de-datos, sombra-digital, control-semaforico]
fecha_creacion: 2026-10-29
fecha_actualizacion: 2026-10-29
fuentes: 5
estado: activo
---

# M8 aplicada a SynchroCity: una capa OPC UA para la sombra digital

Síntesis del documento `M8_Informatica Industrial/OPC UA/sombradigital/Aplicacion_a_la_tesis_SynchroCity.md` y su prototipo. Parte del protocolo de tesis (PDF `sombra digital/Final/MCIE___Efrain_Alvarado_Final_obs-director_v3/`, 1-oct-2026), ver [[tesis/protocolo]].

## Idea

Una sombra digital es un sistema de datos industriales (sensores → red → servidor → registro → decisión), solo en sentido físico → virtual. Lo practicado en M8 (OPC UA, suscripciones, datalogging, ON/OFF con histéresis, MQTT, Docker) se ubica entre la **fusión bayesiana** (Fase 3) y sus consumidores (SUMO/TraCI y el visor web, Fase 4).

## Correspondencias

| M8 | SynchroCity |
|---|---|
| Nodos OPC UA, AccessLevel de solo lectura | Un objeto por intersección; sombra unidireccional (la Práctica 3 era el caso bidireccional) |
| StatusCode Good/Uncertain/Bad | Degradación controlada de la ec. 1 (3 fuentes = Good, 1-2 = Uncertain, 0 = Bad) |
| Suscripciones | Registrador y consumidores reciben solo cambios |
| Datalogging CSV (práctica 2) | Semilla del dataset de la Fase 3 (serie fusionada con su calidad) |
| ON/OFF con histéresis (práctica 3) | Selector de plan Pico/Valle sin parpadeo; línea base simple frente a Webster/RL |
| MQTT, Modbus | MQTT: difusión a SUMO y web (ya en el protocolo). Modbus: solo si los controladores de EMOV-EP lo hablan (sin confirmar) |
| Docker, seguridad OPC UA | Entorno reproducible (Fase 5) y redes separadas campo/edge/servidor |

## Prototipo (datos simulados)

`fusion.py`, `sombra_servidor.py`, `registrador_suscripcion.py`, `csa_umbral_demo.py`, Dockerfile y compose. Resultados de la prueba en casa (240 s): con la cámara caída la calidad pasó a Uncertain y la incertidumbre calculada subió de ≈2,7 a ≈6,7 veh/min; el selector de plan con histéresis hizo 7 cambios frente a 23 sin ella; 743 notificaciones frente a ≈2 205 lecturas de un polling a 1 Hz; el servidor rechaza escrituras (`BadUserAccessDenied`).

## Límites

- OPC UA **no está en el protocolo**: es una propuesta por validar con el director.
- Datos y σ **inventados**; no hay YOLO, Google Maps/Waze ni STGCN en el prototipo.
- Docker probado en este PC con `docker compose up --build` (servidor + registrador, 370 notificaciones en 120 s); falta el servidor DEET y la Jetson (ARM). La ruta `TIEMPO_FIJO` y la seguridad no se ejercitaron.

Relacionadas: [[conceptos/protocolos-modbus-opcua-practica]], [[conceptos/mqtt-publicar-suscribir]], [[entidades/practicas-opcua-prosys-uaexpert]], [[entidades/taller-3-opcua-ot-lab]], [[sintesis/oe1-sintesis-provisional-52-estudios]].

## Consumida por el gemelo (tarea 8, 6-dic-2026)

El servidor `sombra_servidor.py` ya lo lee un puente del gemelo complementario, que lo convierte al contrato MQTT (`cuenca/sd/<nodo>/flujo`) sin modificarlo. Confirmado con él: sus variables no aceptan escrituras de un cliente, y una variable con calidad Bad hace que asyncua lance excepción salvo que se lea con `raise_on_bad_status=False`. Ver [[gemelo-digital-complemento-synchrocity]].
