# Reto: captura completa de coils y registros en Wireshark (Taller 5, Bloque 1, lámina 32 de la web)

Fecha: 2026-10-07. Las nueve peticiones de los dos tableros (bits y palabras), en una sola sesión de Python, con la captura activa. Para cada una: FC, dónde van los datos, PDU tal como la resalta Wireshark y valor interpretado.

## Montaje

- `modbus/server.json` con los dos tableros a la vez (copia previa en `server.json.antes-captura-tableros`): `discreteInput {1:T,2:F,3:F,4:T}`, `coils {1:T,2:F,3:F,4:F,5:F}`, `inputRegister {1:235,2:480,3:612,4:1013}`, `holdingRegister {1:260,2:500,3:800,4:40,5:0}`, `initializeUndefinedRegisters: true`. Las claves empiezan en 1 y las lecturas desde la dirección 0 (el desfase de uno de siempre).
- OpenPLC con el programa `monito` en *Stopped* (si corre, reescribe coils cada 100 ms).
- `evidencias/tableros.py`: las 9 peticiones en una sola conexión TCP, con `pymodbus` 3.15 (`device_id=1`).
- `evidencias/capturar_tableros.sh`: recrea `modbus-sim` (valores iniciales), arranca `tshark` en segundo plano dentro del espacio de red de `modbus-sim` (25 s), ejecuta `tableros.py`, espera y copia la captura.
- Captura: `capturas/tableros.pcap` (140 paquetes) y `capturas/tableros.pcapng` (la misma, guardada desde Wireshark). Decode As: TCP 5020 → Modbus/TCP. Filtro: `mbtcp && ip.addr==172.28.0.1` (18 paquetes; el resto es el sondeo de Ignition, FUXA y Node-RED).

## Tabla (una fila por petición)

| N.º | Petición (pymodbus) | FC | Datos en | PDU Query | PDU Response | Valor |
|---|---|---|---|---|---|---|
| 1 | `read_discrete_inputs(0, 4)` | 02 | Response | `02 00 00 00 04` | `02 01 09` | `[1,0,0,1]` |
| 2 | `read_coils(0, 5)` | 01 | Response | `01 00 00 00 05` | `01 01 01` | `[1,0,0,0,0]` |
| 3 | `write_coil(3, True)` | 05 | Query | `05 00 03 ff 00` | `05 00 03 ff 00` (eco) | coil 3 = ON |
| 4 | `write_coils(0, [F,T,T,F,T])` | 15 | Query | `0f 00 00 00 05 01 16` | `0f 00 00 00 05` | `[0,1,1,0,1]` |
| 5 | `read_input_registers(0, 4)` | 04 | Response | `04 00 00 00 04` | `04 08 00eb 01e0 0264 03f5` | `[235,480,612,1013]` |
| 6 | `read_holding_registers(0, 5)` | 03 | Response | `03 00 00 00 05` | `03 0a 0104 01f4 0320 0028 0000` | `[260,500,800,40,0]` |
| 7 | `write_register(3, 75)` | 06 | Query | `06 00 03 00 4b` | `06 00 03 00 4b` (eco) | HR3 = 75 |
| 8 | `write_registers(0, [240,550,1000,60,1])` | 16 | Query | `10 00 00 00 05 0a 00f0 0226 03e8 003c 0001` | `10 00 00 00 05` | HR0..4 = `[240,550,1000,60,1]` |
| 9 | `write_registers(3, [1,2,3,4,5])` | 16 | Query | `10 00 03 00 05 0a 0001 0002 0003 0004 0005` | `10 00 03 00 05` | HR3..7 = `[1,2,3,4,5]`, **sin excepción** |

Paquetes: los pares ocupan los números 36 a 55 de la captura (Query y Response de cada fila, en orden).

## Respuestas a las preguntas de la lámina

- **Fila 9, ¿excepción?** No: la Response empieza con `10` (FC 16), no con `90` (16 + 128). Escribe los registros 3 a 7 aunque el tablero solo declara del 0 al 4, porque `initializeUndefinedRegisters: true` hace que el simulador cree (con valor cero) los registros no declarados. Un servidor de prueba sin esa propiedad respondió a la misma petición con `function_code=144` (0x90) y excepción 2 (dirección ilegal). Que se rechace o no es decisión del dispositivo; Modbus no valida rangos.
- **Statistics → Conversations (TCP):** una sola conexión de la sesión, `172.28.0.1:36278 ↔ 172.28.0.30:5020`, 26 paquetes en 4,9 ms. Las otras tres son los clientes de fondo (`.50`, `.51`, `.52`). El origen es `172.28.0.1` (la puerta de enlace del bridge), no la IP real, por el NAT de Docker.
- **Transaction ID:** avanza de uno en uno (1 a 9), uno por petición dentro de la conexión; cada Response repite el ID de su Query.

## Reglas para leer los bytes

- Cabecera MBAP = 7 bytes (Transaction ID 2, Protocol ID 2, Length 2, Unit ID 1); el resto es la PDU. `PDU = Length − 1` y `Len de TCP = 7 + PDU`.
- Lecturas: la Query mide 5 bytes y los datos viajan en la Response (`FC + byte count + datos`). Los bits van empaquetados con el primero en el bit menos significativo y se rellena con ceros hasta completar bytes.
- Escritura simple (FC 05/06): Query y Response miden 5 bytes y la respuesta es un eco. Un coil encendido es `FF00` y apagado `0000`.
- Escritura múltiple (FC 15/16): la Query lleva `FC + inicio + cantidad + byte count + datos`; la Response solo `FC + inicio + cantidad`. Los registros son enteros de 16 bits, byte alto primero.
- Excepción: `FC + 0x80` y un código de excepción (2 bytes).

## Incidentes del proceso

- Dos primeros intentos de captura sin éxito: el script se ejecutó **después** de que terminara la captura (una sola terminal, ocupada mientras `tshark` corría), y el archivo solo tenía el sondeo de Ignition, FUXA y Node-RED. Se resolvió con `capturar_tableros.sh`, que lanza la captura en segundo plano y ejecuta las peticiones con la captura ya escuchando.
- Las escrituras cambian los valores del simulador: para repetir hay que recrear `modbus-sim` (el script lo hace al inicio).

## Pendiente de entrega (lo hace el usuario en Wireshark)

Captura de pantalla con los 9 pares visibles y la columna Info legible, y el archivo `tableros.pcapng` (si se exporta solo los 18 paquetes con *Export Specified Packets → All displayed*, darle un nombre distinto para no sobrescribir la captura completa).
