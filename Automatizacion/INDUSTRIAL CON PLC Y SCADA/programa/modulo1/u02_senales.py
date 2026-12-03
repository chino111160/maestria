"""U2 — Señales industriales: 4-20 mA, cuentas del PLC, linealización y raíz cuadrada."""
from plc import (ma_a_ing, ing_a_ma, estado_namur, norm_x, scale_x, S7_NOMINAL,
                 pt100_r, pt100_t, caudal_dp)

print("1) Transmisor de nivel LT-101: 0–4 m en 4–20 mA")
for ma in (2.0, 3.7, 4.0, 8.0, 12.0, 20.0, 20.8, 22.0):
    print(f"  {ma:5.1f} mA -> {ma_a_ing(ma, 0, 4):6.3f} m   [{estado_namur(ma)}]")
print(f"  Inverso: 2.5 m -> {ing_a_ma(2.5, 0, 4):.2f} mA")

print("\n2) Lo que ve el PLC Siemens: 4–20 mA -> 0..27648 cuentas -> NORM_X/SCALE_X")
for ma in (4.0, 12.0, 20.0):
    cuentas = round((ma - 4) / 16 * S7_NOMINAL)
    nivel = scale_x(0.0, norm_x(0, cuentas, S7_NOMINAL), 4.0)
    print(f"  {ma:4.1f} mA = {cuentas:5d} cuentas -> {nivel:.3f} m")
res = 4.0 / S7_NOMINAL * 1000
print(f"  Resolución: 4 m / 27648 = {res:.3f} mm por cuenta")

print("\n3) Pt100: linealización. Aproximación lineal (alfa = 0.00385) vs Callendar–Van Dusen")
print(f"  {'T real °C':>9} {'R (ohm)':>8} {'T lineal':>8} {'error':>6}")
for t in (0, 50, 100, 200, 400):
    r = pt100_r(t)
    t_lin = (r / 100 - 1) / 0.00385
    print(f"  {t:9.0f} {r:8.3f} {t_lin:8.2f} {t_lin - t:6.2f}")
print(f"  CVD inversa en 175.86 ohm -> {pt100_t(175.86):.2f} °C (exacta)")

print("\n4) Caudal por placa orificio: el transmisor mide dP, el caudal es la raíz")
print("   FT-103: dP 0–250 mbar <-> Q 0–60 m3/h; corte de bajo caudal al 5 %")
for frac in (0.0, 0.002, 0.01, 0.25, 0.5, 1.0):
    dp = frac * 250
    q_lin = 60 * frac
    q = caudal_dp(dp, 250, 60, corte=0.05)
    print(f"  dP = {dp:6.1f} mbar ({frac:6.1%}) -> Q = {q:5.2f} m3/h   (si se olvida la raíz: {q_lin:5.2f})")
