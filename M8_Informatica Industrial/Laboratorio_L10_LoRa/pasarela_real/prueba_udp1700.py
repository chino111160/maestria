"""Comprueba que el puente de pasarelas responde en UDP 1700: envia un PUSH_DATA de Semtech con una pasarela
FALSA (EUI 0000000000000001) y espera el PUSH_ACK. Uso:  python prueba_udp1700.py [ip] [puerto]
Desde el propio PC prueba Docker; desde OTRO equipo de la LAN prueba ademas el cortafuegos de Windows."""
import json, os, socket, sys
ip = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
puerto = int(sys.argv[2]) if len(sys.argv) > 2 else 1700
token = os.urandom(2)
paquete = bytes([2]) + token + bytes([0]) + bytes.fromhex("0000000000000001") + json.dumps({"stat": {"rxnb": 0}}).encode()
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(3)
s.sendto(paquete, (ip, puerto))
try:
    r, _ = s.recvfrom(64)
    ok = len(r) >= 4 and r[0] == 2 and r[1:3] == token and r[3] == 1
    print("PUSH_ACK recibido de %s:%d -> el puente responde" % (ip, puerto) if ok else "respuesta inesperada: %r" % r)
    sys.exit(0 if ok else 1)
except socket.timeout:
    print("Sin respuesta de %s:%d en 3 s: puerto no publicado, cortafuegos o IP equivocada" % (ip, puerto)); sys.exit(1)
