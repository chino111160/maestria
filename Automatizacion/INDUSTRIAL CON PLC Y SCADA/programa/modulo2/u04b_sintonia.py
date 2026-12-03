"""U4 — Sintonía: prueba al escalón, modelo FOPDT y comparación ZN vs Lambda."""
import matplotlib.pyplot as plt
from plc import FOPDT, PID, fopdt_dos_puntos, sintonia_zn, sintonia_lambda, metricas

DT = 1.0
REAL = dict(k=0.8, tau=120.0, theta=25.0)       # horno: °C por % de potencia; s

# 1) Prueba al escalón en lazo abierto (manual): potencia 30 % -> 50 %
proc = FOPDT(**REAL, dt=DT, y0=45.0, u0=30.0)
t, y = [], []
for k in range(900):
    t.append(k * DT), y.append(proc.paso(50.0))
k, tau, theta = fopdt_dos_puntos(t, y, du=20.0)
print("1) Prueba al escalón (30 % -> 50 % de potencia)")
print(f"   temperatura: {y[0]:.1f} -> {y[-1]:.1f} °C")
print(f"   Modelo identificado: K = {k:.3f} °C/%, tau = {tau:.1f} s, theta = {theta:.1f} s")
print(f"   (proceso real:       K = {REAL['k']}, tau = {REAL['tau']}, theta = {REAL['theta']})")
print(f"   Relación theta/tau = {theta / tau:.2f} (si > 0.5 el proceso es difícil para un PID)")

sintonias = {
    "Ziegler-Nichols PID": sintonia_zn(k, tau, theta),
    "Lambda PI (λ = τ)": sintonia_lambda(k, tau, theta, lam=tau),
    "Lambda PI (λ = 3θ)": sintonia_lambda(k, tau, theta, lam=3 * theta),
}

print("\n2) Lazo cerrado: SP 61 -> 70 °C en t = 0; perturbación −10 % de potencia en t = 900 s")
print(f"   {'Sintonía':22} {'Kp':>5} {'Ti(s)':>6} {'Td(s)':>6} {'IAE':>6} {'sobreimp.':>9} {'t_est(s)':>8} {'desvío pert.':>12}")
fig, ax = plt.subplots(figsize=(8, 3.5))
for nombre, (kp, ti, td) in sintonias.items():
    proc = FOPDT(**REAL, dt=DT, y0=61.0, u0=50.0)   # equilibrio inicial
    pid = PID(kp, ti, td, dt=DT)
    pid.manual(50.0), pid(61.0, 61.0), pid.retomar_auto()
    ts, ys = [], []
    for n in range(1800):
        u = pid(70.0, proc.y)
        ys.append(proc.paso(u - (10.0 if n >= 900 else 0.0)))
        ts.append(n * DT)
    iae, sob, test = metricas(ts[:900], ys[:900], 70.0)
    desv = 70.0 - min(ys[900:])
    print(f"   {nombre:22} {kp:5.2f} {ti:6.1f} {td:6.1f} {iae:6.0f} {sob:8.1f}% {test:8.0f} {desv:10.2f} °C")
    ax.plot(ts, ys, lw=1, label=nombre)
ax.axhline(70, color="k", ls=":", lw=0.8)
ax.set_xlabel("tiempo (s)"), ax.set_ylabel("temperatura (°C)"), ax.legend(fontsize=8)
ax.set_title("Cambio de SP y rechazo de perturbación")
fig.tight_layout(), fig.savefig("figs/u04b_sintonia.png", dpi=110)
print("Figura: figs/u04b_sintonia.png")
