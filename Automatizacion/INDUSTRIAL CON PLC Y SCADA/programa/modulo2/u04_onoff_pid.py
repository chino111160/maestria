"""U4 — Control de nivel: ON/OFF con histéresis vs PI con variador de velocidad."""
import matplotlib.pyplot as plt
from plc import Tanque, PID

DT, T_FIN, SP = 1.0 / 60, 120.0, 2.0           # paso 1 s, 2 h de simulación, SP 2 m
Q_BOMBA = 1.2                                   # m3/min a plena velocidad


def apertura(t):                                # demanda: la válvula de salida cambia a los 60 min
    return 0.8 if t < 60 else 1.1


def onoff(hist):
    tq, h, encendida, arranques, t, ts, hs = Tanque(), [], False, 0, 0.0, [], []
    while t < T_FIN:
        lvl = tq.h
        if not encendida and lvl < SP - hist / 2:
            encendida, arranques = True, arranques + 1
        elif encendida and lvl > SP + hist / 2:
            encendida = False
        tq.paso(Q_BOMBA if encendida else 0.0, apertura(t), DT)
        ts.append(t), hs.append(tq.h)
        t += DT
    err = max(abs(x - SP) for x in hs[len(hs) // 4:])
    return ts, hs, arranques, err


def pi():
    tq, pid, t, ts, hs, us = Tanque(), PID(kp=200, ti=4, dt=DT), 0.0, [], [], []   # Kp en %/m, Ti en min
    while t < T_FIN:
        u = pid(SP, tq.h)                        # % de velocidad del variador
        tq.paso(Q_BOMBA * u / 100, apertura(t), DT)
        ts.append(t), hs.append(tq.h), us.append(u)
        t += DT
    err = max(abs(x - SP) for x in hs[len(hs) // 4:])
    return ts, hs, us, err


print(f"Tanque 2 m², SP = {SP} m, bomba {Q_BOMBA} m3/min, cambio de demanda a los 60 min\n")
print(f"{'Estrategia':24} {'arranques/h':>11} {'desvío máx (m)':>14}")
resultados = {}
for hist in (0.05, 0.2, 0.5):
    ts, hs, n, err = onoff(hist)
    resultados[f"ON/OFF h={hist}"] = (ts, hs)
    print(f"{'ON/OFF histéresis ' + str(hist) + ' m':24} {n / (T_FIN / 60):11.1f} {err:14.3f}")
ts, hs, us, err = pi()
resultados["PI + variador"] = (ts, hs)
print(f"{'PI + variador':24} {'0 (continuo)':>11} {err:14.3f}")
print(f"Velocidad del variador: {us[3500]:.0f} % antes y {us[-1]:.0f} % después del cambio de demanda")

fig, ax = plt.subplots(figsize=(8, 3.5))
for nombre, (t, h) in resultados.items():
    if "0.05" in nombre:
        continue
    ax.plot(t, h, label=nombre, lw=1)
ax.axhline(SP, color="k", ls=":", lw=0.8)
ax.set_xlabel("tiempo (min)"), ax.set_ylabel("nivel (m)"), ax.legend(fontsize=8)
ax.set_title("Nivel: ON/OFF con histéresis vs PI")
fig.tight_layout(), fig.savefig("figs/u04_onoff_pid.png", dpi=110)
print("Figura: figs/u04_onoff_pid.png")
