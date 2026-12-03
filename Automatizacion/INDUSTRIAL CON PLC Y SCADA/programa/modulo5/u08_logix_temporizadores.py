"""U8 — Rockwell Logix: TON, RTO y CTU como estructuras con bits (EN, TT, DN, ACC, PRE)."""
from plc import TON_AB, RTO_AB, CTU_AB, TON

print("1) TON Timer_1 con PRE = 3000 ms; el renglón es verdadero de 1 a 5 s y de 6 a 7 s")
tmr = TON_AB(3000)
print(f"   {'t (s)':>5} {'renglón':>7} {'EN':>3} {'TT':>3} {'DN':>3} {'ACC':>5}")
for k in range(0, 17):
    t = k * 0.5
    rung = 1.0 <= t < 5.0 or 6.0 <= t < 7.0
    tmr(rung, 500)
    if k % 2 == 0 or t in (4.0, 4.5, 5.0):
        print(f"   {t:5.1f} {int(rung):>7} {int(tmr.EN):>3} {int(tmr.TT):>3} {int(tmr.DN):>3} {tmr.ACC:>5}")
print("   Entre 6 y 7 s el renglón vuelve a 1 pero ACC parte de 0: TON no acumula.")

print("\n2) RTO: horas de marcha de la bomba P-101 (aviso de mantenimiento a las 2 h simuladas)")
horas = RTO_AB(2 * 3600 * 1000)
marcha = [(0, 3000, True), (3000, 4200, False), (4200, 8400, True)]     # (desde s, hasta s, en marcha)
for t0, t1, en in marcha:
    for _ in range(int((t1 - t0) / 60)):
        horas(en, 60_000)
    print(f"   {t0:5d}–{t1:5d} s bomba {'en marcha' if en else 'parada   '} -> ACC = {horas.ACC / 3.6e6:4.2f} h, DN = {int(horas.DN)}")
horas.RES()
print(f"   Tras el mantenimiento: RES -> ACC = {horas.ACC}, DN = {int(horas.DN)}")

print("\n3) CTU de cajas con PRE = 12 y reinicio por RES")
cnt = CTU_AB(12)
sensor = [k % 2 == 1 for k in range(30)]                                   # 15 flancos
for s in sensor:
    cnt(s)
print(f"   15 pulsos -> ACC = {cnt.ACC}, DN = {int(cnt.DN)} (DN se activa en 12 y el contador sigue contando)")
cnt.RES()
print(f"   RES -> ACC = {cnt.ACC}, DN = {int(cnt.DN)}")

print("\n4) El mismo temporizador en los dos mundos")
siemens, rockwell = TON(3.0), TON_AB(3000)
for k in range(8):
    siemens(True, 0.5), rockwell(True, 500)
print(f"   Siemens TON (IEC, instancia en un DB): PT = T#3S, ET = {siemens.et:.1f} s, Q = {int(siemens.q)}")
print(f"   Rockwell TON (tag tipo TIMER):          PRE = {rockwell.PRE}, ACC = {rockwell.ACC}, DN = {int(rockwell.DN)}")
equiv = [("Q", ".DN"), ("ET", ".ACC (ms, DINT)"), ("PT", ".PRE (ms, DINT)"), ("IN (entrada)", ".EN (refleja el renglón)"),
         ("— (no existe)", ".TT (temporizando)"), ("TONR (S7-1200/1500)", "RTO"), ("R de CTU", "instrucción RES aparte")]
for s, r in equiv:
    print(f"   {s:22} <-> {r}")
