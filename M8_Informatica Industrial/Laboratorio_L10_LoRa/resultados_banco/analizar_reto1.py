import csv, json, sys

raw = json.load(open(sys.argv[1]))
serie, tx = raw["serie"], raw["tx"]
VENT = 1800.0
TAIRE = 0.3707            # s, 22 B en DR0 (SF10/125 kHz)
CPILA, ITX, IRX, IREP = 2400.0, 124.0, 14.0, 0.010   # mAh, mA, mA, mA (10 uA)
TRX = 0.2                 # s: dos ventanas RX de 100 ms


def alarmas(T, N):
    return (T < 5 or T > 30, N < 20 or N > 90)


# --- regla por excepcion aplicada a la serie impuesta (referencia teorica, muestreo de 5 s, sin separacion minima)
def excepcion_ideal(serie, sep=0.0):
    ev, ref = [], None
    ult = None
    for s in serie:
        if s["t"] > VENT:
            break
        T, N = round(s["a0"] * 1000 // 1023) / 10, round(s["a1"] * 1000 // 1023) / 10
        a = alarmas(T, N)
        mot = None
        if ref is None:
            mot = "I"
        elif a != ref[2]:
            mot = "A"
        elif abs(T - ref[0]) >= 2.0 - 1e-9:
            mot = "T"
        elif abs(N - ref[1]) >= 2.0 - 1e-9:
            mot = "N"
        if mot and (ult is None or s["t"] - ult >= sep):
            ev.append((s["t"], mot))
            ref, ult = (T, N, a), s["t"]
    return ev


ideal = excepcion_ideal(serie, 0.0)
ideal40 = excepcion_ideal(serie, 40.0)
nodo = [t for t in tx if 0 <= t["t_rel"] <= VENT]   # descarta el ultimo TX del programa anterior (t_rel < 0)
print("TX del nodo en 30 min:", len(nodo), "motivos:", "".join(t["motivo"] for t in nodo))
print("referencia teorica (sin separacion):", len(ideal), "".join(m for _, m in ideal))
print("referencia teorica (separacion 40 s):", len(ideal40), "".join(m for _, m in ideal40))
print("t_rel de cada TX:", [t["t_rel"] for t in nodo])
print("TX totales (31 min):", len(nodo), "ok:", sum(t["est"]=="ok" for t in nodo), "ok_dr1:", sum(t["est"]=="ok_dr1" for t in nodo), "fallo:", sum(t["est"]=="fallo" for t in nodo))
print("t ideal 40 s:", [round(t) for t,_ in ideal40])
print("aire real (s):", round(sum(0.2058 if t["est"]=="ok_dr1" else 0.3707 for t in nodo),2))

# eventos recibidos en ChirpStack
ev = [e for e in raw["eventos"] if "error" not in e and e.get("fcnt") is not None]
print("eventos de ChirpStack:", len(ev), "fcnt:", sorted({e["fcnt"] for e in ev})[:3], "...", max(e["fcnt"] for e in ev))

n30 = len(nodo)
politicas = []
for nombre, n_dia in (("cada 1 min", 1440), ("cada 10 min", 144),
                      ("por excepcion + latido (extrapolado x48, sin el inicial)", 48 * (n30 - 1)),
                      ("por excepcion + latido (extrapolado x48, tal cual)", 48 * n30)):
    aire = n_dia * TAIRE
    iprom = IREP + n_dia * (ITX * TAIRE + IRX * TRX) / 86400.0
    horas = CPILA / iprom
    politicas.append({"politica": nombre, "mensajes_30min": {1440: 30, 144: 3}.get(n_dia, n30), "mensajes_dia": n_dia,
                      "aire_s_dia": round(aire, 1), "ciclo_%": round(100 * aire / 86400, 3),
                      "cumple_1%": aire <= 864.0, "cumple_30s_dia": aire <= 30.0,
                      "I_prom_mA": round(iprom, 4), "autonomia_dias": round(horas / 24, 1),
                      "autonomia_anios": round(horas / 24 / 365, 2)})
w = csv.DictWriter(open(sys.argv[2], "w", newline="", encoding="utf-8"), fieldnames=list(politicas[0].keys()))
w.writeheader(); w.writerows(politicas)
for p in politicas:
    print(p)
print("max mensajes/dia al 1 %%: %.0f ; con 30 s/dia: %.0f" % (864 / TAIRE, 30 / TAIRE))
json.dump({"nodo": nodo, "ideal": ideal, "ideal40": ideal40}, open(sys.argv[3], "w"), indent=1)
