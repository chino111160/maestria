"""Reto 2 / Parte IV del L10: registra los ascendentes de tus nodos en UN punto y anade una fila por nodo a tabla_reto2.csv.

Lee los eventos de aplicacion que ChirpStack publica en MQTT (application/<app>/device/<deveui>/event/up), los agrupa
por DevEUI y calcula, con los datos de la pasarela que los oyo: recibidos, perdidos (huecos en FCnt), RSSI y SNR.

Dos formas de escuchar:
  - Banco virtual (por defecto): `docker exec <contenedor> mosquitto_sub` dentro de la pila l10.
  - Broker remoto (ChirpStack compartido del laboratorio): --host 192.168.8.101 [--port 1883] [--usuario U]
    Se suscribe SOLO a los temas de tus DevEUI (no lee el trafico de los demas tenants).
    Necesita paho-mqtt (ya instalado en ..\\.venv). La clave del broker, si la hay, se pide por teclado y no se guarda.

Ejemplos:
  python reto2_registro.py --punto "P1 junto a la pasarela (3 m)" --duracion 420 --host 192.168.8.101 --a <DevEUI>
  python reto2_registro.py --punto "P1 ..." --duracion 300 --a 0004A30B00AAAAAA --b 0004A30B00BBBBBB --gw <GatewayEUI>

Mientras escucha imprime cada ascendente (FCnt, DR, RSSI, SNR) y guarda los eventos crudos (up y join) en
resultados/eventos/<fecha>_<punto>.jsonl: si algo falla en el resumen, los datos siguen ahi.
Los RSSI/SNR son los que mide la PASARELA al recibir al nodo (no los del nodo). No pegue el nodo a la antena (<1 m satura).
Modo remoto SIN PROBAR contra el broker del docente (2026-11-25): no se sabe si es accesible ni si pide usuario.
"""
import argparse, csv, json, os, re, statistics, subprocess, sys, threading, time

AQUI = os.path.dirname(os.path.abspath(__file__))
CAMPOS = ["punto", "hora", "duracion_s", "nodo", "deveui", "gateway", "recibidos", "fcnt_min", "fcnt_max", "perdidos",
          "rssi_medio", "rssi_min", "rssi_max", "snr_medio", "dr", "fuente"]


def _gw_de(e):
    rx = e.get("rxInfo") or []
    return rx[0] if rx else {}


def mostrar(e, nodos):
    """Linea en vivo por cada evento de tus nodos."""
    dev = (e.get("deviceInfo", {}).get("devEui") or "").upper()
    nombre = nodos.get(dev, dev)
    if "fCnt" in e or "rxInfo" in e:
        rx = _gw_de(e)
        obj = e.get("object") or {}
        extra = " ".join("%s=%s" % (k, v) for k, v in list(obj.items())[:4])
        print("%s %-7s up  FCnt=%-4s DR%s RSSI=%s SNR=%s %s" % (time.strftime("%H:%M:%S"), nombre, e.get("fCnt", 0),
              e.get("dr", "?"), rx.get("rssi", "?"), rx.get("snr", "?"), extra))
    else:
        print("%s %-7s join DevAddr=%s" % (time.strftime("%H:%M:%S"), nombre, e.get("devAddr", "?")))


