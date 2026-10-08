#!/bin/bash
cd ~/ot-lab || exit 1
SCRIPT="/mnt/c/Users/chino/Documents/maestria/M8_Informatica Industrial/Taller_2_entrega/evidencias/tableros.py"
DEST="/mnt/c/Users/chino/Documents/maestria/M8_Informatica Industrial/Taller_2_entrega/capturas/tableros.pcap"

echo ">>> 1. Reiniciar el simulador (valores iniciales)"
docker compose -f docker-compose.windows.yml up -d --force-recreate modbus-sim
sleep 3

echo ">>> 2. Arrancar la captura en segundo plano (25 s)"
docker run --rm --net container:modbus-sim -v "$PWD":/out nicolaka/netshoot sh -c 'tshark -i eth0 -f "tcp port 5020" -a duration:25 -w /tmp/t.pcap && cp /tmp/t.pcap /out/tableros.pcap && chmod 644 /out/tableros.pcap' &
CAP=$!
sleep 6

echo ">>> 3. Ejecutar las 9 peticiones con la captura activa"
python3 "$SCRIPT"

echo ">>> 4. Esperar a que termine la captura"
wait $CAP
cp ~/ot-lab/tableros.pcap "$DEST" && echo ">>> Captura copiada a: $DEST"
