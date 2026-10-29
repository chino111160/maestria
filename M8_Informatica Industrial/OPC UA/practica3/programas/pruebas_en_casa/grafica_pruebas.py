"""Grafica las dos pruebas en casa: control ON/OFF sobre el modelo propio y sobre Prosys."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).parent
plt.rcParams.update({"font.size": 8.5, "font.family": "DejaVu Sans"})
fig, ejes = plt.subplots(2, 1, figsize=(7.0, 5.2), sharex=False)
for ax, archivo, titulo in [(ejes[0], "control_onoff_modelo_propio.csv", "Modelo propio (setpoint 20 cm, histéresis 1 cm)"),
                            (ejes[1], "control_onoff_sobre_prosys.csv", "Sobre Prosys (setpoint 10 cm, histéresis 1 cm)")]:
    f = list(csv.DictReader(open(AQUI / archivo, encoding="utf-8")))
    t = [float(x["t_s"]) for x in f]
    n1 = [float(x["Nivel1_cm"]) for x in f]
    n2 = [float(x["Nivel2_cm"]) for x in f]
    s = [float(x["CtrlSValve"]) for x in f]
    sp = float(f[0]["Setpoint_cm"])
    ax.plot(t, n1, color="#2a78d6", lw=1.7, label="Nivel tanque 1")
    ax.plot(t, n2, color="#eda100", lw=1.3, label="Nivel tanque 2")
    ax.axhline(sp, color="#d03b3b", ls="--", lw=1.2, label="setpoint")
    ax.fill_between(t, 0, max(n1) * 0.08, where=[x > 0 for x in s], step="post", color="#0f6e56", alpha=0.5,
                    label="solenoide abierta")
    ax.set_title(titulo, fontsize=9, loc="left")
    ax.set_ylabel("nivel (cm)")
    ax.grid(color="#dddddd", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(ncol=4, frameon=False, fontsize=7.5, loc="upper right")
ejes[1].set_xlabel("tiempo (s)")
fig.tight_layout()
fig.savefig(AQUI / "grafica_pruebas.png", dpi=220)
print("ok")
