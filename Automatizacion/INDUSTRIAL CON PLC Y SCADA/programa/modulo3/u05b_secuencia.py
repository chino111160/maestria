"""U5 — Secuencia automática (estilo GRAFCET) de un tanque mezclador por lotes.
Etapas: 0 espera -> 1 llenar A -> 2 llenar B -> 3 mezclar -> 4 vaciar -> 0.
Enclavamientos: nunca dos válvulas abiertas a la vez; el agitador solo con nivel > 30 %.
Un contador detiene la planta tras 3 lotes."""
from plc import TON, CTU, RS

DT = 0.5                                     # s (ciclo del ejemplo)
nivel = 0.0                                  # %
etapa = 0
t_mezcla, lotes, en_marcha = TON(10.0), CTU(3), False
anterior, t = None, 0.0
eventos = []

while t < 400:
    pulsador = 5.0 <= t < 6.0                    # el operador pulsa marcha una sola vez
    en_marcha = RS(pulsador, lotes.q, en_marcha) # modo automático enclavado hasta completar 3 lotes
    emergencia = False
    lsh_a, lsh_b, lsl = nivel >= 40, nivel >= 80, nivel <= 2  # interruptores de nivel

    fin_lote = etapa == 4 and lsl                # se evalúa ANTES de cambiar de etapa

    # ── transiciones (se evalúan con las entradas de ESTE ciclo) ──
    if emergencia:
        etapa = 0
    elif etapa == 0 and en_marcha and not lotes.q:
        etapa = 1
    elif etapa == 1 and lsh_a:
        etapa = 2
    elif etapa == 2 and lsh_b:
        etapa = 3
    elif etapa == 3 and t_mezcla.q:
        etapa = 4
    elif etapa == 4 and lsl:
        etapa = 0

    # ── acciones de cada etapa ──
    xv_a = etapa == 1
    xv_b = etapa == 2
    xv_salida = etapa == 4
    agitador = etapa == 3 and nivel > 30          # enclavamiento de proceso
    t_mezcla(etapa == 3, DT)
    lotes(fin_lote)                               # cuenta un lote al terminar el vaciado

    assert xv_a + xv_b + xv_salida <= 1, "dos válvulas abiertas a la vez"

    # ── planta (simulada) ──
    nivel += (2.0 * xv_a + 1.5 * xv_b - 3.0 * xv_salida) * DT
    nivel = min(max(nivel, 0.0), 100.0)

    if etapa != anterior:
        eventos.append((t, etapa, nivel, lotes.cv))
        anterior = etapa
    t += DT

NOMBRES = {0: "espera", 1: "llenar A", 2: "llenar B", 3: "mezclar", 4: "vaciar"}
print(f"{'t (s)':>6}  {'etapa':10} {'nivel %':>7} {'lotes':>5}")
for t_ev, e, n, c in eventos:
    print(f"{t_ev:6.1f}  {e} {NOMBRES[e]:8} {n:7.1f} {c:5d}")
print(f"\nTras {t:.0f} s: contador CV = {lotes.cv}, PV = {lotes.pv} -> Q = {lotes.q}; el modo automático"
      " se desenclava (RS con prioridad al reset) y la planta queda en espera.")
print("Duración de un lote = llenar A 20 s + llenar B 26.7 s + mezclar 10 s + vaciar 26.7 s ≈ 83 s")
