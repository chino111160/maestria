"""Analiza tabla_medidas.csv (Laboratorio L10, Parte 0): tabla, graficas, mapa de cobertura y presupuesto de enlace.

    python analizar_medidas.py                       # usa tabla_medidas.csv de esta carpeta, escribe en resultados/
    python analizar_medidas.py --tabla otra.csv --salida otra_carpeta --pot-tx 10 --g-tx 2 --g-rx 2

SUPUESTOS (revisarlos antes de entregar):
  - Ganancias de antena g_tx y g_rx: 2 dBi por defecto (NO medidas; ajusta con --g-tx / --g-rx).
  - Sensibilidad del SX1262 con BW 125 kHz (de memoria, a verificar en la hoja de datos de Semtech):
      SF7 -124, SF8 -127, SF9 -130, SF10 -133, SF11 -135.5, SF12 -137 dBm; para otros BW se corrige 10*log10(BW/125).
  - Umbral de SNR de demodulacion LoRa (de memoria): SF7 -7.5, SF8 -10, SF9 -12.5, SF10 -15, SF11 -17.5, SF12 -20 dB.
  - Perdida de trayecto: PL = pot_tx + g_tx + g_rx - RSSI (el RSSI que informa el SX1262 es del paquete, en dBm).
  - Modelo log-distancia  PL(d) = PL1 + 10*n*log10(d)  (d en m), ajustado por minimos cuadrados con los puntos SIN obstaculo.
"""
import argparse
import csv
import math
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AQUI = Path(__file__).parent
SENS125 = {7: -124.0, 8: -127.0, 9: -130.0, 10: -133.0, 11: -135.5, 12: -137.0}
SNR_MIN = {7: -7.5, 8: -10.0, 9: -12.5, 10: -15.0, 11: -17.5, 12: -20.0}
COLORES = {7: "#1b7837", 8: "#5aae61", 9: "#2166ac", 10: "#67a9cf", 11: "#d6604d", 12: "#b2182b"}


def sens(sf, bw):
    return SENS125[sf] + 10 * math.log10(bw / 125.0)


