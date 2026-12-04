"""Paso 56: ¿por que QAOA no mejoraba al subir p en el paso 7? Comparacion de optimizadores.

En el paso 7 (Adam, 250 pasos, paso 0,03, 5 arranques pequenos) <C> apenas bajo de p=1 a p=3
(53,75 -> 53,47). Aqui se prueban, sobre la MISMA funcion de costo y con el QAOA en vector de
estado de qubo_red.py (verificado contra PennyLane en el paso 54):
  A. 'adam-p7'   : el esquema del paso 7, para reproducirlo.
  B. 'aleatorio' : L-BFGS-B desde 6 arranques aleatorios, independiente para cada p.
  C. 'interp'    : INTERP (Zhou et al., 2020): los angulos optimos de p se interpolan
                   linealmente a p+1 y se refinan con L-BFGS-B (un solo arranque por p).
  D. 'cobyla'    : COBYLA (sin gradiente) desde 6 arranques aleatorios.
Hasta p = 6, en el juguete del paso 7 y en 4 mallas de 12 intersecciones (2 de cada familia
del paso 55). Se mide la energia residual r = (<C> - optimo)/(promedio - optimo), P(optimo)
y el numero de evaluaciones del circuito. Datos SINTETICOS.
"""
import numpy as np
from scipy.optimize import minimize

import qubo_red as qr

P_MAX = 6


def preparar(E):
    En = (E - E.mean()) / E.std()
    return En


def evaluador(En, n):
    cuenta = [0]

    def f(th):
        cuenta[0] += 1
        p = len(th) // 2
        return float(np.abs(qr.estado_qaoa(En, n, th[:p], th[p:])) ** 2 @ En)
    return f, cuenta


def grad_fd(f, th, h=1e-6):
    f0 = f(th)
    g = np.zeros_like(th)
    for k in range(th.size):
        t = th.copy(); t[k] += h
        g[k] = (f(t) - f0) / h
    return f0, g


def adam_p7(f, p, rng):
    """Adam como en el paso 7: 250 pasos, paso 0,03, arranque uniforme en [0, 0,5]."""
    mejor = None
    for _ in range(5):
        th = rng.uniform(0, 0.5, 2 * p)
        m = np.zeros_like(th); v = np.zeros_like(th)
        for t in range(1, 251):
            _, g = grad_fd(f, th)
            m = 0.9 * m + 0.1 * g; v = 0.999 * v + 0.001 * g * g
            th = th - 0.03 * (m / (1 - 0.9 ** t)) / (np.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
        val = f(th)
        if mejor is None or val < mejor[0]:
            mejor = (val, th)
    return mejor[1]


def multiarranque(f, p, rng, metodo):
    mejor = None
    for _ in range(6):
        th0 = np.r_[rng.uniform(0, 1.0, p), rng.uniform(0, np.pi / 2, p)]
        r = minimize(f, th0, method=metodo, options={"maxiter": 2000} if metodo == "COBYLA" else {})
        if mejor is None or r.fun < mejor.fun:
            mejor = r
    return mejor.x


def interp(th, p):
    """Angulos de p capas -> p+1 capas (INTERP, Zhou et al. 2020, ec. B1)."""
    def una(a):
        a = np.r_[0.0, a, 0.0]
        return np.array([(i / p) * a[i] + ((p - i) / p) * a[i + 1] for i in range(p + 1)])
    return np.r_[una(th[:p]), una(th[p:])]


def correr(nombre, E, n, opt, rng_semilla=0):
    En = preparar(E)
    filas = {}
    th_prev = None
    for p in range(1, P_MAX + 1):
        f, cuenta = evaluador(En, n)
        rng = np.random.default_rng(rng_semilla + p)
        if nombre == "adam-p7":
            if p > 3:
                break
            th = adam_p7(f, p, rng)
        elif nombre == "aleatorio":
            th = multiarranque(f, p, rng, "L-BFGS-B")
        elif nombre == "cobyla":
            th = multiarranque(f, p, rng, "COBYLA")
        else:   # interp
            if p == 1:
                th = multiarranque(f, 1, rng, "L-BFGS-B")
            else:
                th = minimize(f, interp(th_prev, p - 1), method="L-BFGS-B").x
            th_prev = th
        pr = np.abs(qr.estado_qaoa(En, n, th[:p], th[p:])) ** 2
        c = float(pr @ E)
        filas[p] = ((c - opt) / (E.mean() - opt), float(pr[np.isclose(E, opt)].sum()), cuenta[0], c)
    return filas


def instancias():
    # juguete del paso 7 (mismo sorteo que 54_qubo_red_general.py)
    rng = np.random.default_rng(42)
    cols = 4
    idx = lambda r, c: r * cols + c
    ar = []
    for r in range(2):
        for c in range(cols):
            if c + 1 < cols: ar.append((idx(r, c), idx(r, c + 1), "corredor"))
            if r + 1 < 2: ar.append((idx(r, c), idx(r + 1, c), "conflicto"))
    d0 = rng.integers(2, 10, 8); d1 = rng.integers(2, 10, 8)
    W = {a[:2]: int(rng.integers(2, 7)) for a in ar}
    yield "juguete paso 7 (N=8)", qr.Red([[a, b] for a, b in zip(d0, d1)],
                                         [(i, j, t, W[(i, j)]) for i, j, t in ar])
    for frustrada in (False, True):
        for k in range(2):
            r = np.random.default_rng(1000 * 12 + 17 * k + frustrada)   # mismas instancias del paso 55
            while True:
                red = qr.red_malla(3, 4, r, diagonales=0.6 if frustrada else 0.0)
                if (qr.frustracion(qr.a_qubo(red)) is not None) == frustrada:
                    break
            yield f"malla 3x4 {'frustrada' if frustrada else 'sin frustracion'} #{k}", red


resumen = {m: {p: [] for p in range(1, P_MAX + 1)} for m in ("adam-p7", "aleatorio", "interp", "cobyla")}
for nombre_inst, red in instancias():
    q = qr.a_qubo(red)
    opt, _, E = qr.exacto(q)
    print(f"\n== {nombre_inst}: optimo {opt:.0f}, promedio {E.mean():.2f} ==")
    print(f"{'metodo':<10} " + " ".join(f"{'p=' + str(p):>17}" for p in range(1, P_MAX + 1)))
    for metodo in ("adam-p7", "aleatorio", "interp", "cobyla"):
        filas = correr(metodo, E, q.n, opt)
        for p, v in filas.items():
            resumen[metodo][p].append(v)
        celdas = [f"r={filas[p][0]:.3f} P={filas[p][1]:.3f}" if p in filas else f"{'-':>17}"
                  for p in range(1, P_MAX + 1)]
        print(f"{metodo:<10} " + " ".join(f"{c:>17}" for c in celdas))
        if nombre_inst.startswith("juguete") and metodo == "adam-p7":
            print(f"{'':<10} <C> = " + " / ".join(f"{filas[p][3]:.2f}" for p in filas)
                  + "   (paso 7 con PennyLane: 53,75 / 53,62 / 53,47)")

print("\n== Promedio sobre las 5 instancias: energia residual r (0 = optimo, 1 = azar), P(optimo) y evaluaciones ==")
for metodo, d in resumen.items():
    celdas = []
    for p in range(1, P_MAX + 1):
        if d[p]:
            a = np.array(d[p])
            celdas.append(f"r={a[:, 0].mean():.3f} P={a[:, 1].mean():.3f} ev={a[:, 2].mean():.0f}")
    print(f"{metodo:<10} " + " | ".join(celdas))
