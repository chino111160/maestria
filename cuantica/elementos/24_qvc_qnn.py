"""Paso 24: clasificador cuantico variacional / QNN (curso IBM 'Quantum machine learning', Leccion 5 'QVCs and QNNs').

Pagina leida COMPLETA (57 871 caracteres, via el navegador integrado; el lector de paginas la cortaba en ~66 %). Sin las imagenes.
Se reproduce el ejemplo de 8 pixeles (2 filas x 4 columnas) con un simulador propio en numpy:
  f_theta(x) = <0| U(x)^dag W(theta)^dag Z^(x)8 W(theta) U(x) |0>,  U = z_feature_map, perdida MSE, COBYLA (maxiter 100).
  Ansatz 1: RY, CX [0,1],[1,2],[2,3], RX (16 parametros). Ansatz 2: ademas CX [4,5],[5,6],[6,7].
  El curso da: ansatz 1 -> 60 % train / 60 % test; ansatz 2 -> 100 % / 100 %.
Tambien: profundidad del circuito 6x6 (curso: 7 y 2q-5; completo 11 y 5; 72 parametros), y una regla clasica trivial.
LIMITES: el split de scikit-learn (random_state=246) no esta disponible (scikit-learn no esta en .venv), asi que NO es el mismo reparto;
semillas y trayectoria de COBYLA no coinciden con las del curso; no se verifica nada de hardware (profundidades transpiladas, 7 min en Eagle).
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.circuit.library import z_feature_map
from qiskit.quantum_info import Operator, Statevector
from scipy.optimize import minimize

SIZE, VERT, LINE = 8, 2, 2


def generar(n, size, vert, line, rng):
    hor_size = round(size / vert)
    hor = np.zeros((size - (line - 1) * vert, size))
    ver = np.zeros((round(size / vert) * (vert - line + 1), size))
    j = 0
    for i in range(0, size - 1):
        if i % (size / vert) <= (size / vert) - line:
            for p in range(line):
                hor[j][i + p] = np.pi / 2
            j += 1
    for j in range(round(size / vert) * (vert - line + 1)):
        for p in range(line):
            ver[j][j + p * hor_size] = np.pi / 2
    imgs, labs = [], []
    for _ in range(n):
        if rng.integers(0, 2) == 0:
            labs.append(-1)
            imgs.append(hor[rng.integers(0, len(hor))].copy())
        else:
            labs.append(1)
            imgs.append(ver[rng.integers(0, len(ver))].copy())
        z = imgs[-1] == 0
        imgs[-1][z] = rng.random(z.sum()) * np.pi / 4
    return np.array(imgs), np.array(labs), hor, ver


rng = np.random.default_rng(42)
X, y, hor, ver = generar(200, SIZE, VERT, LINE, rng)
print("== Datos ==")
print(f"  {len(hor)} posiciones horizontales y {len(ver)} verticales; 200 imagenes, +1 vertical: {np.mean(y == 1):.2f}")
idx = rng.permutation(200)
tr, te = idx[:140], idx[140:]
Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
print(f"  entrenamiento {len(tr)}, prueba {len(te)} (reparto propio, no el de random_state=246)")

fm = z_feature_map(SIZE, parameter_prefix="a")
S = np.array([Statevector(fm.assign_parameters(x)).data for x in X])           # estados tras el mapa de caracteristicas
par = np.array([(-1) ** bin(k).count("1") for k in range(2 ** SIZE)])             # Z^(x)8 es diagonal


def ansatz(cxs):
    th = ParameterVector("t", 2 * SIZE)
    qc = QuantumCircuit(SIZE)
    for i in range(SIZE):
        qc.ry(th[i], i)
    for a, b in cxs:
        qc.cx(a, b)
    for i in range(SIZE):
        qc.rx(th[SIZE + i], i)
    return qc, th


def f(theta, qc, th, estados):
    W = Operator(qc.assign_parameters(dict(zip(th, theta)))).data
    out = estados @ W.T
    return np.einsum("ij,j,ij->i", out.conj(), par, out).real


def entrenar(cxs, semilla, nombre):
    qc, th = ansatz(cxs)
    print(f"  {nombre}: profundidad {qc.depth()} (2q {qc.depth(lambda i: len(i.qubits) > 1)}), {qc.num_parameters} parametros")
    r = np.random.default_rng(semilla)
    t0 = r.random(2 * SIZE) * 2 * np.pi
    hist = []

    def coste(t):
        v = np.mean((f(t, qc, th, S[tr]) - ytr) ** 2)
        hist.append(v)
        return v

    res = minimize(coste, t0, method="COBYLA", options={"maxiter": 100})
    atr = np.mean(np.sign(f(res.x, qc, th, S[tr])) == ytr)
    ate = np.mean(np.sign(f(res.x, qc, th, S[te])) == yte)
    print(f"    perdida inicial {hist[0]:.4f} | iter 50 {hist[min(50, len(hist) - 1)]:.4f} | final {hist[-1]:.4f} | exactitud train {atr:.3f}, test {ate:.3f}")
    return atr, ate


print("\n== Entrenamiento (8 qubits) ==")
a1 = [[0, 1], [1, 2], [2, 3]]
a2 = a1 + [[4, 5], [5, 6], [6, 7]]
res1 = [entrenar(a1, s, "ansatz 1 (curso: 60 %/60 %)") for s in (42, 1, 2, 3, 4)]
res2 = [entrenar(a2, s, "ansatz 2 (curso: 100 %/100 %)") for s in (42, 1, 2, 3, 4)]
print(f"  media test, 5 semillas: ansatz 1 = {np.mean([r[1] for r in res1]):.3f} | ansatz 2 = {np.mean([r[1] for r in res2]):.3f}")

print("\n== Regla clasica trivial ==")
def regla(x):
    g = x.reshape(VERT, SIZE // VERT)
    h = (g[:, :-1] > np.pi / 3) & (g[:, 1:] > np.pi / 3)
    v = (g[:-1] > np.pi / 3) & (g[1:] > np.pi / 3)
    return 1 if v.any() else -1


print(f"  'dos pixeles vecinos encendidos en vertical -> +1': exactitud {np.mean([regla(x) == l for x, l in zip(X, y)]):.3f} sobre las 200 imagenes (sin entrenar nada)")

print("\n== Circuito 6x6 (36 qubits): solo estructura, sin simular ==")
size, vert = 36, 6
hs = size // vert
qc = QuantumCircuit(size)
P = ParameterVector("t", 2 * size)
for i in range(size):
    qc.ry(P[i], i)
for i in range(vert):
    for j in range(hs - 1):
        qc.cx(i * hs + j, i * hs + j + 1)
for i in range(size):
    qc.rx(P[size + i], i)
d2 = lambda c: c.decompose().depth(lambda i: len(i.qubits) > 1)
print(f"  ansatz: profundidad {qc.decompose().depth()} (curso 7), 2q {d2(qc)} (curso 5), parametros {qc.num_parameters} (curso 72)")
full = QuantumCircuit(size)
full.compose(z_feature_map(size, parameter_prefix="a"), range(size), inplace=True)
full.compose(qc, range(size), inplace=True)
print(f"  completo: profundidad {full.decompose().depth()} (curso 11), 2q {d2(full)} (curso 5)")
