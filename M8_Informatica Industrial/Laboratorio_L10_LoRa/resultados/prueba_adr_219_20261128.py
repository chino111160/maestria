r"""Prueba de ADR del L10 (28-nov-2026) sobre el ChirpStack del laboratorio (192.168.8.219:8081).

nodo2 (Heltec V3, 1051DBFFFE51B28C, DevAddr 017BAE40) venia de la prueba de distancia en DR0 con ADR apagado. A las
12:38:21 se activo el ADR por serie (orden `adr`, sin reiniciar) con el nodo junto a la pasarela (fase 1). A las
12:47:22 se desconecto el USB (con bateria) y el nodo se llevo hacia el punto de 200 m del otro nivel y de vuelta
(fase 2: llegada a 200 m a las 12h49 segun el usuario, regreso hacia las 12:53). Ascendentes y ordenes LinkADRReq bajadas de la pestana «LoRaWAN frames» (boton
Download); envios del nodo del registro serie resultados/adr_nodo2_20261128_serie.log (la FCnt 33 consta como enviada
a las 12:42:02 y no llego; la 40 no llego y cae en el tramo en que no habia registro serie).
Potencia en US915 (RP002): indice i -> 30 - 2 i dBm nominal; el SX1262 del Heltec no pasa de 22 dBm.
Uso: .venv\Scripts\python.exe resultados\prueba_adr_219_20261128.py
"""
import csv, datetime as dt, os

AQUI = os.path.dirname(os.path.abspath(__file__))
# hora, fcnt, freq, sf, rssi, snr, canal, LinkADRAns en FOpts, payload   (None = no llego a la pasarela)
UP = """12:38:17,30,902500000,10,-30,14,1,0,1000e002926b0b1189
12:39:26,31,903100000,10,-31,13.8,4,0,1000dc02886b0b11cf
12:40:46,32,902700000,7,-30,11.8,2,1,1000d402926b0b121d
12:42:02,33,902300000,7,,,0,1,
12:43:15,34,903100000,7,-34,14.5,4,0,1000c602836b0b12b4
12:44:26,35,902700000,7,-28,12,2,1,1000c102756b0b12fc
12:45:32,36,902900000,7,-40,13.5,3,1,1000bc02676b0b133d
12:46:45,37,903100000,7,-40,13.3,4,1,1000b4026a6b0b1385
12:48:03,38,902700000,7,-85,9.5,2,1,1000ac025e6b0b13d3
12:49:19,39,903100000,7,-112,-2.3,4,0,1000b0025c6b0b1420
12:50:30,40,,7,,,,0,
12:51:48,41,902900000,7,-86,13.8,3,0,1000b502676b0b14b5
12:52:54,42,903700000,7,-42,14.5,7,0,1000b4026d6b0b14f6"""
# ordenes LinkADRReq del servidor (todas DR3, canales 0-7): tras la FCnt indicada -> indice de potencia, NbTrans
REQ = {31: (3, 2), 32: (6, 1), 34: (7, 1), 35: (10, 1), 36: (13, 1), 37: (14, 1)}


def dbm(i):
    return min(30 - 2 * i, 22)


filas, pot = [], 0  # antes de la prueba: ADR apagado y potencia maxima (indice 0 -> 22 dBm del modulo)
for l in UP.splitlines():
    h, fc, fr, sf, rs, sn, ca, ans, pl = l.split(",")
    fc = int(fc)
    fase = "0 (ADR apagado)" if fc < 31 else ("1 junto a la pasarela" if fc <= 37 else {
        38: "2 camino a 200 m", 39: "2 en 200 m (llegada 12h49)", 40: "2 en 200 m o inicio del regreso",
        41: "2 regreso"}.get(fc, "2 de vuelta junto a la pasarela"))
    filas.append({"hora_local": "2026-11-28 " + h, "fcnt": fc, "fase": fase, "sf": int(sf), "dr": 0 if sf == "10" else 3,
                  "indice_potencia": pot, "potencia_dbm": dbm(pot), "recibida": bool(rs),
                  "rssi_dbm": int(rs) if rs else "", "snr_db": float(sn) if sn else "", "freq_hz": fr, "canal": ca,
                  "linkadrans": ans == "1",
                  "orden_servidor": f"LinkADRReq DR3 indice {REQ[fc][0]} ({dbm(REQ[fc][0])} dBm) NbTrans {REQ[fc][1]}"
                  if fc in REQ else "", "frm_payload": pl})
    if fc in REQ and rs:
        pot = REQ[fc][0]
    elif fc in REQ:
        pot = REQ[fc][0]
with open(os.path.join(AQUI, "tramas_adr_219_20261128.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
for r in filas:
    print(r["hora_local"][11:], r["fcnt"], f"SF{r['sf']}", f"{r['potencia_dbm']:>3} dBm", r["rssi_dbm"], r["snr_db"],
          "" if r["recibida"] else "PERDIDA", r["orden_servidor"])
for fase in ("1", "2"):
    g = [r for r in filas if r["fase"].startswith(fase) and r["fcnt"] >= 31]
    print(f"fase {fase}: {sum(r['recibida'] for r in g)}/{len(g)} recibidas")

# --- figura ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
t = [dt.datetime.strptime(r["hora_local"], "%Y-%m-%d %H:%M:%S") for r in filas]
fig, ax = plt.subplots(3, 1, figsize=(6, 6.2), sharex=True)
ax[0].step(t, [r["potencia_dbm"] for r in filas], where="post", color="k")
ax[0].set_ylabel("potencia\n(dBm nominal)")
for r, ti in zip(filas, t):
    c = "C0" if r["sf"] == 7 else "C3"
    if r["recibida"]:
        ax[1].plot(ti, r["rssi_dbm"], "o", color=c); ax[2].plot(ti, r["snr_db"], "o", color=c)
    else:
        for a in ax[1:]:
            a.axvline(ti, color="grey", ls="--", lw=.8)
ax[1].set_ylabel("RSSI (dBm)"); ax[2].set_ylabel("SNR (dB)")
ax[2].axhline(-7.5, color="C0", ls=":", lw=1, label="SNR minimo SF7")
ax[1].plot([], [], "o", color="C3", label="SF10"); ax[1].plot([], [], "o", color="C0", label="SF7")
ax[1].plot([], [], "--", color="grey", label="trama perdida"); ax[1].legend(fontsize=7, loc="lower left")
ax[2].legend(fontsize=7, loc="lower left")
for a in ax:
    a.axvline(dt.datetime(2026, 11, 28, 12, 38, 21), color="g", lw=.8)
    a.axvline(dt.datetime(2026, 11, 28, 12, 47, 22), color="m", lw=.8)
    a.grid(alpha=.3)
ax[0].text(dt.datetime(2026, 11, 28, 12, 38, 30), 5, "ADR ON", color="g", fontsize=7)
ax[0].text(dt.datetime(2026, 11, 28, 12, 47, 30), 15, "sin USB,\nse aleja", color="m", fontsize=7)
ax[0].set_title("nodo2: ADR de ChirpStack (US915, 28-nov-2026)", fontsize=9)
import matplotlib.dates as md
ax[2].xaxis.set_major_formatter(md.DateFormatter("%H:%M")); ax[2].set_xlabel("hora local")
fig.tight_layout()
fig.savefig(os.path.join(AQUI, "..", "informe_ieee", "img", "fig_adr_20261128.png"), dpi=150)
print("figura -> informe_ieee/img/fig_adr_20261128.png")
