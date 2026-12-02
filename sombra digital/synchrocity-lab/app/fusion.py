"""Fusion ponderada por inversa de varianza con degradacion controlada.

Por cada interseccion: q = sum(w_k * q_k) / sum(w_k), con w_k = 1 / sigma_k^2.
Una fuente se excluye si esta "offline" (testamento o aviso) o si dejo de enviar datos.
"""
import json
import math
import os
import signal
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

import modelo

BROKER_HOST = os.getenv("BROKER_HOST", "mosquitto")
BROKER_PORT = int(os.getenv("BROKER_PORT", "1883"))
FUSION_PERIODO_S = float(os.getenv("FUSION_PERIODO_S", "5"))
TOLERANCIA_PERIODOS = float(os.getenv("TOLERANCIA_PERIODOS", "3"))

T_ESTADO_PROPIO = "synchrocity/v1/estado/fusion"
cerrojo = threading.Lock()
estado_fuentes = {}  # fuente_id -> "online" | "offline"
ultimos = {}  # (interseccion, fuente_id) -> ultima medicion recibida
errores = defaultdict(lambda: deque(maxlen=12))  # error % de la ultima ~minuto, por interseccion
detener = False


def al_terminar(*_):
    global detener
    detener = True


def al_conectar(cliente, userdata, flags, reason_code, properties):
    print(f"[fusion] conectado al broker ({reason_code})")
    cliente.subscribe([("synchrocity/v1/estado/+", 1), ("synchrocity/v1/+/+/conteo", 1)])
    cliente.publish(T_ESTADO_PROPIO, "online", qos=1, retain=True)


def al_mensaje(cliente, userdata, msg):
    partes = msg.topic.split("/")
    texto = msg.payload.decode()
    with cerrojo:
        if len(partes) == 4 and partes[2] == "estado":
            estado_fuentes[partes[3]] = texto
        elif len(partes) == 5 and partes[4] == "conteo":
            d = json.loads(texto)
            ultimos[(partes[2], d["fuente_id"])] = {
                "valor": d["flujo_veh_min"],
                "sigma": d["sigma"],
                "periodo": d["periodo_s"],
                "recibido": time.monotonic(),
            }


def fusionar(cliente):
    ahora = time.monotonic()
    with cerrojo:
        intersecciones = sorted({i for i, _ in ultimos})
        for inter in intersecciones:
            activas, caidas = [], []
            for (i, fuente_id), d in ultimos.items():
                if i != inter:
                    continue
                if estado_fuentes.get(fuente_id) == "offline":
                    caidas.append({"fuente_id": fuente_id, "motivo": "offline"})
                elif ahora - d["recibido"] > TOLERANCIA_PERIODOS * d["periodo"]:
                    caidas.append({"fuente_id": fuente_id, "motivo": "sin datos"})
                else:
                    activas.append((fuente_id, d["valor"], d["sigma"]))
            publicar(cliente, inter, activas, caidas)


def publicar(cliente, inter, activas, caidas):
    texto_caidas = ", ".join(f"{c['fuente_id']} ({c['motivo']})" for c in caidas) or "-"
    if not activas:
        print(f"[{inter}] SIN DATOS: no hay ninguna fuente activa | caidas: {texto_caidas}")
        resultado = {"estimado": None, "activas": [], "caidas": caidas}
    else:
        pesos = {f: 1.0 / (s * s) for f, _, s in activas}
        total = sum(pesos.values())
        estimado = sum(pesos[f] * v for f, v, _ in activas) / total
        sigma_fusion = math.sqrt(1.0 / total)
        verdad = modelo.flujo_real(inter)
        error = abs(estimado - verdad) / verdad * 100
        errores[inter].append(error)
        mape = sum(errores[inter]) / len(errores[inter])
        normalizados = {f: round(w / total, 3) for f, w in pesos.items()}
        texto_pesos = " ".join(f"{f}={w:.2f}" for f, w in normalizados.items())
        print(f"[{inter}] est={estimado:.2f} +-{sigma_fusion:.2f} | verdad={verdad:.2f} | "
              f"err={error:.1f}% (MAPE 1 min: {mape:.1f}%) | pesos: {texto_pesos} | caidas: {texto_caidas}")
        resultado = {
            "estimado": round(estimado, 2),
            "sigma_fusion": round(sigma_fusion, 3),
            "pesos": normalizados,
            "activas": [f for f, _, _ in activas],
            "caidas": caidas,
            "verdad_simulada": round(verdad, 2),
            "error_pct": round(error, 2),
        }
    resultado["interseccion"] = inter
    resultado["ts"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cliente.publish(f"synchrocity/v1/{inter}/fusion/estimado", json.dumps(resultado), qos=1, retain=True)


cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="fusion")
cliente.will_set(T_ESTADO_PROPIO, "offline", qos=1, retain=True)
cliente.on_connect = al_conectar
cliente.on_message = al_mensaje
cliente.reconnect_delay_set(1, 10)

while True:
    try:
        cliente.connect(BROKER_HOST, BROKER_PORT, keepalive=10)
        break
    except OSError as error:
        print(f"[fusion] broker no disponible ({error}); reintento en 2 s")
        time.sleep(2)

cliente.loop_start()
signal.signal(signal.SIGTERM, al_terminar)
signal.signal(signal.SIGINT, al_terminar)

proximo = time.monotonic() + FUSION_PERIODO_S
while not detener:
    if time.monotonic() >= proximo:
        fusionar(cliente)
        proximo += FUSION_PERIODO_S
    time.sleep(0.2)

cliente.publish(T_ESTADO_PROPIO, "offline", qos=1, retain=True).wait_for_publish(timeout=3)
cliente.disconnect()
cliente.loop_stop()
print("[fusion] cerrado de forma ordenada")
