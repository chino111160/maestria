"""Paso 54: QUBO de coordinacion semaforica para una red GENERAL (N intersecciones, K_i planes).

Verifica la biblioteca qubo_red.py antes de usarla en el paso 55:
  A. Reproduce el juguete del paso 7 (malla 2x4, misma semilla): mismo optimo, mismos costos.
  B. QUBO == modelo original en todas las asignaciones; Ising == QUBO.
  C. QAOA en vector de estado propio == QAOA de PennyLane (mismos angulos).
  D. Corte minimo == fuerza bruta cuando no hay frustracion; se niega cuando la hay.
  E. Caso general one-hot (K_i = 2, 3 y 4 mezclados): la penalizacion A hace que el minimo
     sea siempre una asignacion valida, e ILP == fuerza bruta.
  F. Escala: ILP y recocido en redes que ya no se pueden simular (hasta 20x20 = 400 intersecciones).
Datos SINTETICOS; no usa la topologia ni los flujos de Cuenca.
"""
import itertools

import numpy as np
import pennylane as qml

import qubo_red as qr

ok = lambda c: "OK" if c else "FALLA"

# ---------------------------------------------------------------- A. juguete del paso 7
rng = np.random.default_rng(42)          # mismo orden de sorteos que 07_qubo_semaforico.py
n, filas, cols = 8, 2, 4
idx = lambda r, c: r * cols + c
ar = []
for r in range(filas):
    for c in range(cols):
        if c + 1 < cols: ar.append((idx(r, c), idx(r, c + 1), "corredor"))
        if r + 1 < filas: ar.append((idx(r, c), idx(r + 1, c), "conflicto"))
d0 = rng.integers(2, 10, n); d1 = rng.integers(2, 10, n)
W = {a[:2]: int(rng.integers(2, 7)) for a in ar}
red7 = qr.Red([[a, b] for a, b in zip(d0, d1)], [(i, j, t, W[(i, j)]) for i, j, t in ar])
q7 = qr.a_qubo(red7)
opt7, idx7, E7 = qr.exacto(q7)
print("== A. Juguete del paso 7 con la biblioteca general ==")
print(f"optimo {opt7:.0f} (paso 7: 42), promedio {E7.mean():.2f} (64,75), peor {E7.max():.0f} (86), "
      f"{len(idx7)} optimos (2) -> {ok(opt7 == 42 and np.isclose(E7.mean(), 64.75) and E7.max() == 86 and len(idx7) == 2)}")

# ---------------------------------------------------------------- B. QUBO == modelo, Ising == QUBO
print("\n== B. Consistencia de las formulaciones ==")
dif = max(abs(E7[z] - red7.costo(qr.bits(z, n))) for z in range(2 ** n))
const, hz, J = q7.a_ising()
Z = 1 - 2 * np.array([qr.bits(z, n) for z in range(2 ** n)])
Eis = const + Z @ hz + np.einsum("zi,ij,zj->z", Z, J, Z)
print(f"max |QUBO - modelo| sobre 256 estados = {dif:.1e} -> {ok(dif < 1e-9)}")
print(f"max |Ising - QUBO|  sobre 256 estados = {np.abs(Eis - E7).max():.1e} -> {ok(np.abs(Eis - E7).max() < 1e-9)}")

# ---------------------------------------------------------------- C. QAOA propio vs PennyLane
print("\n== C. QAOA en vector de estado propio frente a PennyLane ==")
ops = [qml.PauliZ(i) for i in range(n)] + [qml.PauliZ(i) @ qml.PauliZ(j)
                                            for i in range(n) for j in range(i + 1, n) if J[i, j]]
coef = list(hz) + [J[i, j] for i in range(n) for j in range(i + 1, n) if J[i, j]]
Hc = qml.dot(coef, ops) + const
dev = qml.device("default.qubit", wires=n)


@qml.qnode(dev)
def pl(gs, bs):
    for w in range(n): qml.Hadamard(wires=w)
    for g, b in zip(gs, bs):
        for i in range(n): qml.RZ(2 * g * hz[i], wires=i)
        for i in range(n):
            for j in range(i + 1, n):
                if J[i, j]: qml.IsingZZ(2 * g * J[i, j], wires=[i, j])
        for w in range(n): qml.RX(2 * b, wires=w)
    return qml.probs(wires=range(n))


gs, bs = [0.07, 0.13, 0.05], [0.6, 0.35, 0.2]
p_pl = np.array(pl(gs, bs))
p_mio = np.abs(qr.estado_qaoa(E7, n, gs, bs)) ** 2
print(f"p=3, angulos fijos: max |P_propio - P_PennyLane| = {np.abs(p_pl - p_mio).max():.1e}, "
      f"<C> = {p_mio @ E7:.4f} vs {p_pl @ E7:.4f} -> {ok(np.abs(p_pl - p_mio).max() < 1e-10)}")

