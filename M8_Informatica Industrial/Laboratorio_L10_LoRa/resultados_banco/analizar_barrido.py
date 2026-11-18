import json, statistics as st, sys, csv
raw = json.load(open(sys.argv[1]))
ev = [e for e in raw["eventos"] if "error" not in e and e.get("fcnt") is not None]
vent = [v for v in raw["ventanas"] if "error" not in v]
rows = []
for fase in ("sf7", "sf9"):
    vs = [v for v in vent if v["fase"] == fase]
    if not vs:
        continue
    t_a = vs[0]["t_ini"] - 20
    t_b = vs[-1]["t_fin"] + 10
    # eventos de la fase, por fcnt (sin duplicados)
    fase_ev = {}
    for e in ev:
        if t_a <= e["t"] <= t_b:
            fase_ev.setdefault(e["fcnt"], e)
    for v in vs:
        ns = [t["n"] for t in v["tx"]]
        fc = {n - 1 for n in ns}                      # TX n lleva FCnt n-1
        rec = [fase_ev[f] for f in sorted(fc) if f in fase_ev]
        rs = [e["rssi"] for e in rec]
        sn = [e["snr"] for e in rec]
        rows.append({
            "fase": fase, "DR": v["dr"], "pos": v["pos"], "n_primero": min(ns), "n_ultimo": max(ns),
            "enviados": len(ns), "recibidos": len(rec),
            "PDR_%": round(100 * len(rec) / len(ns), 1),
            "perdidos_fcnt": ",".join(str(f) for f in sorted(fc) if f not in fase_ev),
            "rssi_medio": round(st.mean(rs), 1) if rs else None,
            "rssi_min": min(rs) if rs else None, "rssi_max": max(rs) if rs else None,
            "rssi_desv": round(st.pstdev(rs), 1) if len(rs) > 1 else None,
            "snr_medio": round(st.mean(sn), 1) if sn else None,
            "snr_min": min(sn) if sn else None, "snr_max": max(sn) if sn else None,
            "sf_visto": "/".join(map(str, sorted({e["sf"] for e in rec}))),
            "canales": "/".join(map(str, sorted({e["canal"] for e in rec if e["canal"] is not None}))),
            "intervalo_s": v["intervalo_s"],
        })
w = csv.DictWriter(open(sys.argv[2], "w", newline="", encoding="utf-8"), fieldnames=list(rows[0].keys()))
w.writeheader(); w.writerows(rows)
for r in rows:
    print({k: r[k] for k in ("fase", "pos", "n_primero", "n_ultimo", "enviados", "recibidos", "PDR_%", "perdidos_fcnt",
                              "rssi_medio", "rssi_min", "rssi_max", "snr_medio", "snr_min", "snr_max", "sf_visto")})
g = raw.get("pasarela", {})
toa = {}
for t in g.get("tramas", []):
    if t.get("dir") == "subida" and "UnconfirmedDataUp" in t.get("tipo", ""):
        toa.setdefault(t["datr"], set()).add(t["toa_ms"])
print("ToA pasarela:", {k: sorted(v) for k, v in toa.items()})
print("fcnt observados por fase:",
      {f: (min(e["fcnt"] for e in ev if e["t"] > vv[0]["t_ini"] - 20 and e["t"] < vv[-1]["t_fin"] + 10),
           max(e["fcnt"] for e in ev if e["t"] > vv[0]["t_ini"] - 20 and e["t"] < vv[-1]["t_fin"] + 10))
       for f in ("sf7", "sf9") for vv in [[v for v in vent if v["fase"] == f]]})
