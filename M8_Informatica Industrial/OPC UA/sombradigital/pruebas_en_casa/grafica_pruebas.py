"""Grafica de las pruebas en casa: flujo fusionado con su calidad OPC UA y planes con/sin histeresis."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

aqui = Path(__file__).parent
filas = list(csv.DictReader(open(aqui / "csa_decisiones.csv", encoding="utf-8")))
t = [float(r["t_s"]) for r in filas]
q = [float(r["flujo_vehmin"]) for r in filas]
malo = [r["calidad_opcua"] != "Good" for r in filas]
num = lambda p: [1 if r[p] == "PICO" else 0 for r in filas]

fig, ax = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
ax[0].plot(t, q, color="#2a6f97", lw=1.2, label="Flujo fusionado (Interseccion_01)")
ax[0].scatter([a for a, m in zip(t, malo) if m], [b for b, m in zip(q, malo) if m], s=9, color="#e07a1f",
              label="Calidad Uncertain (falta una fuente)", zorder=3)
ax[0].axhspan(36, 44, color="grey", alpha=0.15, label="Banda de histeresis (40 ± 4)")
ax[0].set_ylabel("veh/min")
ax[0].legend(fontsize=8, loc="upper right")
ax[0].set_title("Prueba en casa con datos SIMULADOS (no son aforos de Cuenca)", fontsize=10)
ax[1].step(t, [x * 0.9 + 0.05 for x in num("plan_sin_histeresis")], color="#b23a48", lw=1, label="sin histeresis (23 cambios)")
ax[1].step(t, [x * 0.9 + 1.2 for x in num("plan")], color="#2f6b3a", lw=1.6, label="con histeresis (7 cambios)")
ax[1].set_yticks([0.05, 0.95, 1.2, 2.1])
ax[1].set_yticklabels(["VALLE", "PICO", "VALLE", "PICO"], fontsize=8)
ax[1].set_xlabel("tiempo (s)")
ax[1].legend(fontsize=8, loc="center right")
fig.tight_layout()
fig.savefig(aqui / "grafica_pruebas.png", dpi=150)
print("grafica_pruebas.png guardada")
