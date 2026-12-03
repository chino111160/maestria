"""U7 — Lazo de temperatura «a la Siemens»: entrada analógica en cuentas -> NORM_X/SCALE_X
-> PID en un OB cíclico -> salida continua (tiristor) o PWM (relé de estado sólido)."""
import matplotlib.pyplot as plt
from plc import FOPDT, PID, norm_x, scale_x, S7_NOMINAL, sintonia_lambda

DT = 0.1                                            # s: paso de simulación = ciclo del OB30
K, TAU, THETA, T_AMB = 1.5, 180.0, 10.0, 25.0       # horno: °C/% de potencia
SP, T_FIN = 120.0, 1500.0
kp, ti, _ = sintonia_lambda(K, TAU, THETA, lam=3 * THETA)
print(f"Horno: K = {K} °C/%, tau = {TAU} s, theta = {THETA} s; sintonía Lambda PI: Kp = {kp:.2f} %/°C, Ti = {ti:.0f} s")


def lectura_plc(temp):
    """TT: 0–200 °C en 4–20 mA; el módulo entrega cuentas enteras 0..27648."""
    cuentas = int(round((temp - 0.0) / 200.0 * S7_NOMINAL))
    return scale_x(0.0, norm_x(0, cuentas, S7_NOMINAL), 200.0)


def simular(modo, periodo_pwm=None):
    horno = FOPDT(K, TAU, THETA, DT, y0=T_AMB, u0=0.0)
    t_alg = periodo_pwm if modo == "pwm" else DT       # tiempo de muestreo del algoritmo PID
    pid = PID(kp, ti, dt=t_alg)
    ts, ys, u, fase = [], [], 0.0, 0.0
    for n in range(int(T_FIN / DT)):
        t = n * DT
        if modo == "continua" or abs(t / t_alg - round(t / t_alg)) < 1e-9:
            u = pid(SP, lectura_plc(horno.y))
            fase = 0.0
        if modo == "pwm":                                 # el SSR conduce u % del período
            potencia = 100.0 if fase < u / 100.0 * periodo_pwm - 1e-9 else 0.0
            fase += DT
        else:
            potencia = u
        ts.append(t), ys.append(horno.paso(potencia))
    estable = ys[int(1000 / DT):]
    return ts, ys, max(estable) - min(estable), sum(estable) / len(estable)


print(f"\nResolución de la medición: 200 °C / 27648 = {200 / S7_NOMINAL * 1000:.1f} m°C por cuenta")
print(f"\n{'Salida':26} {'rizado pico-pico':>16} {'media (SP 120)':>14}")
fig, ax = plt.subplots(figsize=(8, 3.5))
for nombre, modo, per in (("continua (tiristor)", "continua", None), ("PWM período 2 s (SSR)", "pwm", 2.0),
                          ("PWM período 30 s", "pwm", 30.0)):
    ts, ys, rizo, media = simular(modo, per)
    print(f"{nombre:26} {rizo:13.3f} °C {media:11.2f} °C")
    ax.plot(ts, ys, lw=1, label=nombre)
ax.axhline(SP, color="k", ls=":", lw=0.8)
ax.set_xlabel("tiempo (s)"), ax.set_ylabel("°C"), ax.legend(fontsize=8)
ax.set_title("Horno con PID: salida continua vs PWM")
fig.tight_layout(), fig.savefig("figs/u07_pid_compact.png", dpi=110)
print("Figura: figs/u07_pid_compact.png")
print("\nConclusión: si el período PWM es mucho menor que tau (2 s << 180 s) el horno «filtra»")
print("los pulsos: con el SSR el rizado queda por debajo de 1 °C. Con 30 s el rizado ya es de")
print("varios grados y la media se aleja del SP, porque el PID solo corrige una vez por período.")
