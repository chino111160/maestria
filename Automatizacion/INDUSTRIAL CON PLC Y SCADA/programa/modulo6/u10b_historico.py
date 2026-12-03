"""U10 — Históricos: cuánto guardar. Banda muerta vs compresión «puerta giratoria»."""
import math
import random
import matplotlib.pyplot as plt
from plc import banda_muerta, puerta_giratoria, interpolar

random.seed(3)
# 8 h de temperatura muestreada cada segundo: rampa, meseta, perturbación y ruido
t = list(range(8 * 3600))
y = []
for s in t:
    base = 25 + min(s, 3600) / 3600 * 95                # rampa a 120 °C en 1 h
    if 4 * 3600 <= s < 4.5 * 3600:
        base -= 6 * math.sin(math.pi * (s - 4 * 3600) / 1800)   # perturbación (puerta abierta)
    y.append(base + random.gauss(0, 0.05))

print(f"Serie original: {len(y):,} muestras (8 h a 1 s)\n")
print(f"{'Método':28} {'puntos':>7} {'compresión':>10} {'error máx':>9}")
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
for nombre, idx in (("banda muerta 0.2 °C", banda_muerta(t, y, 0.2)),
                    ("puerta giratoria 0.2 °C", puerta_giratoria(t, y, 0.2))):
    rec = interpolar(t, y, idx)
    err = max(abs(a - b) for a, b in zip(rec, y))
    print(f"{nombre:28} {len(idx):7,d} {len(y) / len(idx):9.0f}x {err:8.2f} °C")
    ax = axs[0] if "banda" in nombre else axs[1]
    ax.plot([v / 3600 for v in t], y, lw=0.4, color="0.6", label="original")
    ax.plot([t[i] / 3600 for i in idx], [y[i] for i in idx], "o-", ms=2, lw=0.8, label=f"guardado ({len(idx)})")
    ax.set_title(nombre, fontsize=9), ax.set_xlabel("h"), ax.legend(fontsize=7)
axs[0].set_ylabel("°C")
fig.tight_layout(), fig.savefig("figs/u10b_historico.png", dpi=110)
print("Figura: figs/u10b_historico.png")
print("\nLa banda muerta guarda cada vez que el valor cambia más de 0.2 °C; en una rampa eso es")
print("muchísimas veces. La puerta giratoria guarda solo donde cambia la PENDIENTE: una rampa")
print("recta se resume en sus dos extremos, con la misma tolerancia de error.")
