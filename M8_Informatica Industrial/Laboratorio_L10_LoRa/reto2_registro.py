"""Reto 2 del L10: registra los ascendentes de nodo-a y nodo-b de UN punto y anade una fila a tabla_reto2.csv.

Lee los eventos de aplicacion que ChirpStack publica en MQTT (application/+/device/+/event/up), los agrupa por DevEUI
y calcula, con los datos de la pasarela que los oyo: recibidos, perdidos (huecos en FCnt), RSSI y SNR medios.
Uso (el broker del compose l10 corre en un contenedor; por defecto se usa `docker exec <contenedor> mosquitto_sub`):
  python reto2_registro.py --punto "P1 junto a la pasarela (3 m)" --duracion 300 --a 0004A30B00AAAAAA --b 0004A30B00BBBBBB
Opciones utiles: --gw <GatewayEUI> (solo tramas oidas por la pasarela HT real, no por la virtual), --broker <contenedor>.
Los RSSI/SNR son los que mide la PASARELA al recibir al nodo (no los del nodo). No pegue el nodo a la antena (<1 m satura).
"""
import argparse, csv, json, os, statistics, subprocess, sys, time

CAMPOS = ["punto", "hora", "duracion_s", "nodo", "deveui", "gateway", "recibidos", "fcnt_min", "fcnt_max", "perdidos",
          "rssi_medio", "rssi_min", "rssi_max", "snr_medio", "dr"]


def leer_eventos(broker, duracion):
    """Devuelve la lista de eventos 'up' recibidos durante `duracion` s (dicts del JSON de ChirpStack)."""
    p = subprocess.Popen(["docker", "exec", broker, "mosquitto_sub", "-v", "-t", "application/+/device/+/event/up"],
                         stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    ev, t0 = [], time.time()
    import threading
    def leer():
        for ln in p.stdout:
            try:
                ev.append(json.loads(ln.split(" ", 1)[1]))
            except Exception:
                pass
    th = threading.Thread(target=leer, daemon=True); th.start()
    while time.time() - t0 < duracion:
        time.sleep(1)
    p.terminate()
    return ev


def resumir(eventos, deveuis, gw=None):
    """Una fila por nodo. Si hay varias pasarelas (real y virtual) y se da gw, usa el rxInfo de esa pasarela."""
    filas = {}
    for e in eventos:
        dev = (e.get("deviceInfo", {}).get("devEui") or "").upper()
        if dev not in deveuis:
            continue
        rx = [r for r in e.get("rxInfo", []) if not gw or r.get("gatewayId", "").lower() == gw.lower()]
        if not rx:
            continue
        filas.setdefault(dev, []).append((e.get("fCnt", 0), rx[0].get("rssi"), rx[0].get("snr"), e.get("dr"), rx[0].get("gatewayId")))
    out = {}
    for dev, v in filas.items():
        v = sorted(set(v), key=lambda x: x[0])
        f = [x[0] for x in v]
        rssi = [x[1] for x in v if x[1] is not None]
        snr = [x[2] for x in v if x[2] is not None]
        out[dev] = {"recibidos": len(v), "fcnt_min": f[0], "fcnt_max": f[-1], "perdidos": (f[-1] - f[0] + 1) - len(v),
                    "rssi_medio": round(statistics.mean(rssi), 1) if rssi else "", "rssi_min": min(rssi) if rssi else "",
                    "rssi_max": max(rssi) if rssi else "", "snr_medio": round(statistics.mean(snr), 1) if snr else "",
                    "dr": v[-1][3], "gateway": v[-1][4]}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--punto", required=True)
    ap.add_argument("--duracion", type=int, default=300, help="s de escucha (con INTERVALO_S=60 son ~5 envios por nodo en 5 min)")
    ap.add_argument("--a", required=True, help="DevEUI de nodo-a")
    ap.add_argument("--b", required=True, help="DevEUI de nodo-b")
    ap.add_argument("--gw", default=None)
    ap.add_argument("--broker", default="tab-broker", help="contenedor con mosquitto_sub")
    ap.add_argument("--salida", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "tabla_reto2.csv"))
    ap.add_argument("--entrada", default=None, help="en lugar de escuchar, leer un JSON con una lista de eventos (prueba del formato)")
    a = ap.parse_args()
    nodos = {a.a.upper(): "nodo-a", a.b.upper(): "nodo-b"}
    ev = json.load(open(a.entrada, encoding="utf-8")) if a.entrada else leer_eventos(a.broker, a.duracion)
    res = resumir(ev, set(nodos), a.gw)
    nuevo = not os.path.exists(a.salida)
    with open(a.salida, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        for dev, nombre in nodos.items():
            r = res.get(dev, {"recibidos": 0, "perdidos": "", "fcnt_min": "", "fcnt_max": ""})
            fila = {"punto": a.punto, "hora": time.strftime("%H:%M:%S"), "duracion_s": a.duracion, "nodo": nombre, "deveui": dev, **r}
            w.writerow({k: fila.get(k, "") for k in CAMPOS})
            print("%-7s %-34s recibidos=%s perdidos=%s RSSI=%s dBm SNR=%s dB" % (nombre, a.punto, r["recibidos"], r["perdidos"],
                  r.get("rssi_medio", ""), r.get("snr_medio", "")))
    print("anadido a", a.salida)
    if any(v.get("rssi_max", -999) != "" and v.get("rssi_max", -999) >= -30 for v in res.values()):
        print("AVISO: RSSI >= -30 dBm: el receptor satura (nodo demasiado cerca de la antena); esa medida no sirve.")


if __name__ == "__main__":
    main()
