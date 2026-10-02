# Bloque extra — Comparativa de frecuencia de sondeo (Ignition vs. FUXA vs. Node-RED)

Fecha: 2026-10-02. Captura de 60 s del tráfico que llega a `modbus-sim` (172.28.0.30:5020) con los tres SCADA/gateways sondeando a la vez.

## Resultado

| Cliente | IP | Peticiones en 60 s | Periodo medio | Mín / Máx | Unit ID | Función |
|---|---|---|---|---|---|---|
| Ignition | 172.28.0.50 | 60 | 1.00 s | 1.00 / 1.00 | 0 | FC 3 |
| FUXA | 172.28.0.51 | 21 | 3.00 s | 3.00 / 3.00 | 1 | FC 3 |
| Node-RED | 172.28.0.52 | 6 | 10.00 s | 10.00 / 10.00 | 1 (config.) | FC 3 |
| OpenPLC | 172.28.0.10 | 0 | — | — | — | detenido ("Stop PLC") |

- Los tres mantienen **una sola conexión TCP** durante toda la captura (0 `SYN` en 60 s; 3 conversaciones TCP en total, una por cliente).
- El tráfico compuesto se repite cada **30 s** (mínimo común múltiplo de 1, 3 y 10): en los segundos 9 y 39 coinciden los tres clientes y se ven 6 paquetes Modbus (3 peticiones + 3 respuestas).
- Cada cliente lleva su propio contador de **Transaction ID** (Ignition ~10118 al inicio de la captura, FUXA ~41).
- 259 paquetes capturados = 173 Modbus (87 peticiones + 86 respuestas) + 86 de TCP (ACK).

## Archivos

- `capturas/sondeo_modbus_3_clientes.pcap` — captura original (259 paquetes).
- `capturas/sondeo_modbus_3_clientes_grafica.png` — gráfica por cliente + paquetes Modbus por segundo.

## Cómo se obtuvo

```bash
# captura de 60 s dentro del espacio de red de modbus-sim (tshark suelta privilegios: se escribe en /tmp y luego se copia)
docker run --rm --net container:modbus-sim -v "$PWD":/out nicolaka/netshoot sh -c 'tshark -i eth0 -f "tcp port 5020" -a duration:60 -w /tmp/s.pcap && cp /tmp/s.pcap /out/sondeo.pcap && chmod 644 /out/sondeo.pcap'

# peticiones por origen y función
docker run --rm -v "$PWD":/out nicolaka/netshoot tshark -r /out/sondeo.pcap -d tcp.port==5020,mbtcp -Y "mbtcp && ip.dst==172.28.0.30" -T fields -e ip.src -e modbus.func_code | sort | uniq -c

# conexiones TCP nuevas (SYN sin ACK): salida vacía = ninguna
docker run --rm -v "$PWD":/out nicolaka/netshoot tshark -r /out/sondeo.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==0" -T fields -e ip.src | sort | uniq -c
```

En Wireshark (Windows): `Analyze → Decode As… → TCP port 5020 → Modbus/TCP`, filtro `mbtcp`, `Statistics → I/O Graphs`.
La gráfica separada por cliente se generó con Python/matplotlib a partir de los mismos tiempos (la tabla de I/O Graphs de Wireshark resultó incómoda de editar).