def num(x, d=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def cargar(ruta, incluir_pruebas):
    filas = []
    with open(ruta, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["tipo"] != "medida" and not incluir_pruebas:
                continue
            f_ = dict(r)
            for k in ("distancia_m", "azimut_deg", "SF", "BW_kHz", "pot_tx_dBm", "n_rx", "PDR_seq_pct", "PDR_tiempo_pct",
                      "rssi_med_dBm", "rssi_min_dBm", "rssi_max_dBm", "rssi_desv_dB", "snr_med_dB", "snr_min_dB", "snr_max_dB"):
                f_[k] = num(r.get(k))
            f_["SF"] = int(f_["SF"]) if f_["SF"] else None
            f_["obst"] = (r["obstaculo"].strip().lower() not in ("", "no", "ninguno", "sin"))
            filas.append(f_)
    return filas


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--tabla", default=str(AQUI / "tabla_medidas.csv"))
    a.add_argument("--salida", default=str(AQUI / "resultados"))
    a.add_argument("--g-tx", type=float, default=2.0)
    a.add_argument("--g-rx", type=float, default=2.0)
    a.add_argument("--margen-objetivo", type=float, default=10.0, help="margen de desvanecimiento que se quiere conservar (dB)")
    a.add_argument("--incluir-pruebas", action="store_true")
    a.add_argument("--pl1-fijo", type=float, default=None, help="fija PL(1 m) en dB (31.7 = espacio libre a 915 MHz) y ajusta solo n; con pocos puntos el ajuste libre da un PL(1 m) sin sentido fisico")
    a.add_argument("--no-unificar-obstaculo", action="store_true", help="no corregir etiquetas de obstaculo inconsistentes en un mismo punto")
    a.add_argument("--etiqueta", default="", help="texto para los titulos (p. ej. 'DATOS SIMULADOS')")
    r = a.parse_args()

    out = Path(r.salida)
    out.mkdir(parents=True, exist_ok=True)
    filas = cargar(r.tabla, r.incluir_pruebas)
    avisos = []
    # (a) un intento SIN recepcion que se repitio despues con exito en el mismo punto y SF no es un resultado: se descarta
    def sin_rx(f):
        return not ((f["n_rx"] or 0) > 0 and f["rssi_med_dBm"] is not None)
    ok = {(f["punto"], f["SF"]) for f in filas if not sin_rx(f)}
    desc = [f for f in filas if sin_rx(f) and (f["punto"], f["SF"]) in ok]
    if desc:
        avisos.append("Reintentos sin recepcion descartados (el punto se repitio con exito): " +
                      ", ".join(f"P{f['punto']} SF{f['SF']} ({f['hora']})" for f in desc))
        filas = [f for f in filas if f not in desc]
    # (b) el mismo punto fisico (punto, distancia, azimut) con etiqueta de obstaculo distinta entre SF: se unifica al obstaculo declarado
    if not r.no_unificar_obstaculo:
        por_punto = {}
        for f in filas:
            por_punto.setdefault((f["punto"], f["distancia_m"], f["azimut_deg"]), []).append(f)
        for (pt_, dist_, az_), g in por_punto.items():
            etiquetas = {f["obstaculo"].strip().lower() for f in g}
            declaradas = {e for e in etiquetas if e not in ("", "no", "ninguno", "sin")}
            if declaradas and len(etiquetas) > 1:
                nuevo = sorted(declaradas)[0]
                cambiadas = [f for f in g if f["obstaculo"].strip().lower() in ("", "no", "ninguno", "sin")]
                for f in cambiadas:
                    f["obstaculo"], f["obst"] = nuevo, True
                avisos.append(f"Obstaculo inconsistente en P{pt_} ({dist_:.0f} m, azimut {az_}): SF " +
                              ", ".join(str(f["SF"]) for f in cambiadas) + f" decian 'no' y se tomaron como '{nuevo}' (mismo punto fisico); confirmelo con su libreta")
    if not filas:
        raise SystemExit("No hay filas de tipo 'medida' en la tabla (usa --incluir-pruebas para incluir las de prueba).")
    et = (r.etiqueta + " - ") if r.etiqueta else ""

    # ---- presupuesto de enlace por fila ----
    gan = r.g_tx + r.g_rx
    for f in filas:
        f["recibe"] = f["rssi_med_dBm"] is not None and (f["n_rx"] or 0) > 0
        if f["recibe"]:
            pt = f["pot_tx_dBm"] if f["pot_tx_dBm"] is not None else 10.0
            f["PL"] = pt + gan - f["rssi_med_dBm"]
            f["margen_sens"] = f["rssi_med_dBm"] - sens(f["SF"], f["BW_kHz"])
            f["margen_snr"] = f["snr_med_dB"] - SNR_MIN[f["SF"]]
        else:
            f["PL"] = f["margen_sens"] = f["margen_snr"] = None

    # ---- ajuste log-distancia con los puntos sin obstaculo ----
    pts = [(f["distancia_m"], f["PL"]) for f in filas if f["recibe"] and not f["obst"] and f["distancia_m"] and f["distancia_m"] > 0]
    ajuste = None
    if len({round(d) for d, _ in pts}) >= 3:
        x = np.log10([d for d, _ in pts])
        y = np.array([p for _, p in pts])
        if r.pl1_fijo is not None:     # PL(1 m) fijado (p. ej. 31,7 dB = espacio libre a 915 MHz): solo se ajusta n
            pl1 = r.pl1_fijo
            n_exp = float(np.sum(x * (y - pl1)) / np.sum(x * x))
        else:
            n_exp, pl1 = np.polyfit(x, y, 1)
        resid = y - (pl1 + n_exp * x)
        ajuste = dict(n=n_exp / 10.0, pl1=pl1, sigma=float(np.std(resid, ddof=1)) if len(y) > 2 else float("nan"), npts=len(pts))

    # ---- tabla (markdown y LaTeX) ----
    filas.sort(key=lambda f: (f["SF"] or 0, f["obst"], f["distancia_m"] or 0))
    cab = ["P", "Distancia (m)", "Obstaculo", "SF", "RSSI (dBm)", "SNR (dB)", "PDR (%)", "Perdida (dB)", "Margen (dB)"]
    def celdas(f):
        if not f["recibe"]:
            return [f["punto"], f"{f['distancia_m']:.0f}", f["obstaculo"], str(f["SF"] or "-"), "sin recepcion", "-",
                    f"{f['PDR_tiempo_pct'] or 0:.0f}", "-", "-"]
        return [f["punto"], f"{f['distancia_m']:.0f}", f["obstaculo"], str(f["SF"]),
                f"{f['rssi_med_dBm']:.1f} ({f['rssi_min_dBm']:.0f} a {f['rssi_max_dBm']:.0f})", f"{f['snr_med_dB']:.1f}",
                f"{(f['PDR_tiempo_pct'] if f['PDR_tiempo_pct'] is not None else 0):.0f}", f"{f['PL']:.1f}", f"{f['margen_sens']:.1f}"]
    md = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] + ["| " + " | ".join(celdas(f)) + " |" for f in filas]
    (out / "tabla_medidas.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    tex = ["\\begin{tabular}{@{}llllcrrrr@{}}", "\\toprule", " & ".join(cab).replace("%", "\\%") + " \\\\", "\\midrule"]
    tex += [" & ".join(c.replace("%", "\\%") for c in celdas(f)) + " \\\\" for f in filas] + ["\\bottomrule", "\\end{tabular}"]
    (out / "tabla_medidas.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")

    # ---- presupuesto de enlace (CSV) ----
    with open(out / "presupuesto_enlace.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["punto", "distancia_m", "obstaculo", "SF", "BW_kHz", "pot_tx_dBm", "ganancias_dBi", "RSSI_dBm",
                    "perdida_dB", "sensibilidad_dBm", "margen_vs_sensibilidad_dB", "SNR_dB", "umbral_SNR_dB", "margen_SNR_dB"])
        for f in filas:
            if f["recibe"]:
                w.writerow([f["punto"], f["distancia_m"], f["obstaculo"], f["SF"], f["BW_kHz"], f["pot_tx_dBm"], gan,
                            f["rssi_med_dBm"], round(f["PL"], 1), round(sens(f["SF"], f["BW_kHz"]), 1), round(f["margen_sens"], 1),
                            f["snr_med_dB"], SNR_MIN[f["SF"]], round(f["margen_snr"], 1)])

    # ---- alcance estimado por SF ----
    lineas = [f"{et}Resumen del site survey", "=" * 60, *avisos, "", f"Puntos analizados: {len(filas)}  (incluir pruebas: {r.incluir_pruebas})",
              f"Supuestos: ganancias de antena {r.g_tx}+{r.g_rx} dBi (no medidas); sensibilidades y umbrales de SNR de memoria.", ""]
    alc = {}
    if ajuste:
        lineas += [f"Ajuste log-distancia (puntos sin obstaculo, {ajuste['npts']} puntos): n = {ajuste['n']:.2f}, "
                   f"PL(1 m) = {ajuste['pl1']:.1f} dB, desviacion de los residuos = {ajuste['sigma']:.1f} dB", ""]
        pt = st.mean([f["pot_tx_dBm"] for f in filas if f["pot_tx_dBm"] is not None] or [10.0])
        for sf in sorted({f["SF"] for f in filas if f["SF"]}):
            bw = next((f["BW_kHz"] for f in filas if f["SF"] == sf and f["BW_kHz"]), 125.0)
            plmax = pt + gan - sens(sf, bw)
            d_cero = 10 ** ((plmax - ajuste["pl1"]) / (10 * ajuste["n"]))
            d_marg = 10 ** ((plmax - r.margen_objetivo - ajuste["pl1"]) / (10 * ajuste["n"]))
            alc[sf] = (plmax, d_cero, d_marg)
            lineas.append(f"SF{sf} (BW {bw:.0f}): perdida maxima admisible {plmax:.1f} dB -> alcance teorico {d_cero:,.0f} m "
                          f"(sin margen); con {r.margen_objetivo:.0f} dB de margen de desvanecimiento: {d_marg:,.0f} m")
        lineas += ["", "(Extrapolacion del modelo ajustado: orientativa; fuera del rango medido puede fallar mucho.)"]
    else:
        lineas.append("No hay 3 distancias distintas SIN obstaculo: no se ajusta el modelo log-distancia ni se estima el alcance.")
    ob = [f for f in filas if f["recibe"] and f["obst"] and ajuste]
    if ob:
        lineas += ["", "Perdida adicional por obstaculo (respecto al modelo ajustado):"]
        for f in ob:
            pred = ajuste["pl1"] + 10 * ajuste["n"] * math.log10(f["distancia_m"])
            lineas.append(f"  P{f['punto']} ({f['distancia_m']:.0f} m, {f['obstaculo']}, SF{f['SF']}): {f['PL'] - pred:+.1f} dB")
    sin = [f for f in filas if not f["recibe"]]
    if sin:
        lineas += ["", "Puntos SIN recepcion: " + ", ".join(f"P{f['punto']} ({f['distancia_m']:.0f} m, SF{f['SF']})" for f in sin)]
    mn = [f for f in filas if f["recibe"] and f["margen_sens"] < r.margen_objetivo]
    if mn:
        lineas += ["", f"Puntos con margen < {r.margen_objetivo:.0f} dB: " + ", ".join(f"P{f['punto']} ({f['margen_sens']:.1f} dB)" for f in mn)]
    (out / "resumen.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")

    # ---- figura 1: RSSI y SNR vs distancia ----
    fig, ax = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for sf in sorted({f["SF"] for f in filas if f["SF"]}):
        for obst, mk in ((False, "o"), (True, "s")):
            g = [f for f in filas if f["SF"] == sf and f["obst"] == obst and f["recibe"]]
            if not g:
                continue
            d = [f["distancia_m"] for f in g]
            etq = f"SF{sf}" + (" con obstaculo" if obst else "")
            ax[0].errorbar(d, [f["rssi_med_dBm"] for f in g], yerr=[[f["rssi_med_dBm"] - f["rssi_min_dBm"] for f in g], [f["rssi_max_dBm"] - f["rssi_med_dBm"] for f in g]],
                           fmt=mk, color=COLORES[sf], mfc="white" if obst else COLORES[sf], capsize=3, label=etq)
            ax[1].plot(d, [f["snr_med_dB"] for f in g], mk, color=COLORES[sf], mfc="white" if obst else COLORES[sf], label=etq)
        bw = next((f["BW_kHz"] for f in filas if f["SF"] == sf and f["BW_kHz"]), 125.0)
        ax[0].axhline(sens(sf, bw), color=COLORES[sf], ls=":", lw=1)
        ax[1].axhline(SNR_MIN[sf], color=COLORES[sf], ls=":", lw=1)
    if ajuste:
        pt = st.mean([f["pot_tx_dBm"] for f in filas if f["pot_tx_dBm"] is not None] or [10.0])
        dd = np.logspace(math.log10(min(d for d, _ in pts)), math.log10(max(d for d, _ in pts) * 1.5), 50)
        ax[0].plot(dd, pt + gan - (ajuste["pl1"] + 10 * ajuste["n"] * np.log10(dd)), "k--", lw=1, label=f"modelo n={ajuste['n']:.2f}")
    ax[0].set_ylabel("RSSI (dBm)"); ax[0].set_title(et + "RSSI y SNR frente a la distancia (lineas punteadas: sensibilidad / umbral de SNR)", fontsize=9)
    ax[1].set_ylabel("SNR (dB)"); ax[1].set_xlabel("distancia (m)"); ax[1].set_xscale("log")
    ax[0].legend(fontsize=7, ncol=2); ax[0].grid(alpha=.3); ax[1].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(out / "fig_rssi_snr_distancia.png", dpi=150); plt.close(fig)

    # ---- figura 2: PDR ----
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for sf in sorted({f["SF"] for f in filas if f["SF"]}):
        g = sorted([f for f in filas if f["SF"] == sf], key=lambda f: f["distancia_m"])
        ax.plot([f["distancia_m"] for f in g], [f["PDR_tiempo_pct"] or 0 for f in g], "o-", color=COLORES[sf], label=f"SF{sf}")
    ax.set_ylim(-5, 105); ax.set_xscale("log"); ax.set_xlabel("distancia (m)"); ax.set_ylabel("PDR (%)")
    ax.set_title(et + "Tasa de entrega de paquetes (PDR) frente a la distancia", fontsize=9); ax.grid(alpha=.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(out / "fig_pdr_distancia.png", dpi=150); plt.close(fig)

    # ---- figura 3: mapa de cobertura (vista en planta) ----
    sfs = sorted({f["SF"] for f in filas if f["SF"]})[:3]
    fig, axs = plt.subplots(1, len(sfs), figsize=(5.2 * len(sfs), 5.2), squeeze=False)
    vmin = min((f["rssi_med_dBm"] for f in filas if f["recibe"]), default=-130)
    vmax = max((f["rssi_med_dBm"] for f in filas if f["recibe"]), default=-30)
    rmax = max(f["distancia_m"] for f in filas) * 1.15
    sc = None
    for ax, sf in zip(axs[0], sfs):
        g = [f for f in filas if f["SF"] == sf]
        for rr in sorted({round(f["distancia_m"]) for f in filas}):
            ax.add_patch(plt.Circle((0, 0), rr, fill=False, ls="--", color="grey", lw=.7))
        ax.plot(0, 0, "k^", ms=11, label="nodo fijo")
        for i, f in enumerate(g):
            az = f["azimut_deg"] if f["azimut_deg"] is not None else (i * 360.0 / max(1, len(g)))
            x, y = f["distancia_m"] * math.sin(math.radians(az)), f["distancia_m"] * math.cos(math.radians(az))
            if f["recibe"]:
                sc = ax.scatter(x, y, c=[f["rssi_med_dBm"]], cmap="RdYlGn", vmin=vmin, vmax=vmax, s=40 + 2.2 * (f["PDR_tiempo_pct"] or 0),
                                marker="s" if f["obst"] else "o", edgecolors="k")
            else:
                ax.scatter(x, y, c="k", marker="x", s=70)
            ax.annotate(f"P{f['punto']}", (x, y), textcoords="offset points", xytext=(6, 6), fontsize=8)
        ax.set_xlim(-rmax, rmax); ax.set_ylim(-rmax, rmax); ax.set_aspect("equal")
        ax.set_title(f"SF{sf}", fontsize=10); ax.set_xlabel("m (este)"); ax.grid(alpha=.2)
        if ax is axs[0][0]:
            ax.set_ylabel("m (norte)")
    if sc is not None:
        fig.colorbar(sc, ax=axs[0].tolist(), shrink=.7, label="RSSI medio (dBm)")
    fig.suptitle(et + "Mapa de cobertura (vista en planta; circulo = sin obstaculo, cuadrado = con obstaculo, x = sin recepcion; "
                 "tamaño = PDR)", fontsize=8)
    fig.savefig(out / "mapa_cobertura.png", dpi=150, bbox_inches="tight"); plt.close(fig)

    print("\n".join(lineas))
    print("\nArchivos en", out, ":", ", ".join(sorted(p.name for p in out.iterdir())))


if __name__ == "__main__":
    main()
