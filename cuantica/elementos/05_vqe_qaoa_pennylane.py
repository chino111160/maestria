"""Paso 5: algoritmos variacionales con PennyLane: VQE y QAOA (simulador exacto).

Ver wiki/conceptos/programacion-cuantica-circuitos.md (seccion 4).
Bucle hibrido: circuito parametrizado -> valor esperado -> optimizador clasico.
"""
import itertools
import numpy as np
import pennylane as qml
import pennylane.numpy as pnp

# ------------------------------------------------------------------ VQE
print("== VQE: H = -Z0Z1 - 0.5(X0 + X1)  (Ising transversal de 2 qubits) ==")
H = -1.0 * qml.PauliZ(0) @ qml.PauliZ(1) - 0.5 * (qml.PauliX(0) + qml.PauliX(1))
E_exacta = float(np.linalg.eigvalsh(qml.matrix(H, wire_order=[0, 1]))[0])
print(f"energia exacta (diagonalizacion): {E_exacta:.6f}")

dev = qml.device("default.qubit", wires=2)


def ansatz(p):
    qml.RY(p[0], wires=0); qml.RY(p[1], wires=1)
    qml.CNOT(wires=[0, 1])
    qml.RY(p[2], wires=0); qml.RY(p[3], wires=1)


def hacer_costo(metodo):
    @qml.qnode(dev, diff_method=metodo)
    def costo(p):
        ansatz(p)
        return qml.expval(H)
    return costo


costo_ps = hacer_costo("parameter-shift")
costo_bp = hacer_costo("backprop")

rng = np.random.default_rng(0)
p0 = pnp.array(rng.uniform(-0.5, 0.5, 4), requires_grad=True)
g_ps, g_bp = qml.grad(costo_ps)(p0), qml.grad(costo_bp)(p0)
print("gradiente parameter-shift == backprop ->", np.allclose(g_ps, g_bp),
      f"(max dif = {np.max(np.abs(g_ps - g_bp)):.1e})")

opt = qml.AdamOptimizer(stepsize=0.1)
p = p0
for it in range(1, 151):
    p, E = opt.step_and_cost(costo_ps, p)
    if it in (1, 10, 50, 150):
        print(f"iter {it:>3}: E = {float(E):.6f}")
E_final = float(costo_ps(p))
print(f"E_VQE = {E_final:.6f}  |  error vs exacta = {abs(E_final - E_exacta):.2e}")
print("(principio variacional: E_VQE >= E_exacta siempre ->", E_final >= E_exacta - 1e-9, ")")

# ------------------------------------------------------------------ QAOA MaxCut
print("\n== QAOA MaxCut en un grafo de 5 nodos ==")
aristas = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)]
n = 5


def corte(bits):
    return sum(bits[i] != bits[j] for i, j in aristas)


optimo = max(corte(b) for b in itertools.product([0, 1], repeat=n))
print(f"aristas={aristas}  corte maximo (fuerza bruta, 2^{n}=32 casos) = {optimo}")

C = sum(0.5 * (1 - qml.PauliZ(i) @ qml.PauliZ(j)) for i, j in aristas)
devq = qml.device("default.qubit", wires=n)


def capa(g, b):
    for i, j in aristas:
        qml.IsingZZ(-g, wires=[i, j])       # exp(+i g/2 Z_i Z_j) ~ exp(-i g C) salvo fase global
    for w in range(n):
        qml.RX(2 * b, wires=w)


@qml.qnode(devq, diff_method="backprop")
def qaoa_valor(params):
    for w in range(n):
        qml.Hadamard(wires=w)
    for g, b in params:
        capa(g, b)
    return qml.expval(C)


@qml.qnode(devq)
def qaoa_probs(params):
    for w in range(n):
        qml.Hadamard(wires=w)
    for g, b in params:
        capa(g, b)
    return qml.probs(wires=range(n))


print(f"referencia aleatoria (p=0): <C> = {float(qaoa_valor(pnp.zeros((1, 2)))):.3f}  (= |aristas|/2 = {len(aristas)/2})")
for p_capas in (1, 2, 3):
    mejor = None
    for semilla in range(6):                # varios arranques: el paisaje tiene minimos locales
        r = np.random.default_rng(100 + semilla)
        params = pnp.array(r.uniform(0, np.pi, (p_capas, 2)), requires_grad=True)
        opt = qml.AdamOptimizer(stepsize=0.05)
        f = lambda q: -qaoa_valor(q)
        for _ in range(200):
            params = opt.step(f, params)
        val = float(qaoa_valor(params))
        if mejor is None or val > mejor[0]:
            mejor = (val, params)
    val, params = mejor
    pr = qaoa_probs(params)
    mas_probable = int(np.argmax(pr))
    bits = [(mas_probable >> (n - 1 - k)) & 1 for k in range(n)]   # PennyLane: wire 0 = bit mas significativo
    p_opt = sum(pr[i] for i in range(2 ** n)
                if corte([(i >> (n - 1 - k)) & 1 for k in range(n)]) == optimo)
    print(f"p={p_capas}: <C> = {val:.3f}  razon de aproximacion = {val/optimo:.3f}  "
          f"P(cortes optimos) = {p_opt:.3f}  cadena mas probable {bits} -> corte {corte(bits)}")
print("(razon de aproximacion = <C>/optimo; sube con p. Con pocas capas no garantiza el optimo.)")
