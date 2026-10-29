"""Practica 2, reto: grafica de Temperatura y Ventilador_ON a partir de termostato.csv."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).parent
filas = list(csv.DictReader(open(AQUI / "termostato.csv", encoding="utf-8")))
t = list(range(len(filas)))
temp = [float(f["Temperatura"]) for f in filas]
vent = [int(f["Ventilador_ON"]) for f in filas]
UMBRAL = 500

plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})
fig, (a, b) = plt.subplots(2, 1, figsize=(7.0, 3.8), sharex=True,
                           gridspec_kw={"height_ratios": [3, 1.1], "hspace": 0.12})
a.plot(t, temp, color="#2a78d6", lw=1.8, label="Temperatura (simulada)")
a.axhline(UMBRAL, color="#d03b3b", ls="--", lw=1.4, label="umbral (500)")
a.fill_between(t, temp, UMBRAL, where=[x > UMBRAL for x in temp], interpolate=True,
               color="#d03b3b", alpha=0.25, hatch="//", edgecolor="#d03b3b", linewidth=0)
a.set_ylabel("temperatura")
a.grid(color="#dddddd", lw=0.6)
a.spines[["top", "right"]].set_visible(False)
a.legend(loc="lower center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
b.step(t, vent, where="post", color="#0f6e56", lw=1.8)
b.fill_between(t, vent, step="post", color="#0f6e56", alpha=0.25)
b.set_yticks([0, 1])
b.set_yticklabels(["apagado", "encendido"])
b.set_ylim(-0.15, 1.3)
b.set_ylabel("Ventilador_ON")
b.set_xlabel("tiempo desde el inicio del registro (s)")
b.grid(color="#dddddd", lw=0.6)
b.spines[["top", "right"]].set_visible(False)
b.set_xlim(0, len(t) - 1)
fig.savefig(AQUI / "grafica_termostato.png", dpi=250, bbox_inches="tight")
print("figura guardada")
