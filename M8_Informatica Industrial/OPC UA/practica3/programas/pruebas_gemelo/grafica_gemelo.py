"""Grafica y resumen de las pruebas de control ON/OFF contra el gemelo digital (DTSistemaMultitanque, modo servidor)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

aqui = Path(__file__).parent


def leer(nombre):
    with open(aqui / nombre, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    col = lambda k: [float(r[k]) for r in filas]
    return col("t_s"), col("Nivel1_cm"), col("Nivel2_cm"), col("CtrlSValve"), col("Setpoint_cm"), filas


def resumen(nombre, t0_banda):
    t, n1, n2, s, sp, filas = leer(nombre)
    cambios = [t[i] for i in range(1, len(s)) if s[i] != s[i - 1]]
    aperturas = [t[i] for i in range(1, len(s)) if s[i] == 1 and s[i - 1] == 0]
    periodos = [b - a for a, b in zip(aperturas, aperturas[1:])]
    i0 = next(i for i, x in enumerate(t) if x >= t0_banda)
    print(f"{nombre}: {len(t)} muestras, {t[-1]:.0f} s | cambios de solenoide: {len(cambios)} | "
          f"aperturas: {len(aperturas)} | periodos entre aperturas (s): {[round(p) for p in periodos]}")
    print(f"   N1 tras t={t0_banda:.0f} s: min {min(n1[i0:]):.2f}, max {max(n1[i0:]):.2f} cm | "
          f"N2 final {n2[-1]:.2f} cm, max {max(n2):.2f} cm")


resumen("control_onoff_gemelo_sp15.csv", 60)
resumen("control_onoff_gemelo_sp20.csv", 40)

fig, ax = plt.subplots(2, 1, figsize=(8, 6), sharex=False)
for a, (nombre, sp) in zip(ax, [("control_onoff_gemelo_sp15.csv", 15), ("control_onoff_gemelo_sp20.csv", 20)]):
    t, n1, n2, s, _, _ = leer(nombre)
    a.plot(t, n1, color="#2a6f97", lw=1.5, label="Nivel tanque 1")
    a.plot(t, n2, color="#6b8f71", lw=1.2, label="Nivel tanque 2")
    a.axhline(sp, color="grey", ls="--", lw=1, label=f"Setpoint {sp} cm")
    a.axhspan(sp - 1, sp + 1, color="grey", alpha=0.15, label="Banda ±1 cm")
    a2 = a.twinx()
    a2.step(t, s, color="#c1440e", lw=1, where="post", alpha=0.7)
    a2.set_ylim(-0.1, 4); a2.set_yticks([0, 1]); a2.set_yticklabels(["cerrada", "abierta"], fontsize=7, color="#c1440e")
    a.set_ylabel("cm"); a.set_title(f"Gemelo digital, control ON/OFF con setpoint {sp} cm", fontsize=10)
    a.legend(fontsize=7, loc="upper left")
ax[1].set_xlabel("tiempo (s)")
fig.tight_layout()
fig.savefig(aqui / "grafica_gemelo.png", dpi=150)
print("grafica_gemelo.png guardada")
