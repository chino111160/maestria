#!/usr/bin/env bash
# Las cuatro comprobaciones del Taller 1 (diapositiva 31) + MQTT y webs
cd ~/ot-lab
C="docker compose -f docker-compose.windows.yml"

echo "=== 1. Estado de los servicios ==="
$C ps --format 'table {{.Name}}\t{{.Status}}'

echo; echo "=== 2. Modbus (esperado [25, 72, 0]) ==="
docker run --rm --network ot-lab_ot-lab python:3.12-slim sh -c "pip -q install --root-user-action=ignore pymodbus 2>/dev/null && python -c \"
from pymodbus.client import ModbusTcpClient
c = ModbusTcpClient('172.28.0.30', port=5020)
if c.connect():
    print('REGISTROS:', c.read_holding_registers(address=0, count=3, device_id=1).registers)
    c.close()
else:
    print('SIN CONEXION')
\""

echo; echo "=== 3. OPC UA (Tanque1.Nivel entre 20 y 80) ==="
docker run --rm --network ot-lab_ot-lab python:3.12-slim sh -c "pip -q install --root-user-action=ignore asyncua 2>/dev/null && python -c \"
import asyncio
from asyncua import Client
async def main():
    async with Client('opc.tcp://172.28.0.21:4840/lab/') as c:
        ns = await c.get_namespace_index('http://lab.local')
        n = await c.nodes.objects.get_child([f'{ns}:Tanque1', f'{ns}:Nivel'])
        print('Valor Tanque1.Nivel:', await n.read_value())
asyncio.run(main())
\""

echo; echo "=== 4. Honeypot Conpot (web falsa S7-200) ==="
docker run --rm --network ot-lab_ot-lab curlimages/curl -s -L http://172.28.0.90:8800 | grep -i -m1 '<title>'

echo; echo "=== Extra: MQTT pub/sub por Mosquitto ==="
( docker exec mosquitto mosquitto_sub -h localhost -t ot/test -C 1 -W 10 & ) ; sleep 2
docker exec mosquitto mosquitto_pub -h localhost -t ot/test -m "hola ot-lab"; sleep 2

echo; echo "=== Extra: webs desde el host (codigo HTTP) ==="
for u in 8080 8088 1880 1881 10080; do
  printf "localhost:%-6s %s\n" "$u" "$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 10 http://localhost:$u)"
done
