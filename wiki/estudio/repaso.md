---
tipo: estudio
tags: [repaso]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-10-07
estado: activo
---

# Repaso

Conceptos marcados durante alguna conversación como "hay que repasar esto". Lista simple, se retira una entrada cuando el usuario confirma que ya lo repasó.

| Fecha marcado | Concepto | Motivo |
| ------------- | ---------------------------------- | ------ |
| 2026-09-17 | [[../conceptos/filtro-de-kalman\|Derivación de la ganancia de Kalman K(k)]] | El material no presenta la derivación completa (deriva la traza de la covarianza e iguala a cero); vale la pena repasarla a mano una vez, en vez de solo memorizar la fórmula |
| 2026-09-17 | [[../conceptos/minimos-cuadrados-recursivos\|RLS como caso particular del filtro de Kalman]] | Conexión conceptual clave entre M7 clase 3 y clase 5 (A=I, Qw=0, C=regresor variable) — fácil de perder de vista si se estudian las dos clases por separado |
| 2026-09-17 | [[../conceptos/observadores-de-estado\|Dualidad control/observación (fórmula de Ackermann transpuesta)]] | El truco `acker(G',C',polos)'` en MATLAB es fácil de aplicar mecánicamente sin entender por qué observar (G,C) equivale a controlar (Gᵀ,Cᵀ) |
| 2026-09-17 | [[../conceptos/validacion-de-modelos\|FIT% en simulación vs. predicción a un paso]] | Son pruebas de exigencia muy distinta (la simulación acumula error, la predicción se "reinicia" con el dato real en cada paso) y es común confundirlas al leer un reporte de `compare()` |
| 2026-09-17 | [[../conceptos/calidad-del-modelo-y-diseno-experimental\|Por qué la varianza del estimador LS decae como 1/N (√N en la desviación estándar)]] | Resultado abstracto (Pₙ≈λR̄⁻¹/N) que conviene reconciliar con la simulación Monte Carlo de la estimación de resistencia (M7 clase 3) para que deje de sentirse "solo álgebra" |
| 2026-09-17 | [[../conceptos/sistemas-lti-discretos\|Por qué la frecuencia discreta se "enrolla" cada 2π]] | Diferencia contraintuitiva entre tiempo continuo y discreto (ω y ω+2π son indistinguibles) que sostiene por qué H(e^jω) siempre es periódica — fácil de aceptar sin entender de verdad |

## Plan de repaso de M8 (ot-lab), iniciado el 2026-10-07

El usuario pidió repasar **desde el principio** todas las prácticas de M8 (Taller 1 y Taller 5 con su bloque extra, el script `modbus_reg.py` y el laboratorio de la tesis): siente que se le han mezclado tras tres semanas de trabajo. Formato acordado: cada bloque tiene (1) la idea en pocas líneas, (2) algo que el usuario ejecuta él mismo en la terminal y (3) tres preguntas de comprobación; se corrige lo que falle antes de pasar al siguiente. Las sesiones pueden retomarse en el bloque que figure «en curso».

| Bloque | Tema | Páginas del wiki | Estado |
|---|---|---|---|
| 0 | El mapa de ot-lab: los 9 servicios y la cadena campo → control → SCADA → integración → seguridad | [[../entidades/banco-de-control-ot-lab]], [[../entidades/entorno-ot-lab-docker]] | **en curso** — falta que ejecute `docker compose -f docker-compose.windows.yml ps` y responda las 3 preguntas (orden de la cadena, cuál servicio es el señuelo, qué protocolo usa bróker) |
| 1 | Docker: imagen frente a contenedor, capas, redes `bridge`, DNS interno, Compose | [[../entidades/taller-1-docker]], [[../conceptos/contenedores-docker]] | pendiente |
| 2 | Modbus TCP: trama byte a byte, funciones, direccionamiento desde 0, sin seguridad, retos de bits y palabras | [[../conceptos/protocolos-modbus-opcua-practica]], [[../entidades/taller-5-practicas-guiadas-otlab]] | pendiente |
| 3 | OPC UA: árbol de nodos, permisos por nodo, cifrado visible en la captura | [[../conceptos/protocolos-modbus-opcua-practica]] | pendiente |
| 4 | SCADA con Ignition: dispositivo → servidor OPC UA interno → tag → pantalla | [[../entidades/taller-5-practicas-guiadas-otlab]] | pendiente |
| 5 | Wireshark y `nmap`: leer una captura, el sondeo de cada cliente, el NAT de Docker | [[../conceptos/seguridad-en-redes-ot]], [[../entidades/taller-5-practicas-guiadas-otlab]] | pendiente |
| 6 | Honeypot Conpot: ataque simulado y correlación byte a byte con el registro | [[../conceptos/seguridad-en-redes-ot]] | pendiente |
| 7 | Node-RED, MQTT y FUXA: publicar/suscribir, la cadena OPC UA → MQTT | [[../conceptos/mqtt-publicar-suscribir]] | pendiente |
| 8 | Aportes propios: `modbus_reg.py` y el laboratorio `synchrocity-lab` de la tesis | [[../entidades/taller-5-practicas-guiadas-otlab]], [`tesis/synchrocity-lab/README.md`](<../../tesis/synchrocity-lab/README.md>) | pendiente |
