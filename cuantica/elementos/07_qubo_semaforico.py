"""Paso 7 (opcional): QUBO de coordinacion semaforica + QAOA, frente a clasicos.

JUGUETE SINTETICO: 8 intersecciones en malla 2x4 con demandas aleatorias fijas.
NO usa la topologia ni los datos reales de Cuenca/SynchroCity; sirve para ver
la tuberia completa (modelo -> QUBO -> Ising -> QAOA) y compararla con
busqueda exacta, busqueda local y recocido simulado.

Variable x_i en {0,1}: plan de la interseccion i (0 = prioridad N-S, 1 = prioridad E-O).
  costo local:        d_i0 (1-x_i) + d_i1 x_i            (retraso segun demanda)
  arista 'corredor':  w (x_i xor x_j)                    (onda verde rota si difieren)
  arista 'conflicto': w x_i x_j                          (ambas E-O saturan el enlace)
"""
import itertools
import numpy as np
import pennylane as qml
import pennylane.numpy as pnp

rng = np.random.default_rng(42)
n = 8
filas, cols = 2, 4
idx = lambda r, c: r * cols + c
aristas = []
for r in range(filas):
    for c in range(cols):
        if c + 1 < cols: aristas.append((idx(r, c), idx(r, c + 1), "corredor"))   # eje largo
        if r + 1 < filas: aristas.append((idx(r, c), idx(r + 1, c), "conflicto"))  # cruces
d0 = rng.integers(2, 10, n)          # retraso con plan 0
d1 = rng.integers(2, 10, n)          # retraso con plan 1
W = {a[:2]: int(rng.integers(2, 7)) for a in aristas}
tipo = {a[:2]: a[2] for a in aristas}

# ---- QUBO: C(x) = c0 + sum_i h_i x_i + sum_{i<j} Q_ij x_i x_j
c0 = float(d0.sum())
h = (d1 - d0).astype(float)
Q = {}
for (i, j), w in W.items():
    if tipo[(i, j)] == "corredor":    # w(xi + xj - 2 xi xj)
        h[i] += w; h[j] += w; Q[(i, j)] = -2.0 * w
    else:                             # w xi xj
        Q[(i, j)] = float(w)


def bits(i):                          # convencion PennyLane: wire 0 = bit mas significativo
    return [(i >> (n - 1 - k)) & 1 for k in range(n)]


def costo(x):
    return c0 + float(np.dot(h, x)) + sum(q * x[i] * x[j] for (i, j), q in Q.items())


E = np.array([costo(bits(i)) for i in range(2 ** n)])
opt = E.min()
optimos = [i for i in range(2 ** n) if abs(E[i] - opt) < 1e-9]
print(f"== Modelo: {n} intersecciones, {len(aristas)} aristas ({sum(t=='corredor' for t in tipo.values())} corredor, "
      f"{sum(t=='conflicto' for t in tipo.values())} conflicto)")
print(f"d0={d0.tolist()}  d1={d1.tolist()}")
print(f"exacto (2^{n}={2**n} evaluaciones): costo minimo = {opt:.0f}, peor = {E.max():.0f}, "
      f"promedio = {E.mean():.1f}; optimos: {[bits(i) for i in optimos]}")

# ---- Ising: x = (1 - z)/2  ->  C = const + sum_i hz_i z_i + sum_{i<j} J_ij z_i z_j
hz = -h / 2.0 + np.zeros(n)
J = {}
const = c0 + h.sum() / 2.0
for (i, j), q in Q.items():
    J[(i, j)] = q / 4.0
    hz[i] += -q / 4.0; hz[j] += -q / 4.0
    const += q / 4.0
ops = [qml.PauliZ(i) for i in range(n)] + [qml.PauliZ(i) @ qml.PauliZ(j) for (i, j) in J]
coef = list(hz) + list(J.values())
Hc = qml.dot(coef, ops) + const
dev = qml.device("default.qubit", wires=n)


@qml.qnode(dev)
def estado_ref():
    for w in range(n):
        qml.Hadamard(wires=w)
    return qml.expval(Hc), qml.probs(wires=range(n))


