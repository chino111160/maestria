# Practica 1 - Modbus TCP (Taller 5, Bloque 1)

## 1a - Script Python directo contra modbus-sim

Config "PLC del ejemplo" (lamina 21) en modbus/server.json: pulsador (DI), LED+ventilador (coils),
temp+CO (input registers), consigna+umbral (holding registers). Verificado FC01/02/03/04/05/06/15/16,
exactamente como predice la guia (ver evidencias/practica1a_salida.txt).

Reto de bits (lamina 24) y reto de palabras (lamina 25): ambos con prediccion de bytes confirmada
byte a byte (evidencias/practica1a_reto_bits_salida.txt, practica1a_reto_palabras_salida.txt).
Pregunta de cierre respondida con evidencia real: write_register(2,70000) y write_register(0,-5)
son rechazados por **pymodbus antes de enviar nada** ('H' format requires 0<=number<=65535) - el
esclavo nunca los ve. Escribir 5 valores desde HR3 (desbordando HR4 no declarado) SI se acepta sin
queja: Modbus no valida rangos en el servidor, solo el cliente puede autolimitarse.

## 1b - OpenPLC como maestro y esclavo a la vez

- Programa monito.st (lamina 28) subido y compilado sin errores (7 variables mapeadas).
- Modbus Server interno de OpenPLC: activo de fabrica en :502.
- Slave Device "ModbusSim" creado con el mapeo exacto de la lamina 27 (DI 0-1, Coils 0-1, Input Reg 0-1,
  Holding Read 0-1, Holding Write size 0).
- Confirmado en docker logs modbus-sim (DEBUG) que OpenPLC sondea cada ciclo con FC04 y FC03.
- Prueba dinamica 1: pulsador -> false en server.json => LED del simulador cambia solo a false
  (write-back real, no solo en memoria de OpenPLC).
- Prueba dinamica 2: CO subido a 900 (> umbral 800) => ventilador pasa a true en Monitoring Y en el
  coil real de modbus-sim.

## Incidente tecnico durante la practica

El primer intento de cambiar logLevel a DEBUG con  fallo con el
mismo error de bind-mount colgado de Docker Desktop/WSL2 ya documentado el 30-sep (ver
entidades/entorno-ot-lab-docker.md). Se resolvio igual:  en vez
de . Ademas, la pestana del navegador quedo pegada haciendo polling continuo a
/runtime_logs de OpenPLC (servidor Werkzeug de un solo hilo), bloqueando llamadas curl posteriores
hasta cerrar esa pestana - leccion para las siguientes practicas con apps web de un solo hilo.

## Entregable de este bloque

Las dos lecturas (antes/despues) de ambos retos, la respuesta a la pregunta de escritura fuera de
rango, y la cadena Modbus completa (esclavo simulado <-> OpenPLC maestro/esclavo) verificada en vivo.
