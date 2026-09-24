---
tipo: concepto
modulo: [M8]
tags: [redes-industriales, seguridad, honeypot, nmap, ot]
fecha_creacion: 2026-09-24
fecha_actualizacion: 2026-09-24
fuentes: 1
estado: activo
---

# Seguridad en redes OT: escaneo, honeypots y fragilidad

Primer contacto práctico con seguridad de redes industriales, usando el honeypot `conpot` de [[../entidades/banco-de-control-ot-lab|ot-lab]] ([[../entidades/taller-1-docker]]). Conecta con [[protocolos-modbus-opcua-practica]] (Modbus sin control de acceso) y con [[../conceptos/teoria-de-percolacion]] de M5 (robustez de red ante fallos/ataques parciales).

## Honeypot: un señuelo que registra, no que protege

`conpot` se hace pasar por un PLC Siemens S7-200 real (web falsa, Modbus, S7comm) sin controlar ningún proceso de verdad. Su valor no es evitar el ataque — es **atraerlo, observarlo y registrarlo**, dando alerta temprana (nadie legítimo debería tocarlo) e inteligencia (qué herramientas/comandos usa el atacante) sin arriesgar equipo real.

## Un escaneo de reconocimiento real (`nmap`)

Un escaneo de puertos es el primer paso de cualquier atacante (o pentester autorizado): preguntar qué hay en la red antes de intentar nada más. `nmap -sV` contra `conpot` encontró los 3 puertos abiertos (5020, 8800, 10201) pero **no logró identificar el servicio con certeza** (`zenginkyo-1?`, `sunwebadmin?`, `rsms?`, todos con `?`) — la detección de versión por huella de nmap se confunde contra un honeypot, y confirma que las herramientas automáticas dan pistas, no la verdad; hace falta verificar a mano (banner grabbing).

### Lo que queda en el log — la firma de un escaneo

Comparando una petición legítima (`curl`) contra las del escaneo, en el mismo log de `conpot`:

| | Petición legítima (`curl`) | Sondas de `nmap` |
|---|---|---|
| Versión HTTP | HTTP/1.1 | HTTP/1.0 |
| Headers | `Host`, `User-Agent: curl/8.22.0`, `Accept` | ninguno (`[]`) |
| Protocolo Modbus | intercambio válido completo | `Modbus client provided data ... but invalid` |

La ausencia de headers y el uso de HTTP/1.0 son casi una firma digital de herramienta automatizada — un analista de seguridad puede detectar reconocimiento con solo leer el log, sin que haya pasado nada "destructivo" todavía.

## Efecto colateral real: un escaneo "inofensivo" tumbó el servicio

Tras el escaneo, el puerto HTTP de `conpot` dejó de responder por completo (`curl` con timeout real, código 28). Causa más probable: `conpot` maneja sus protocolos en un solo hilo cooperativo (no en hilos separados), y las conexiones Modbus/S7comm que `nmap` dejó a medio terminar (sondas que no completan el protocolo, ver tabla arriba) bloquearon ese hilo compartido, congelando también el HTTP sin relación aparente.

**Esto no es anecdótico**: es la razón real por la que en redes OT reales el escaneo se hace con extremo cuidado — un PLC o gateway viejo, con un stack de red simple, puede colapsar igual ante tráfico "solo de reconocimiento", sin que el atacante siquiera lo busque. Es un argumento concreto a favor de honeypots como blanco de práctica en vez de equipo de producción.

### Recuperación: reiniciar solo el servicio afectado

`docker compose restart conpot` devolvió el servicio a la normalidad sin tocar los otros 8 contenedores — mismo principio operativo que el fix de puertos documentado en [[../entidades/taller-1-docker]] (`--force-recreate` para un solo servicio).

## El ciclo completo, en una frase

Reconocimiento → efecto colateral → detección (vía log) → respuesta (restart) → verificación. Es la versión en miniatura de cualquier incidente de seguridad real.

## Ver también

[[protocolos-modbus-opcua-practica]], [[redes-industriales-fundamentos]], [[../conceptos/teoria-de-percolacion]], [[../entidades/taller-1-docker]]
