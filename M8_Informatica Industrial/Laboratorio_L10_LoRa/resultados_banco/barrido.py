"""Parte IV del L10: barrido SF (7, 9) x posicion (P1, P2, P3), 20 ascendentes por celda.
Orquesta el banco por su API, captura los eventos de ChirpStack del broker y los TX del nodo.
Salida: barrido_raw.json (eventos, TX, ventanas) en la carpeta de salida."""
import json, re, subprocess, sys, threading, time, urllib.request, datetime

PORTAL = "http://localhost:8090"
SCR = r"."   # carpeta con barrido_sf7.ino y barrido_sf9.ino (copias de esp32plc_l10_barrido.ino con las claves y el DR; no se versionan)
SALIDA = sys.argv[1]
N = 20
FASES = [("sf7", 3, 6), ("sf9", 1, 21)]          # nombre, DR, intervalo (s)
POS = ["P1", "P2", "P3"]

eventos, tx_log, ventanas, estados = [], [], [], []
stop = False


def post(path, data=b"", ctype=None):
    req = urllib.request.Request(PORTAL + path, data=data, method="POST")
    if ctype:
        req.add_header("Content-Type", ctype)
    return urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")


def poner_pos(p):
    d = json.dumps({"ordenes": [["t1.esp32plc", {"cmd": "lora", "pos": p}]]}).encode()
    return post("/api/montar", d, "application/json")


def capturar():
    pr = subprocess.Popen(["docker", "exec", "tab-broker", "mosquitto_sub", "-v", "-t",
                           "application/+/device/+/event/up"], stdout=subprocess.PIPE, text=True,
                          encoding="utf-8", errors="replace")
    for linea in pr.stdout:
        if stop:
            break
        t = time.time()
        try:
            _, js = linea.split(" ", 1)
            d = json.loads(js)
            rx = d["rxInfo"][0]
            mod = d["txInfo"]["modulation"]["lora"]
            eventos.append({"t": t, "fcnt": d.get("fCnt"), "dr": d.get("dr"), "rssi": rx.get("rssi"),
                            "snr": rx.get("snr"), "canal": rx.get("channel"),
                            "sf": mod["spreadingFactor"], "bw": mod["bandwidth"],
                            "freq": d["txInfo"]["frequency"], "obj": d.get("object")})
        except Exception as e:  # noqa
            eventos.append({"t": t, "error": str(e), "linea": linea[:200]})


def logs_desde(t_epoch):
    iso = datetime.datetime.fromtimestamp(t_epoch - 1, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = subprocess.run(["docker", "logs", "--timestamps", "--since", iso, "tab1-esp32plc"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout + r.stderr).splitlines()


def tx_desde(t_epoch):
    out = []
    for ln in logs_desde(t_epoch):
        m = re.match(r"(\S+)\s+.*TX (\d+) DR(\d) (\w+)", ln)
        if m:
            ts = datetime.datetime.fromisoformat(m.group(1)[:26] + "+00:00").timestamp()
            if ts >= t_epoch:
                out.append({"t": ts, "n": int(m.group(2)), "dr": int(m.group(3)), "est": m.group(4)})
    return out


def esperar_union(t_epoch, tmax=240):
    t0 = time.time()
    while time.time() - t0 < tmax:
        if any("Union completada; DR=" in ln for ln in logs_desde(t_epoch)):
            return True
        time.sleep(3)
    return False


threading.Thread(target=capturar, daemon=True).start()
time.sleep(2)

for nombre, dr, intervalo in FASES:
    poner_pos("P1")
    t_sub = time.time()
    src = open(rf"{SCR}\barrido_{nombre}.ino", "rb").read()
    r = post("/api/subir?equipo=t1.esp32plc&nombre=esp32plc_l10_barrido.ino", src)
    print(nombre, "subido:", r[:80].replace("\n", " "), flush=True)
    if not esperar_union(t_sub):
        print(nombre, "NO se unio", flush=True)
        ventanas.append({"fase": nombre, "error": "sin union"})
        continue
    print(nombre, "unido", flush=True)
    for p in POS:
        t_set = time.time()
        poner_pos(p)
        t_set = time.time()
        while True:
            tx = tx_desde(t_set)
            if len(tx) >= N:
                break
            time.sleep(1.5)
        time.sleep(4)                       # ventanas RX y llegada del evento del ultimo envio
        t_fin = time.time()
        tx = tx_desde(t_set)[:N]
        ventanas.append({"fase": nombre, "dr": dr, "pos": p, "intervalo_s": intervalo,
                         "t_ini": t_set, "t_fin": t_fin, "tx": tx})
        print(nombre, p, "TX", len(tx), "eventos totales", len(eventos), flush=True)
        json.dump({"eventos": eventos, "ventanas": ventanas}, open(SALIDA, "w"), indent=1)

# snapshot de la pasarela (tiempo en el aire y RSSI/SNR por trama)
try:
    g = json.load(urllib.request.urlopen(PORTAL + "/api/lora", timeout=30))
except Exception as e:  # noqa
    g = {"error": str(e)}
stop = True
json.dump({"eventos": eventos, "ventanas": ventanas, "pasarela": g}, open(SALIDA, "w"), indent=1)
poner_pos("P1")
print("FIN", flush=True)
