r"""Prueba de distancia del L10 (28-nov-2026) sobre el ChirpStack del laboratorio (192.168.8.219:8081).

nodo2 (Heltec V3, 1051DBFFFE51B28C) en bateria, ADR OFF, DR0 = SF10/125 kHz, sub-banda 1; nodo1 (9C139EFFFEA07124)
fijo junto a la pasarela HT-M7603 como referencia (ADR ON). Tramas descargadas de la pestana «LoRaWAN frames» de
cada dispositivo (boton Download) y resumidas aqui; puntos y horas anotados por el usuario:
12h16 a 5 m, 12h17 a 20 m, 12h19 a 80 m, 12h20 a 200 m. A 5 m el nodo estaba en el mismo nivel (piso) que la
pasarela; a 20, 80 y 200 m, en un nivel diferente (sin linea de vista, con losa/estructura de por medio).
Uso: .venv\Scripts\python.exe resultados\prueba_distancia_219_20261128.py  -> escribe los dos CSV y la tabla.
"""
import csv, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
# hora, mtype, fcnt, freq_hz, sf, rssi_dbm, snr_db, canal, adr, frm_payload (solo uplinks de datos)
NODO2 = """12:24:42,19,902500000,10,-28,14.3,1,false,1000d002946b0b0e5a
12:22:23,17,903500000,10,-93,10.8,6,false,1000cc02856b0b0dcf
12:21:16,16,902500000,10,-105,3.8,1,false,1000ca02876b0b0d8c
12:20:04,15,903700000,10,-104,4.8,7,false,1000cc027c6b0b0d44
12:18:41,14,902900000,10,-97,9.5,3,false,1000d1027e6b0b0cf2
12:17:32,13,903100000,10,-64,14.3,4,false,1000d602816b0b0cad
12:16:17,12,903300000,10,-44,13.3,5,false,1000d8028a6b0b0c60
12:15:09,11,902300000,10,-22,14.3,0,false,1000de02936b0b0c1c
12:13:50,10,902700000,10,-31,8.8,2,false,1000e302846b0b0bcf
12:12:34,9,903500000,10,-50,5,6,false,1000df028a6b0b0b82
12:11:26,8,902300000,10,-33,14,0,false,1000e7027f6b0b0b3e
12:10:14,7,903100000,10,-27,13.3,4,false,1000ef02756b0b0af5
12:08:54,6,903700000,10,-93,-16.5,7,false,1000eb02686b0b0aa6
12:07:43,5,902700000,10,-28,10,2,false,1000f102776b0b0a5f
12:06:29,4,903700000,10,-35,14,7,false,1000f502706b0b0a14
12:05:24,3,902900000,10,-29,12.8,3,false,1000ed02696b0b09d4
12:04:22,2,903300000,10,-25,13.3,5,false,1000ea02736b0b0996
12:03:17,1,902500000,9,-25,12,1,false,1000ee026d6b0b0955
11:59:56,0,903100000,10,-22,12.8,4,true,1000f6025f00000041"""
NODO1 = """12:25:44,11,902300000,7,-42,13.8,0,true,10011602436b0b0e99
12:24:42,10,902900000,7,-41,13.5,3,true,10010e02446b0b0e5b
12:23:30,9,902500000,7,-42,14.5,1,true,100111024b6b0b0e13
12:22:15,8,903700000,7,-42,13.8,7,true,10011502486b0b0dc6
12:20:53,7,903500000,7,-42,14,6,true,100113023d6b0b0d76
12:19:43,6,903100000,7,-42,14,4,true,10011402476b0b0d2f
12:18:30,5,903300000,7,-42,14.3,5,true,10010e02556b0b0ce6
12:17:07,4,902700000,7,-42,10.5,2,true,10010e02466b0b0c94
12:15:56,3,903500000,7,-35,13.8,6,true,100109024a6b0b0c4d
12:14:36,2,903300000,7,-27,14.3,5,true,10010d02486b0b0bfc
12:13:14,1,902700000,7,-21,11.5,2,true,100107024c6b0b0baa
12:12:09,0,903000000,8,-21,15.8,8,true,1000ff024d00000011"""
NIVEL = {"5": "mismo nivel que la pasarela", "20": "nivel diferente", "80": "nivel diferente",
         "200": "nivel diferente"}
# punto de la prueba para cada FCnt de nodo2 (hora del usuario = llegada al punto)
PUNTO = {10: ("0", "junto a la pasarela (ya en bateria)"), 11: ("0", "salida"),
         12: ("5", "llegada 12h16"), 13: ("20", "llegada 12h17"),
         14: ("80", "trama 19 s antes de la llegada (12h19), ultimo tramo hacia 80 m"),
         15: ("200", "llegada 12h20"), 16: ("200", "en 200 m o inicio del regreso"),
         17: ("", "regreso"), 19: ("0", "de vuelta junto a la pasarela")}


def filas(texto, nodo):
    out = []
    for l in texto.splitlines():
        h, fc, fr, sf, rs, sn, ca, adr, pl = l.split(",")
        b = bytes.fromhex(pl)
        out.append({"nodo": nodo, "hora_local": "2026-11-28 " + h, "fcnt": int(fc), "freq_hz": int(fr), "sf": int(sf),
                    "rssi_dbm": int(rs), "snr_db": float(sn), "canal": ca, "adr": adr, "frm_payload": pl,
                    "temp_c": int.from_bytes(b[1:3], "big") / 10, "nivel_pct": int.from_bytes(b[3:5], "big") / 10,
                    "distancia_m": PUNTO.get(int(fc), ("", ""))[0] if nodo == "nodo2" else "referencia",
                    "nota": PUNTO.get(int(fc), ("", ""))[1] if nodo == "nodo2" else ""})
    return sorted(out, key=lambda r: r["hora_local"])