# ---------------------------------------------------------------- D. corte minimo
print("\n== D. Corte minimo (flujo maximo, M5) ==")
fr = qr.frustracion(q7)
cm = qr.corte_minimo(q7)
print(f"juguete: frustracion = {fr}; corte minimo = {cm[0]:.0f}, asignacion valida con ese costo: "
      f"{red7.costo(list(cm[1])):.0f} -> {ok(np.isclose(cm[0], opt7) and np.isclose(red7.costo(list(cm[1])), opt7))}")
coinc = 0
negados = 0
for s in range(40):
    r = np.random.default_rng(s)
    red = qr.red_malla(3, 4, r, diagonales=0.0 if s < 20 else 0.6)
    q = qr.a_qubo(red)
    o, _, _ = qr.exacto(q)
    res = qr.corte_minimo(q)
    if res is None:
        negados += 1
    elif np.isclose(res[0], o) and np.isclose(red.costo(list(res[1])), o):
        coinc += 1
print(f"40 mallas 3x4 (20 sin diagonales, 20 con): corte minimo exacto en {coinc}, "
      f"negado por frustracion en {negados}; sin diagonales nunca hay frustracion -> "
      f"{ok(coinc + negados == 40 and coinc >= 20)}")

# ---------------------------------------------------------------- E. caso general one-hot
print("\n== E. Red general con K_i mezclados (codificacion one-hot) ==")
r = np.random.default_rng(7)
K = [2, 3, 4, 3, 2]                       # 5 intersecciones, 14 variables = 14 qubits
d = [r.integers(2, 10, k) for k in K]
s_carga = [np.linspace(0, 1, k) for k in K]
aristas = [(0, 1, "corredor", 4), (1, 2, "corredor", 3), (2, 3, "corredor", 5),
           (0, 3, "conflicto", 6), (1, 4, "conflicto", 4), (3, 4, "corredor", 2), (2, 4, "conflicto", 5)]
redg = qr.Red(d, aristas, s_carga)
qg = qr.a_qubo(redg)
optg, idxg, Eg = qr.exacto(qg)
planes_opt = qr.decodificar(qg, redg, qr.bits(int(idxg[0]), qg.n))
validas = list(itertools.product(*[range(k) for k in K]))
bf = min(redg.costo(list(p)) for p in validas)
print(f"N=5, K={K}: n = {qg.n} qubits, A = {qg.A:.0f}, {len(validas)} asignaciones validas de 2^{qg.n} = {2**qg.n}")
print(f"minimo del QUBO = {optg:.0f} en planes {planes_opt}; minimo del modelo original = {bf:.0f} -> "
      f"{ok(planes_opt is not None and np.isclose(optg, bf))}")
dif = max(abs(qg.energia(np.array([1 if p[i] == k else 0 for i, k in qg.variables])) - redg.costo(list(p)))
          for p in validas)
print(f"max |QUBO - modelo| en las {len(validas)} asignaciones validas = {dif:.1e} -> {ok(dif < 1e-9)}")
fi, pi_, _ = qr.ilp(redg)
print(f"ILP = {fi:.0f} en planes {pi_} -> {ok(np.isclose(fi, bf))}")
Ealt = Eg[np.array([qr.decodificar(qg, redg, qr.bits(z, qg.n)) is None for z in range(2 ** qg.n)])]
print(f"el estado invalido mas barato cuesta {Ealt.min():.0f} > {optg:.0f}: la penalizacion funciona -> {ok(Ealt.min() > optg)}")
print(f"costo de la codificacion: solo {len(validas)/2**qg.n:.2%} del espacio de QAOA son asignaciones validas")

# ---------------------------------------------------------------- F. escala clasica
print("\n== F. Escala: redes que ya no caben en un simulador cuantico ==")
for f_, c_ in ((5, 6), (10, 10), (20, 20)):
    for diag in (0.0, 0.5):
        r = np.random.default_rng(100 + f_)
        red = qr.red_malla(f_, c_, r, diagonales=diag)
        t = qr.cronometro()
        fi, pi_, exacto_ok = qr.ilp(red, limite_s=120)
        t_ilp = t()
        t = qr.cronometro()
        sa = min(qr.recocido(red, np.random.default_rng(s), pasos=100 * red.N)[0] for s in range(5))
        t_sa = t()
        q = qr.a_qubo(red)
        cm = qr.corte_minimo(q)
        txt_cm = "frustrado (no aplica)" if cm is None else f"{cm[0]:.0f}"
        print(f"{f_}x{c_} = {red.N:3d} intersecciones, {len(red.aristas):3d} aristas, diagonales {diag}: "
              f"ILP {fi:.0f} ({'optimo' if exacto_ok else 'NO probado'}, {t_ilp:.1f} s) | "
              f"corte minimo {txt_cm} | recocido mejor de 5 = {sa:.0f} ({t_sa:.1f} s)")