ev, pr = estado_ref()
print(f"verificacion QUBO == Ising: <H> = {float(ev):.4f}  vs  media de E sobre estados = {float(pr @ E):.4f}")


# ---- QAOA
def capa(g, b):
    for i in range(n):
        qml.RZ(2 * g * hz[i], wires=i)               # exp(-i g hz Z)
    for (i, j), jj in J.items():
        qml.IsingZZ(2 * g * jj, wires=[i, j])        # exp(-i g J ZZ)
    for w in range(n):
        qml.RX(2 * b, wires=w)


@qml.qnode(dev, diff_method="backprop")
def probs_qaoa(params):
    for w in range(n):
        qml.Hadamard(wires=w)
    for g, b in params:
        capa(g, b)
    return qml.probs(wires=range(n))


Ej = pnp.array(E)
print("\n== QAOA (minimiza el costo esperado; mejor de 5 arranques) ==")
resultados = {}
for p in (1, 2, 3):
    mejor = None
    for semilla in range(5):
        r = np.random.default_rng(1000 + 10 * p + semilla)
        par = pnp.array(r.uniform(0, 0.5, (p, 2)), requires_grad=True)
        o = qml.AdamOptimizer(stepsize=0.03)
        f = lambda q: pnp.dot(probs_qaoa(q), Ej)
        for _ in range(250):
            par = o.step(f, par)
        v = float(f(par))
        if mejor is None or v < mejor[0]:
            mejor = (v, par)
    v, par = mejor
    pr = np.array(probs_qaoa(par))
    p_opt = float(sum(pr[i] for i in optimos))
    muestra = np.random.default_rng(5).choice(2 ** n, size=100, p=pr / pr.sum())
    mejor_100 = E[muestra].min()
    resultados[p] = (v, p_opt, mejor_100)
    print(f"p={p}: <C> = {v:.2f}  (aleatorio {E.mean():.1f}; optimo {opt:.0f})  "
          f"P(optimo) = {p_opt:.3f} (aleatorio {len(optimos)/2**n:.3f})  mejor de 100 muestras = {mejor_100:.0f}")

# ---- Clasicos
print("\n== Baselines clasicos (misma funcion de costo) ==")


def busqueda_local(rg):
    x = rg.integers(0, 2, n)
    mejora = True
    while mejora:
        mejora = False
        for k in rg.permutation(n):
            y = x.copy(); y[k] ^= 1
            if costo(y) < costo(x) - 1e-9:
                x, mejora = y, True
    return costo(x)


def recocido(rg, pasos=300, T0=6.0):
    x = rg.integers(0, 2, n); c = costo(x); mejor = c
    for t in range(pasos):
        T = T0 * (1 - t / pasos) + 1e-3
        k = rg.integers(n); y = x.copy(); y[k] ^= 1; cy = costo(y)
        if cy < c or rg.random() < np.exp(-(cy - c) / T):
            x, c = y, cy
        mejor = min(mejor, c)
    return mejor


for nombre, f in (("busqueda local 1-flip", busqueda_local), ("recocido simulado", recocido)):
    res = [f(np.random.default_rng(s)) for s in range(200)]
    print(f"{nombre:<22}: encuentra el optimo en {np.mean(np.isclose(res, opt)):.1%} de 200 intentos; "
          f"costo medio = {np.mean(res):.2f}")
# ---- Es realmente dificil? Prueba de submodularidad tras un cambio de variable
# Sustituir x_i -> 1 - x_i en la fila 1 vuelve ferromagneticas las aristas 'conflicto'.
fila1 = {idx(1, c) for c in range(cols)}
Qp = {}
for (i, j), q in Q.items():
    Qp[(i, j)] = q * (-1 if (i in fila1) != (j in fila1) else 1)
print(f"\nTras invertir la fila 1, todos los Q_ij <= 0 (submodular)? {all(q <= 0 for q in Qp.values())}")
print("-> esta instancia SE REDUCE a un min-corte (polinomial, ver flujo maximo en M5).")
print(f"Con n={n} la fuerza bruta (256 casos) ya es instantanea. Para que el problema sea dificil de verdad")
print("haria falta frustracion (p.ej. un ciclo impar de aristas 'conflicto') y mucho mas tamano.")
