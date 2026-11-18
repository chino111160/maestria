"""Reto 1 del L10: registro de 31 min con envio por excepcion.
Escenario SINTETICO de temperatura y nivel (no son datos de planta): se imponen A0 y A1 del Controllino
cada 5 s por la API del banco. Se capturan los eventos de ChirpStack y los TX del nodo."""
import json, math, random, re, subprocess, sys, threading, time, urllib.request, datetime

PORTAL = "http://localhost:8090"
SCR = "."
SALIDA = sys.argv[1]
DUR, PASO = 1860, 5
random.seed(1)


def rampa(t, t0, t1, d):
    return 0.0 if t <= t0 else (d if t >= t1 else d * (t - t0) / (t1 - t0))


def temp(t):
    return (21 + 0.8 * math.sin(2 * math.pi * t / 1200) + rampa(t, 360, 480, 4) + rampa(t, 900, 1020, -3)
            + rampa(t, 1380, 1500, 10) + rampa(t, 1700, 1760, -5))


def nivel(t):
    return 55 - 0.004 * t + rampa(t, 1100, 1160, -35) + rampa(t, 1400, 1460, 30)


def cuentas(T, N):
    c = lambda x: max(0, min(1023, int(round(x * 10.23))))
    return c(T), c(N)


def post(path, data=b"", ctype=None):
    req = urllib.request.Request(PORTAL + path, data=data, method="POST")
    if ctype:
        req.add_header("Content-Type", ctype)
    return urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")


def poner(a0, a1):
    d = json.dumps({"ordenes": [["t1.controllino", {"cmd": "analogica", "i": 0, "v": a0}],
                                ["t1.controllino", {"cmd": "analogica", "i": 1, "v": a1}]]}).encode()
    return post("/api/montar", d, "application/json")


eventos, serie = [], []
stop = False


def capturar():
    pr = subprocess.Popen(["docker", "exec", "tab-broker", "mosquitto_sub", "-v", "-t",
                           "application/+/device/+/event/up"], stdout=subprocess.PIPE, text=True,
                          encoding="utf-8", errors="replace")
    for ln in pr.stdout:
        if stop:
            break
        try:
            _, js = ln.split(" ", 1)
            d = json.loads(js)
            rx = d["rxInfo"][0]
            eventos.append({"t": time.time(), "fcnt": d.get("fCnt"), "dr": d.get("dr"), "rssi": rx.get("rssi"),
                            "snr": rx.get("snr"), "obj": d.get("object")})
        except Exception as e:  # noqa
            eventos.append({"t": time.time(), "error": str(e)})


def logs_desde(t_epoch):
    iso = datetime.datetime.fromtimestamp(t_epoch - 1, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = subprocess.run(["docker", "logs", "--timestamps", "--since", iso, "tab1-esp32plc"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout + r.stderr).splitlines()


threading.Thread(target=capturar, daemon=True).start()
time.sleep(2)
a0, a1 = cuentas(temp(0), nivel(0))
poner(a0, a1)
t_sub = time.time()
r = post("/api/subir?equipo=t1.esp32plc&nombre=esp32plc_l10_excepcion.ino",
         open(rf"{SCR}\excepcion_con_claves.ino", "rb").read())
print("subido:", r[:70].replace("\n", " "), flush=True)
while not any("Union completada" in ln for ln in logs_desde(t_sub)):
    time.sleep(3)
t0 = time.time()
print("unido; escenario empieza", flush=True)
t = 0.0
while t <= DUR:
    T, N = temp(t) + random.gauss(0, 0.1), nivel(t) + random.gauss(0, 0.1)
    a0, a1 = cuentas(T, N)
    poner(a0, a1)
    serie.append({"t": round(t, 1), "T": round(T, 2), "N": round(N, 2), "a0": a0, "a1": a1})
    t += PASO
    espera = t0 + t - time.time()
    if espera > 0:
        time.sleep(espera)
    if int(t) % 300 == 0:
        print("t=%d s" % t, flush=True)
tx = []
for ln in logs_desde(t_sub):
    m = re.match(r"(\S+)\s+.*TX (\d+) motivo=(\w) T=(\S+) N=(\S+) aT=(\d) aN=(\d) (\w+)", ln)
    if m:
        ts = datetime.datetime.fromisoformat(m.group(1)[:26] + "+00:00").timestamp()
        tx.append({"t": ts, "t_rel": round(ts - t0, 1), "n": int(m.group(2)), "motivo": m.group(3),
                   "T": m.group(4), "N": m.group(5), "aT": int(m.group(6)), "aN": int(m.group(7)), "est": m.group(8)})
stop = True
json.dump({"t0": t0, "serie": serie, "tx": tx, "eventos": eventos}, open(SALIDA, "w"), indent=1)
print("FIN", len(tx), "TX", flush=True)
