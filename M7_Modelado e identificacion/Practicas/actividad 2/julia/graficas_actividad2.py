"""Grafica los CSV que exporta actividad2_minimos_cuadrados.jl (carpeta datos/)."""
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

base = Path(__file__).parent
figs = base / "figs"
figs.mkdir(exist_ok=True)

raw = np.genfromtxt(base / "datos" / "ajuste.csv", delimiter=",", names=True)
u0, y0 = raw["u0"], raw["y0"]
ns = sorted(int(m.group(1)) for c in raw.dtype.names if (m := re.fullmatch(r"yhat_n(\d+)", c)))

fig, ax = plt.subplots(1, len(ns), figsize=(12, 3.8))
for a, n in zip(ax, ns):
    a.plot(u0, y0, "b", lw=2, label="$y_0$ (real)")
    a.plot(u0, raw[f"yhat_n{n}"], "r--", lw=2, label=r"$\hat{y}$")
    a.set(xlabel="$u_0$", ylabel="y", title=f"n = {n}")
    a.legend(loc="upper left")
fig.suptitle("Actividad 2: ajuste polinomial por mínimos cuadrados")
fig.tight_layout()
fig.savefig(figs / "actividad2_ajuste_julia.png", dpi=150)

fig, ax = plt.subplots(1, len(ns), figsize=(12, 3.8))
for a, n in zip(ax, ns):
    e = raw[f"e_n{n}"]
    a.plot(u0, e, "k", lw=1.5)
    a.axhline(0, color="r", ls=":")
    a.set(xlabel="$u_0$", ylabel="e(t) = y0 - yhat", title=f"n = {n} (ECM = {np.mean(e**2):.3g})")
fig.suptitle("Actividad 2: señal de error por orden del modelo")
fig.tight_layout()
fig.savefig(figs / "actividad2_error_julia.png", dpi=150)

d = np.genfromtxt(base / "datos" / "ecm_vs_n.csv", delimiter=",", names=True)
fig, a = plt.subplots(figsize=(6, 4))
a.semilogy(d["n"], d["ecm"], "o-b", lw=2)
a.set(xlabel="orden del modelo n", ylabel="ECM (escala log)",
      title="Actividad 2: convergencia del ECM al aumentar n")
fig.tight_layout()
fig.savefig(figs / "actividad2_ecm_vs_n_julia.png", dpi=150)
print("Figuras guardadas en", figs)
