"""U3 — Mando, protección y potencia; lectura de tags ISA en un P&ID."""
import math
from plc import RS, SR, TON

print("1) Corriente nominal de un motor trifásico y ajuste del relé térmico")
print("   I = P / (sqrt(3)·V·eta·cos phi)")
for p_kw, v, eta, fp in [(5.5, 220, 0.88, 0.85), (5.5, 440, 0.88, 0.85), (22, 440, 0.92, 0.87)]:
    i = p_kw * 1000 / (math.sqrt(3) * v * eta * fp)
    print(f"   {p_kw:5.1f} kW a {v} V -> In = {i:5.1f} A; térmico ajustado a {i:5.1f} A "
          f"(arranque directo: pico ~{6 * i:5.0f} A)")

print("\n2) Marcha/paro con enclavamiento. ¿Qué pasa si se pulsan marcha y paro a la vez?")
secuencia = [("reposo", 0, 0), ("marcha", 1, 0), ("suelta", 0, 0),
             ("ambos", 1, 1), ("suelta", 0, 0), ("paro", 0, 1)]
q_rs = q_sr = False
print(f"   {'evento':8} {'RS (prior. paro)':>16} {'SR (prior. marcha)':>18}")
for ev, marcha, paro in secuencia:
    q_rs, q_sr = RS(marcha, paro, q_rs), SR(marcha, paro, q_sr)
    print(f"   {ev:8} {('ON' if q_rs else 'off'):>16} {('ON' if q_sr else 'off'):>18}")
print("   -> En marcha/paro se usa prioridad al PARO (RS). Y el pulsador de paro es NC:")
print("      si se corta el cable, el PLC lee 0 = paro (falla segura).")

print("\n3) Arranque estrella-triángulo: KM1 línea, KM2 estrella, KM3 triángulo")
t_est, ton, dt = 4.0, TON(4.0), 0.5
ton_pausa = TON(0.1)           # tiempo muerto entre abrir KM2 y cerrar KM3
km1 = km2 = km3 = False
print("   t(s)  KM1 KM2 KM3")
for k in range(13):
    t = k * dt
    marcha = t >= 0.5
    km1 = marcha
    fin_estrella = ton(km1, dt)
    km2 = km1 and not fin_estrella and not km3          # enclavamiento eléctrico con KM3
    km3 = km1 and ton_pausa(fin_estrella and not km2, dt) and not km2
    if k % 2 == 0 or 4.0 <= t <= 5.5:
        print(f"   {t:4.1f}   {int(km1)}   {int(km2)}   {int(km3)}")
print("   KM2 y KM3 nunca están en 1 a la vez: el enclavamiento evita el cortocircuito.")

print("\n4) Decodificador de tags ISA-5.1 (primera letra = variable; siguientes = función)")
VAR = {"F": "caudal", "L": "nivel", "P": "presión", "T": "temperatura", "A": "análisis",
       "H": "manual", "S": "velocidad", "Y": "evento/estado", "Z": "posición"}
FUN = {"T": "transmisor", "I": "indicador", "C": "controlador", "V": "válvula", "E": "elemento primario",
       "S": "interruptor", "A": "alarma", "R": "registrador", "Y": "relé/convertidor",
       "H": "alto", "L": "bajo", "Q": "totalizador"}
for tag in ("LIC-101", "FT-103", "FCV-111", "PSH-201", "TY-112", "LAHH-104", "FQI-301"):
    letras, lazo = tag.split("-")
    texto = [VAR[letras[0]]]
    resto = letras[1:]
    if resto.startswith("CV"):
        texto.append("válvula de control")
        resto = resto[2:]
    for i, c in enumerate(resto):
        if c == "Q" and i == 0:
            texto.append("totalizador")
        elif c == "H" and i > 0 and resto[i - 1] == "H":
            texto[-1] = "muy alto"
        else:
            texto.append(FUN[c])
    print(f"   {tag:9} lazo {lazo}: " + ", ".join(texto))