def escuchar_docker(broker, duracion, al_llegar):
    p = subprocess.Popen(["docker", "exec", broker, "mosquitto_sub", "-v", "-t", "application/+/device/+/event/up"],
                         stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")

    def leer():
        for ln in p.stdout:
            try:
                tema, cuerpo = ln.split(" ", 1)
                al_llegar(tema, json.loads(cuerpo))
            except Exception:
                pass
    threading.Thread(target=leer, daemon=True).start()
    esperar(duracion)
    p.terminate()


def escuchar_remoto(host, port, usuario, deveuis, duracion, al_llegar):
    try:
        import paho.mqtt.client as mqtt
    except ImportError:
        sys.exit("Falta paho-mqtt: ..\\.venv\\Scripts\\python.exe -m pip install paho-mqtt")
    cli = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if usuario:
        import getpass
        cli.username_pw_set(usuario, getpass.getpass("Clave del broker para %s: " % usuario))
    temas = []
    for d in deveuis:
        for ev in ("up", "join"):
            temas.append(("application/+/device/%s/event/%s" % (d.lower(), ev), 0))

    def on_connect(c, ud, flags, rc, props=None):
        if getattr(rc, "is_failure", rc != 0):
            print("!!! El broker rechazo la conexion: %s (¿pide usuario? usa --usuario)" % rc)
            return
        c.subscribe(temas)
        print("Conectado a %s:%s, escuchando %d DevEUI durante %d s" % (host, port, len(deveuis), duracion))

    def on_message(c, ud, msg):
        try:
            al_llegar(msg.topic, json.loads(msg.payload.decode("utf-8", errors="replace")))
        except Exception as ex:
            print("evento ilegible en %s: %s" % (msg.topic, ex))

    def on_disconnect(c, ud, flags, rc, props=None):
        if getattr(rc, "is_failure", rc != 0):
            print("!!! Desconectado del broker (%s); paho reintenta solo" % rc)

    cli.on_connect, cli.on_message, cli.on_disconnect = on_connect, on_message, on_disconnect
    try:
        cli.connect(host, port, keepalive=30)
    except OSError as ex:
        sys.exit("No se pudo conectar a %s:%s (%s). ¿Estas en la red del laboratorio? ¿El docente abre el 1883?" % (host, port, ex))
    cli.loop_start()
    esperar(duracion)
    cli.loop_stop()
    cli.disconnect()


def esperar(duracion):
    t0 = time.time()
    try:
        while time.time() - t0 < duracion:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nCortado a los %d s; se resume lo recibido." % (time.time() - t0))


def resumir(eventos, deveuis, gw=None):
    """Una fila por nodo. Si hay varias pasarelas (real y virtual) y se da gw, usa el rxInfo de esa pasarela."""
    filas = {}
    for e in eventos:
        dev = (e.get("deviceInfo", {}).get("devEui") or "").upper()
        if dev not in deveuis or "rxInfo" not in e:
            continue
        rx = [r for r in e.get("rxInfo", []) if not gw or r.get("gatewayId", "").lower() == gw.lower()]
        if not rx:
            continue
        filas.setdefault(dev, []).append((e.get("fCnt", 0), rx[0].get("rssi"), rx[0].get("snr"), e.get("dr"), rx[0].get("gatewayId")))
    out = {}
    for dev, v in filas.items():
        v = sorted({x[0]: x for x in v}.values(), key=lambda x: x[0])   # un evento por FCnt
        f = [x[0] for x in v]
        rssi = [x[1] for x in v if x[1] is not None]
        snr = [x[2] for x in v if x[2] is not None]
        drs = sorted({x[3] for x in v if x[3] is not None})
        out[dev] = {"recibidos": len(v), "fcnt_min": f[0], "fcnt_max": f[-1], "perdidos": (f[-1] - f[0] + 1) - len(v),
                    "rssi_medio": round(statistics.mean(rssi), 1) if rssi else "", "rssi_min": min(rssi) if rssi else "",
                    "rssi_max": max(rssi) if rssi else "", "snr_medio": round(statistics.mean(snr), 1) if snr else "",
                    "dr": "/".join(str(d) for d in drs), "gateway": v[-1][4]}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--punto", required=True)
    ap.add_argument("--duracion", type=int, default=300, help="s de escucha (periodo 60 s + 0-20 s => ~4 envios en 5 min)")
    ap.add_argument("--a", required=True, help="DevEUI del primer nodo")
    ap.add_argument("--b", default=None, help="DevEUI del segundo nodo (opcional)")
    ap.add_argument("--gw", default=None, help="Gateway EUI: solo tramas oidas por esa pasarela")
    ap.add_argument("--host", default=None, help="broker MQTT remoto (p. ej. 192.168.8.101); sin esto usa docker exec")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--usuario", default=None, help="usuario del broker, si lo pide (la clave se pregunta)")
    ap.add_argument("--broker", default="tab-broker", help="contenedor con mosquitto_sub (modo banco)")
    ap.add_argument("--salida", default=os.path.join(AQUI, "tabla_reto2.csv"))
    ap.add_argument("--entrada", default=None, help="en vez de escuchar, leer un JSON (lista) o JSONL de eventos")
    a = ap.parse_args()

    nodos = {a.a.upper(): "nodo-a"}
    if a.b:
        nodos[a.b.upper()] = "nodo-b"

    eventos = []
    if a.entrada:
        with open(a.entrada, encoding="utf-8") as f:
            txt = f.read().strip()
        eventos = json.loads(txt) if txt.startswith("[") else [json.loads(l) for l in txt.splitlines() if l.strip()]
        fuente = "archivo"
    else:
        os.makedirs(os.path.join(AQUI, "resultados", "eventos"), exist_ok=True)
        limpio = re.sub(r"[^A-Za-z0-9]+", "_", a.punto).strip("_")[:40]
        ruta_crudo = os.path.join(AQUI, "resultados", "eventos", "%s_%s.jsonl" % (time.strftime("%Y%m%d_%H%M%S"), limpio))
        crudo = {}          # el archivo se abre con el primer evento: si no llega nada, no queda un archivo vacio
        cerrojo = threading.Lock()

        def al_llegar(tema, e):
            dev = (e.get("deviceInfo", {}).get("devEui") or "").upper()
            if dev not in nodos:
                return
            with cerrojo:
                eventos.append(e)
                if "f" not in crudo:
                    crudo["f"] = open(ruta_crudo, "a", encoding="utf-8", buffering=1)
                crudo["f"].write(json.dumps({"tema": tema, "punto": a.punto, "pc_hora": time.strftime("%Y-%m-%d %H:%M:%S"),
                                          "evento": e}, ensure_ascii=False) + "\n")
            mostrar(e, nodos)

        if a.host:
            escuchar_remoto(a.host, a.port, a.usuario, list(nodos), a.duracion, al_llegar)
            fuente = "mqtt %s" % a.host
        else:
            escuchar_docker(a.broker, a.duracion, al_llegar)
            fuente = "docker %s" % a.broker
        if "f" in crudo:
            crudo["f"].close()
            print("eventos crudos en", ruta_crudo)
        else:
            print("AVISO: no llego ningun evento de tus nodos. ¿Nodo unido? ¿DevEUI bien escrito? ¿Broker correcto?")

    eventos = [x.get("evento", x) for x in eventos]   # acepta tambien el formato del .jsonl crudo
    res = resumir(eventos, set(nodos), a.gw)
    nuevo = not os.path.exists(a.salida)
    with open(a.salida, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        for dev, nombre in nodos.items():
            r = res.get(dev, {"recibidos": 0, "perdidos": "", "fcnt_min": "", "fcnt_max": ""})
            fila = {"punto": a.punto, "hora": time.strftime("%H:%M:%S"), "duracion_s": a.duracion, "nodo": nombre,
                    "deveui": dev, "fuente": fuente, **r}
            w.writerow({k: fila.get(k, "") for k in CAMPOS})
            print("%-7s %-34s recibidos=%s perdidos=%s RSSI=%s dBm SNR=%s dB DR=%s" % (nombre, a.punto, r["recibidos"],
                  r["perdidos"], r.get("rssi_medio", ""), r.get("snr_medio", ""), r.get("dr", "")))
    print("anadido a", a.salida)
    if any(v.get("rssi_max", "") != "" and v["rssi_max"] >= -30 for v in res.values()):
        print("AVISO: RSSI >= -30 dBm: el receptor satura (nodo demasiado cerca de la antena); esa medida no sirve.")
    if any("/" in str(v.get("dr", "")) for v in res.values()):
        print("AVISO: el DR cambio durante la medida (¿ADR encendido?). Fija el DR con 'dr <n>' y repite el punto.")


if __name__ == "__main__":
    main()
