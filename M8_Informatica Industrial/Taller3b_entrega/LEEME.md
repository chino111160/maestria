# Taller 3b (en el PDF «Taller 6»): integración de los PLC físicos

Todo el material de esta práctica está en esta carpeta: la guía (`Taller3_PLC_fisicos_INI.pdf`, 35 láminas), la plantilla del informe (`informe_ieee/`), el plan para el laboratorio (`PLAN_laboratorio.md`), los dos programas de partida (`firmware/`, copiados de la guía y **sin probar en placa**), la carpeta `evidencias/` y este archivo. Resumen en el wiki: `wiki/entidades/taller-6-plc-fisicos.md`.

## Estado (2026-11-18)

| Qué | Estado |
|---|---|
| Lectura de la guía y resumen en el wiki | Hecho |
| Práctica con el hardware (Controllino, ESP32 PLC 14, red `192.168.10.0/24`) | **No hecha** |
| Ejercicios E8–E14 | **No hechos** |
| Plantilla del informe (`informe_ieee/Informe_Taller3b_PLC_IEEE.tex`, 3 págs.) | Hecha, **sin datos**: todo lo que falta lleva la marca roja `[POR MEDIR: …]` |
| Informe entregado en la web | No (la tarjeta «Taller 3b» no tiene fecha límite) |

Regla: no se rellena ningún valor con lo que «debería salir» según la guía. Las cifras esperadas están en la columna «Esperado según la guía» y la columna «Medido» solo se llena con datos propios.

## Antes de ir al laboratorio

- Equipo: Controllino (¿MAXI, MEGA o MINI?), ESP32 PLC 14, fuente de 24 V, switch (¿gestionable?), adaptador USB-Ethernet, adaptador USB-RS485, dos resistencias de 120 ohmios, cables.
- Programas: Arduino IDE con las placas de Controllino y de Industrial Shields, librerías `ArduinoModbus`, `Ethernet` y Tools40 (la primera compilación del ESP32 descarga la toolchain: lanzarla al inicio), `mbpoll`, Wireshark, `pymodbus`, el laboratorio `ot-lab` en marcha.
- Si hay MQTT con TLS: generar antes la CA y el certificado con `openssl` (cuesta unos 10 minutos).
- Preguntar al docente: fecha de entrega, si el banco virtual vale como alternativa, y dónde se entregan los `.pcap` (la tarjeta solo admite un PDF de hasta 15 MB).

## Hoja de evidencias (una por ejercicio)

Para cada ejercicio guardar en `evidencias/` (carpeta aún sin crear):

1. La captura `.pcapng` con el filtro de visualización guardado (nombre, tamaño y huella para citarla en el informe).
2. El pantallazo de Wireshark con los campos señalados.
3. Un párrafo de conclusiones con los números medidos.
4. El fragmento de configuración o de firmware que se tocó (no el archivo completo).

| Ej. | Qué hay que medir o hacer | Dato que no se debe olvidar |
|---|---|---|
| E8 | Sondeo simultáneo de `modbus-sim`, OpenPLC y Controllino; comparar `tcp.time_delta` | Los tres tiempos y el periodo de sondeo usado |
| E9 | Port mirroring frente a captura en la NIC del anfitrión | Qué ve cada una; requiere switch gestionable |
| E10 | Ethernet frente a WiFi con el mismo firmware: latencia, jitter y `tcp.analysis.retransmission`, con y sin interferencia | Cómo se generó la interferencia |
| E11 | Tiempo extra de la pasarela frente a consulta TCP directa | Escribir y leer de vuelta, para no medir la copia en caché |
| E12 | Regla `nftables` en FORWARD, solo TCP 502 desde Ignition; probar con `nmap` y con un intento de escritura desde otra red | El texto de la regla |
| E13 | Escritura no autorizada desde un tercer equipo y una regla de detección para códigos 5, 6, 15 y 16 | La alerta disparada |
| E14 | PUBLISH en claro (1883) y con TLS (8883) | Qué sigue visible con TLS (tamaño, periodicidad, SNI) |

Si un ejercicio no se puede hacer (por ejemplo, sin switch gestionable no hay E9), se deja escrito el motivo en el informe en vez de omitirlo.

## Al terminar

1. Quitar la marca «PLANTILLA SIN DATOS MEDIDOS» del encabezado y reemplazar cada `\pend{…}`.
2. Redactar el resumen (máximo 150 palabras) y al menos tres conclusiones con datos propios.
3. Compilar con `latexmk -pdf` en `informe_ieee/` y revisar que no queden marcas rojas.
4. Subir **un solo PDF** a la tarjeta «Taller 3b» de `pbarbecho.com/docencia/informatica-industrial/`. Antes de pulsar «Entregar informe», confirmarlo: la tarjeta no permite quitar una entrega, solo reemplazarla.
