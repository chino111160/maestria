"""API externa simulada: hace de proveedor de una capa de trafico.

Devuelve el flujo por segmento en SU propio formato (vehiculos por hora, nombres de
interseccion en mayusculas con barra), distinto del esquema de SynchroCity. Traducirlo
es el trabajo de la pasarela Node-RED.

POST /admin/modo con cuerpo "503" o "ok" permite simular que el proveedor falla.
"""
import json
import random
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import modelo

SEGMENTOS = [
    {"segmento": "AV-AMERICAS-N", "interseccion_ref": "AMERICAS/ORDONEZ", "id": "americas-ordonez"},
    {"segmento": "HC-GRAN-COLOMBIA", "interseccion_ref": "HUAYNA CAPAC/GRAN COLOMBIA", "id": "huayna-capac"},
]
RUIDO_VEH_MIN = 3.0
estado = {"modo": "ok"}
cerrojo = threading.Lock()


def nivel(vph):
    return "alto" if vph > 1500 else "medio" if vph > 1100 else "bajo"


class Manejador(BaseHTTPRequestHandler):
    def responder(self, codigo, cuerpo):
        datos = json.dumps(cuerpo).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        with cerrojo:
            modo = estado["modo"]
        if self.path == "/v1/segmentos":
            if modo == "503":
                return self.responder(503, {"error": "servicio no disponible"})
            segmentos = []
            for s in SEGMENTOS:
                vph = round(max(0.0, modelo.flujo_real(s["id"]) + random.gauss(0, RUIDO_VEH_MIN)) * 60)
                segmentos.append({"segmento": s["segmento"], "interseccion_ref": s["interseccion_ref"],
                                  "vph": vph, "nivel": nivel(vph)})
            return self.responder(200, {
                "proveedor": "mapa-demo",
                "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "segmentos": segmentos,
            })
        self.responder(404, {"error": "no existe"})

    def do_POST(self):
        if self.path != "/admin/modo":
            return self.responder(404, {"error": "no existe"})
        largo = int(self.headers.get("Content-Length", 0))
        valor = self.rfile.read(largo).decode().strip()
        if valor not in ("ok", "503"):
            return self.responder(400, {"error": "use ok o 503"})
        with cerrojo:
            estado["modo"] = valor
        self.responder(200, {"modo": valor})

    def log_message(self, formato, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8080), Manejador).serve_forever()
