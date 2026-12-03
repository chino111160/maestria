---
tipo: concepto
modulo: [M8]
tags: [redes-industriales, seguridad, honeypot, nmap, ot]
fecha_creacion: 2026-09-24
fecha_actualizacion: 2026-12-03
fuentes: 2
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

## Correlación forense byte a byte ([[../entidades/taller-5-practicas-guiadas-otlab|Taller 5]])

Un "ataque" real con un script Python (`pymodbus`, corriendo fuera de la red de contenedores, como un atacante externo de verdad) contra el puerto Modbus publicado de Conpot devolvió `ExceptionResponse(function_code=134, exception_code=2)`. El log del honeypot, revisado en el mismo instante, mostró la transacción completa en hexadecimal:

```
request:  0001000000060106000004d2
response: 8602
```

Desglosado contra la teoría del MBAP ([[protocolos-modbus-opcua-practica]]): Transaction ID `0001`, Function Code `06` (Write Single Register), dirección `0000`, valor `04d2` (hex) = **1234** en decimal — el mismo número que mandó el script. La respuesta `86` (`0x06+0x80`) `02` (excepción "dirección de datos ilegal") coincide byte por byte con lo que vio el atacante. Es la prueba de que **ambos lados ven la misma transacción**, solo que uno la interpreta como "mi escritura falló" y el otro como "alguien intentó escribir algo que no existe en mi mapa".

### El IP que no es real: el efecto del NAT de Docker

El origen que registró Conpot fue `172.28.0.1` — no la IP real de la máquina que lanzó el ataque. Es la **puerta de enlace del bridge de Docker**: cualquier conexión que entra desde fuera de la red de contenedores (el host) hacia un puerto publicado llega al contenedor destino como si viniera de esa puerta de enlace, por el mecanismo de NAT que usa Docker para publicar puertos. El mismo patrón ya había aparecido como un "host fantasma" con casi todos los puertos abiertos en un escaneo de `nmap` sobre toda la red — dos síntomas distintos del mismo mecanismo.

### Reconocimiento que no completa el protocolo, igual deja huella

Un escaneo de `nmap --script modbus-discover,s7-info` contra los puertos reales de Conpot no imprimió ningún resultado de los scripts — pero el log reveló por qué: `Connection reset by peer`, la conexión se cortó a medio protocolo antes de que los scripts terminaran su diálogo. Aun así, el honeypot registró IP origen, hora exacta y tipo de error. Lección: **aunque el atacante no obtenga nada útil, el defensor ya tiene una huella que analizar** — un reconocimiento fallido sigue siendo reconocimiento.

## Ver también

[[protocolos-modbus-opcua-practica]], [[redes-industriales-fundamentos]], [[../conceptos/teoria-de-percolacion]], [[../entidades/taller-1-docker]], [[../entidades/taller-5-practicas-guiadas-otlab]]

**Marco formal.** Lo de esta página aparece como asignaturas completas en el [[../entidades/programa-master-ciberseguridad|plan del Máster en Ciberseguridad]]: entornos SCADA e infraestructuras críticas, respuesta a incidentes y forense, análisis de riesgo (MAGERIT, NIST SP 800-30) y monitorización con correlación de logs.
