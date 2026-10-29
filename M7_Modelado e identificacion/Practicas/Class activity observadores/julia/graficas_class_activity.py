"""Grafica los CSV que exporta class_activity_observador.jl (carpeta datos/)."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

base = Path(__file__).parent
figs = base / "figs"
figs.mkdir(exist_ok=True)
e = np.genfromtxt(base / "datos" / "escalon.csv", delimiter=",", names=True)
r = np.genfromtxt(base / "datos" / "ruido.csv", delimiter=",", names=True)

fig, ax = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
ax[0].plot(e["t"], e["y_true"], "k", lw=1.4, label="estado real")
ax[0].plot(e["t"], e["y_bes"], "r--", lw=1.4, label="observador ζ=0.7")
ax[0].plot(e["t"], e["y_db"], "b:", lw=1.6, label="deadbeat")
ax[0].axhline(1, color="0.6", lw=1); ax[0].set(ylabel="y", title="Escalón r = 1"); ax[0].legend(loc="lower right")
ax[1].plot(e["t"], e["u_true"], "k", lw=1.4); ax[1].plot(e["t"], e["u_bes"], "r--", lw=1.4)
ax[1].plot(e["t"], e["u_db"], "b:", lw=1.6); ax[1].set(ylabel="u")
ax[2].semilogy(e["t"], e["e_bes"] + 1e-16, "r", lw=1.4); ax[2].semilogy(e["t"], e["e_db"] + 1e-16, "b", lw=1.4)
ax[2].set(ylabel="||x - x̃||", xlabel="t [s]", ylim=(1e-12, 1))
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(figs / "ca_escalon_julia.png", dpi=150)

fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
ax[0].plot(r["t"], r["y_bes"], "r", lw=1, label="observador ζ=0.7"); ax[0].plot(r["t"], r["y_db"], "b", lw=1, label="deadbeat")
ax[0].axhline(1, color="k", ls=":"); ax[0].set(ylabel="y", title="Con ruido de medición (σ = 0.02)"); ax[0].legend()
ax[1].plot(r["t"], r["u_bes"], "r", lw=1); ax[1].plot(r["t"], r["u_db"], "b", lw=1); ax[1].set(ylabel="u", xlabel="t [s]")
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(figs / "ca_ruido_julia.png", dpi=150)
print("Figuras guardadas en", figs)
