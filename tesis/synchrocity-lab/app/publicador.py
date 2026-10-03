"""Fuente simulada de SynchroCity: publica el flujo de una o varias intersecciones por MQTT.

Se configura solo con variables de entorno, de modo que la misma imagen sirve para
una camara, para el historico de EMOV-EP o para la capa de trafico de un mapa.
"""
import json
import os
import random
import signal
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

import modelo

BROKER_HOST = os.getenv("BROKER_HOST", "mosquitto")
BROKER_PORT = int(os.getenv("BROKER_PORT", "1883"))
FUENTE_ID = os.environ["FUENTE_ID"]
TIPO = os.environ["TIPO"]  # vision | historico | capa
INTERSECCIONES = os.environ["INTERSECCIONES"].split(",")
PERIODO_S = float(os.getenv("PERIODO_S", "5"))
SIGMA = float(os.getenv("SIGMA", "1.0"))  # incertidumbre que la fuente declara
RUIDO = float(os.getenv("RUIDO", str(SIGMA)))  # ruido real con que se fabrica la medicion

T_ESTADO = f"synchrocity/v1/estado/{FUENTE_ID}"
detener = False


def al_terminar(*_):
    global detener
    detener = True


def medir(interseccion):
    base = modelo.flujo_historico(interseccion) if TIPO == "historico" else modelo.flujo_real(interseccion)
    return max(0.0, base + random.gauss(0, RUIDO))


def al_conectar(cliente, userdata, flags, reason_code, properties):
    print(f"[{FUENTE_ID}] conectado al broker ({reason_code})")
    cliente.publish(T_ESTADO, "online", qos=1, retain=True)


cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=FUENTE_ID)
# Testamento: el broker lo publica SOLO si la conexion se corta sin un DISCONNECT limpio
cliente.will_set(T_ESTADO, "offline", qos=1, retain=True)
cliente.on_connect = al_conectar
cliente.reconnect_delay_set(1, 10)

while True:
    try:
        cliente.connect(BROKER_HOST, BROKER_PORT, keepalive=10)
        break
    except OSError as error:
        print(f"[{FUENTE_ID}] broker no disponible ({error}); reintento en 2 s")
        time.sleep(2)

cliente.loop_start()
signal.signal(signal.SIGTERM, al_terminar)
signal.signal(signal.SIGINT, al_terminar)

proximo = time.monotonic()
while not detener:
    for interseccion in INTERSECCIONES:
        mensaje = {
            "fuente_id": FUENTE_ID,
            "tipo": TIPO,
            "interseccion": interseccion,
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "flujo_veh_min": round(medir(interseccion), 2),
            "sigma": SIGMA,
            "periodo_s": PERIODO_S,
        }
        cliente.publish(f"synchrocity/v1/{interseccion}/{TIPO}/conteo", json.dumps(mensaje), qos=1)
    proximo += PERIODO_S
    while not detener and time.monotonic() < proximo:
        time.sleep(0.2)

# Cierre ordenado (docker stop): al ser un DISCONNECT limpio el testamento NO se dispara,
# asi que el estado "offline" se publica a mano.
cliente.publish(T_ESTADO, "offline", qos=1, retain=True).wait_for_publish(timeout=3)
cliente.disconnect()
cliente.loop_stop()
print(f"[{FUENTE_ID}] cerrado de forma ordenada")
