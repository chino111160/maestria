"""Practica 1, reto: dibuja NivelTanque1 y SetPoint_Alarma superpuestos a partir de reto_registro.csv.

El CSV lo genera registrar_reto.py leyendo los dos nodos por OPC UA cada 0,5 s mientras
simular_nivel.py mueve el nivel. La grafica NO sale de UaExpert: se elabora con ese registro.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).parent
filas = list(csv.DictReader(open(AQUI / "reto_registro.csv", encoding="utf-8")))
t = [float(f["t_s"]) for f in filas]
nivel = [float(f["NivelTanque1"]) for f in filas]
sp = [float(f["SetPoint_Alarma"]) for f in filas]
SP = sp[0]

plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(7.0, 3.2))
ax.plot(t, nivel, color="#2a78d6", lw=1.8, label="NivelTanque1")
ax.plot(t, sp, color="#d03b3b", lw=1.5, ls="--", label="SetPoint_Alarma (80)")
ax.fill_between(t, nivel, sp, where=[n > s for n, s in zip(nivel, sp)], interpolate=True,
                color="#d03b3b", alpha=0.25, hatch="//", edgecolor="#d03b3b", linewidth=0,
                label="nivel sobre el SetPoint")
ax.set_xlabel("tiempo desde el inicio del registro (s)")
ax.set_ylabel("nivel (unidades del servidor)")
ax.set_xlim(0, max(t))
ax.set_ylim(10, 100)
ax.grid(color="#dddddd", lw=0.6)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
sobre = sum(1 for n in nivel if n > SP) * 0.5
ax.text(0.99, 0.03, f"{sobre:.1f} s sobre el SetPoint de {SP:.0f}", transform=ax.transAxes,
        ha="right", fontsize=8, color="#444444")
fig.tight_layout()
destino = AQUI / "figuras"
destino.mkdir(exist_ok=True)
fig.savefig(destino / "reto_nivel_setpoint.png", dpi=250)
print("figura guardada en", destino / "reto_nivel_setpoint.png")