todas = filas(NODO2, "nodo2") + filas(NODO1, "nodo1")
with open(os.path.join(AQUI, "tramas_219_20261128.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(todas[0])); w.writeheader(); w.writerows(todas)

# --- tabla por punto (nodo2, FCnt 10-19 = ventana de la prueba) ---
n2 = [r for r in todas if r["nodo"] == "nodo2" and 10 <= r["fcnt"] <= 19]
enviadas = 19 - 10 + 1
print(f"Ventana FCnt 10-19: {len(n2)}/{enviadas} recibidas (PDR {100*len(n2)/enviadas:.0f} %); perdida: "
      f"{sorted(set(range(10, 20)) - {r['fcnt'] for r in n2})}")
tabla, xs, ys = [], [], []
for d in ["5", "20", "80", "200"]:
    rr = [r for r in n2 if r["distancia_m"] == d]
    rssi = sum(r["rssi_dbm"] for r in rr) / len(rr); snr = sum(r["snr_db"] for r in rr) / len(rr)
    tabla.append({"distancia_m": d, "ubicacion": NIVEL[d], "tramas": len(rr), "fcnt": " ".join(str(r["fcnt"]) for r in rr),
                  "rssi_dbm": round(rssi, 1), "snr_db": round(snr, 1), "margen_snr_db": round(snr + 15, 1)})
    xs.append(math.log10(float(d))); ys.append(rssi)
for t in tabla:  # perdida adicional respecto a espacio libre (n = 2) tomando 5 m (mismo nivel) como referencia
    t["exceso_vs_espacio_libre_db"] = round(tabla[0]["rssi_dbm"] - 20 * math.log10(float(t["distancia_m"]) / 5)
                                            - t["rssi_dbm"], 1)
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
pend = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
n_exp = -pend / 10
with open(os.path.join(AQUI, "tabla_distancia_219_20261128.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(tabla[0])); w.writeheader(); w.writerows(tabla)
for t in tabla:
    print(t)
print(f"Exponente de perdidas (log-distancia, ajuste por minimos cuadrados 5-200 m): n = {n_exp:.2f}")
snr200 = tabla[-1]["snr_db"]
print(f"Extrapolacion SF10 (limite SNR -15 dB): margen {snr200+15:.1f} dB -> d_max ~ {200*10**((snr200+15)/(10*n_exp)):.0f} m")

# --- figura para el informe: RSSI y SNR de nodo2 frente a la distancia ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

b0 = my + n_exp * 10 * mx  # RSSI = b0 - 10 n log10(d)
fig, ax = plt.subplots(2, 1, figsize=(6, 5.2), sharex=True)
vistas = set()
for t in tabla:
    d = float(t["distancia_m"]); mismo = t["ubicacion"].startswith("mismo")
    rr = [r for r in n2 if r["distancia_m"] == t["distancia_m"]]
    for k, r in enumerate(rr):
        etq = "mismo nivel que la pasarela" if mismo else "nivel diferente"
        etq = None if etq in vistas else (vistas.add(etq) or etq)
        ax[0].plot(d, r["rssi_dbm"], "o", color="C0", mfc="C0" if mismo else "white", ms=7, label=etq)
        ax[1].plot(d, r["snr_db"], "o", color="C1", mfc="C1" if mismo else "white", ms=7)
    ax[0].annotate(f"FCnt {t['fcnt']}", (d, t["rssi_dbm"]), textcoords="offset points", xytext=(6, 6), fontsize=7)
dd = np.logspace(math.log10(4), math.log10(260), 60)
ax[0].plot(dd, b0 - 10 * n_exp * np.log10(dd), "k--", lw=1, label=f"ajuste log-distancia n={n_exp:.1f}")
ax[0].plot(dd, tabla[0]["rssi_dbm"] - 20 * np.log10(dd / 5), "k:", lw=1, label="espacio libre desde 5 m (n=2)")
ax[1].axhline(-15, color="C1", ls=":", lw=1, label="SNR minimo SF10 (-15 dB)")
ax[0].set_ylabel("RSSI (dBm)"); ax[1].set_ylabel("SNR (dB)"); ax[1].set_xlabel("distancia a la pasarela (m)")
ax[1].set_xscale("log"); ax[1].set_xticks([5, 20, 80, 200]); ax[1].set_xticklabels(["5", "20", "80", "200"])
ax[0].set_title("nodo2 (Heltec V3), LoRaWAN DR0 = SF10/125 kHz, ADR apagado", fontsize=9)
ax[0].legend(fontsize=7); ax[1].legend(fontsize=7, loc="lower left"); ax[0].grid(alpha=.3); ax[1].grid(alpha=.3)
ax[1].set_ylim(-18, 18)
fig.tight_layout()
fig.savefig(os.path.join(AQUI, "..", "informe_ieee", "img", "fig_distancia_lorawan_20261128.png"), dpi=150)
print("figura -> informe_ieee/img/fig_distancia_lorawan_20261128.png")
