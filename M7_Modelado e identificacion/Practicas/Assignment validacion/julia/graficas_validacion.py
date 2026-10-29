"""Grafica los CSV que exporta assignment_validacion.jl (carpeta datos/)."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

base = Path(__file__).parent
figs = base / "figs"
figs.mkdir(exist_ok=True)
res = np.genfromtxt(base / "datos" / "residuos.csv", delimiter=",", names=True)
val = np.genfromtxt(base / "datos" / "validacion.csv", delimiter=",", names=True)
band = float(np.genfromtxt(base / "datos" / "meta.csv", delimiter=",", names=True)["band"])
nimp = 2

for k in ["q", "x"]:
    fig, ax = plt.subplots(2, 2, figsize=(10, 6.5))
    for i, n in enumerate([1, nimp]):
        for j, (suf, tit) in enumerate([("rho", "autocorrelación de e"), ("xcorr", "correlación e-u")]):
            a = ax[i, j]
            a.stem(res["tau"], res[f"{k}_n{n}_{suf}"], basefmt=" ")
            a.axhline(band, color="r", ls="--"); a.axhline(-band, color="r", ls="--")
            a.set(title=f"{k}, n={n}: {tit}", xlabel="τ", ylim=(-1, 1)); a.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(figs / f"v_residuos_{k}_julia.png", dpi=150)

fig, ax = plt.subplots(2, 2, figsize=(10, 6.5))
for i, k in enumerate(["q", "x"]):
    for j, n in enumerate([1, nimp]):
        a = ax[i, j]
        a.plot(val["k"], val[f"{k}_dato"], "k", lw=1, label="datos")
        a.plot(val["k"], val[f"{k}_n{n}_sim"], "b--", lw=1.3, label="simulación libre")
        a.plot(val["k"], val[f"{k}_n{n}_pred"], "r", lw=1, label="predicción 1 paso")
        a.set(title=f"{k}, n={n}", xlabel="k [muestras]"); a.legend(); a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(figs / "v_validacion_julia.png", dpi=150)
print("Figuras guardadas en", figs)
