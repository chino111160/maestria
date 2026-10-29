"""Grafica los CSV que exporta assignment2_valve_LS.jl (carpeta datos/)."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

base = Path(__file__).parent
figs = base / "figs"
figs.mkdir(exist_ok=True)

aj = np.genfromtxt(base / "datos" / "ajuste.csv", delimiter=",", names=True)
sn = np.genfromtxt(base / "datos" / "sintesis.csv", delimiter=",", names=True)


def fit(y, yh):
    return 100 * (1 - np.linalg.norm(y - yh) / np.linalg.norm(y - y.mean()))


fig, ax = plt.subplots(3, 2, figsize=(11, 6), gridspec_kw={"height_ratios": [2, 2, 1]})
for j, (k, nombre) in enumerate([("q", "Flujo q [l/min]"), ("x", "Posición x [rad]")]):
    a = plt.subplot2grid((3, 2), (0, j), rowspan=2)
    a.plot(aj["t"], aj[k], "k", lw=1, label="datos")
    a.plot(aj["t"], aj[f"{k}_A"], "b--", lw=1.3, label="Modelo A")
    a.plot(aj["t"], aj[f"{k}_B"], "r", lw=1.3, label="Modelo B")
    a.set(title=f"{nombre}: FIT A = {fit(aj[k], aj[f'{k}_A']):.1f} %, B = {fit(aj[k], aj[f'{k}_B']):.1f} %",
          ylabel=nombre)
    a.legend(); a.grid(alpha=.3)
a = plt.subplot2grid((3, 2), (2, 0), colspan=2)
a.step(aj["t"], aj["u"], "k", where="post"); a.set(xlabel="t [s]", ylabel="u [V]"); a.grid(alpha=.3)
for a0 in ax.ravel():
    a0.remove()
fig.tight_layout()
fig.savefig(figs / "a2_ajuste_datos_julia.png", dpi=150)

t = sn["t"]
uc = {"step": 5 * np.ones_like(t), "sin": 5 + 2.5 * np.sin(2 * np.pi * 0.1 * t)}
titulos = {"step": "Escalón 5 V", "sin": "Senoidal 5 + 2.5 sin(2π0.1t)"}
nombres = {"q": "Flujo q [l/min]", "x": "Posición x [rad]"}
fig, ax = plt.subplots(2, 2, figsize=(11, 7))
for i, k in enumerate(["q", "x"]):
    for j, c in enumerate(["step", "sin"]):
        a = ax[i, j]
        a.plot(t, sn[f"{k}_{c}_A"], "b--", lw=1.4, label="Modelo A (IC=0)")
        a.plot(t, sn[f"{k}_{c}_B"], "r", lw=1.4, label="Modelo B (IC=2 V)")
        a2 = a.twinx(); a2.plot(t, uc[c], color="0.6", lw=1); a2.set_ylabel("u [V]")
        a.set(title=f"{nombres[k]} - {titulos[c]}", xlabel="t [s]"); a.legend(); a.grid(alpha=.3)
fig.tight_layout()
fig.savefig(figs / "a2_sintesis_julia.png", dpi=150)
print("Figuras guardadas en", figs)
