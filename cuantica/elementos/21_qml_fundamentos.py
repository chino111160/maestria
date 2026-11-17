"""Paso 21: fundamentos de QML (curso IBM 'Quantum machine learning', paginas Introduction y Classical ML review).

Se verifica, con datos SINTETICOS (no se descargo el dataset del curso):
  1. Mapeo Phi(x) = (x1, x2, x1^2 + x2^2): datos en anillo no separables en 2D, separables en 3D.
  2. SVM primal f1 = Theta^T Phi(x) + b y dual f2 = sum_i alpha_i y_i Phi(x_i)^T Phi(x) + b coinciden (kernel trick).
  3. Kernel cuantico: la probabilidad de medir 0 en el circuito de solapamiento U(y)^dag U(x) es |<phi(y)|phi(x)>|^2;
     la matriz K es simetrica, semidefinida positiva y con diagonal 1.
  4. Error estadistico de 10 000 shots (el curso muestra 0.8199 frente a 0.821... en el texto).
  5. Un perceptron sin no linealidad colapsa a una sola capa; la QNN f(x) = <0|U'(x) W' O W U(x)|0> es lineal en rho(x) pero no en x.
  6. Re-subida de datos: un qubit con L bloques ajusta una funcion no trivial mejor que con 1 bloque.
NO se verifica: ninguna ventaja cuantica (el curso mismo dice que no se espera salvo en problemas muy especificos), ni el
resultado de Liu-Arunachalam-Temme, ni la dequantizacion.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import unitary_overlap
from qiskit.quantum_info import Statevector

rng = np.random.default_rng(21)

print("== 1. Mapeo a 3D ==")
n = 200
r = np.r_[rng.uniform(0, 1, n // 2), rng.uniform(2, 3, n // 2)]
a = rng.uniform(0, 2 * np.pi, n)
X = np.c_[r * np.cos(a), r * np.sin(a)]
y = np.r_[-np.ones(n // 2), np.ones(n // 2)]


def acc_lineal(F, y, it=20000):
    F1 = np.c_[F, np.ones(len(F))]
    w = np.zeros(F1.shape[1])
    for _ in range(it):                                   # perceptron
        errs = np.where(np.sign(F1 @ w) != y)[0]
        if not len(errs):
            return 1.0
        i = rng.choice(errs)
        w += y[i] * F1[i]
    return np.mean(np.sign(F1 @ w) == y)


def phi(X):
    return np.c_[X, (X ** 2).sum(1)]


print(f"  separable linealmente en 2D (perceptron, 20000 pasos): exactitud {acc_lineal(X, y):.3f}")
print(f"  separable linealmente tras Phi(x) en 3D           : exactitud {acc_lineal(phi(X), y):.3f}")

print("\n== 2. Primal = dual ==")
Phi = phi(X)
alpha = np.zeros(n)
b = 0.0
# perceptron en forma dual: Theta = sum alpha_i y_i Phi(x_i), solo productos escalares
K = Phi @ Phi.T + 1.0
for _ in range(2000):
    cambios = 0
    for i in range(n):
        if np.sign(np.sum(alpha * y * K[:, i])) != y[i]:
            alpha[i] += 1
            cambios += 1
    if cambios == 0:
        break
Theta = (alpha * y) @ np.c_[Phi, np.ones(n)]
f_primal = np.c_[Phi, np.ones(n)] @ Theta
f_dual = (alpha * y) @ K
print(f"  max |f1 - f2| sobre los datos = {np.abs(f_primal - f_dual).max():.2e} (forma dual con el kernel k = Phi.Phi + 1)")
print(f"  exactitud del perceptron dual = {np.mean(np.sign(f_dual) == y):.3f}")

print("\n== 3. Kernel cuantico ==")
nq = 3
ent = [[0, 1], [1, 2]]


def mapa(x):
    qc = QuantumCircuit(nq)
    qc.h(range(nq))
    for i in range(nq):
        qc.rz(x[i], i)
    for i, j in ent:
        qc.cz(i, j)
    for i in range(nq):
        qc.rx(x[i], i)
    return qc


def k_directo(x1, x2):
    return abs(np.vdot(Statevector(mapa(x1)).data, Statevector(mapa(x2)).data)) ** 2


def k_solape(x1, x2):
    qc = unitary_overlap(mapa(x1), mapa(x2))
    return Statevector(qc).probabilities()[0]


pts = rng.uniform(0, np.pi, (8, nq))
dmax = max(abs(k_directo(p, q) - k_solape(p, q)) for p in pts for q in pts)
print(f"  max |P(0) del circuito de solapamiento - |<phi|psi>|^2| = {dmax:.1e}")
K = np.array([[k_directo(p, q) for q in pts] for p in pts])
print(f"  K simetrica: {np.allclose(K, K.T)} | diagonal = 1: {np.allclose(np.diag(K), 1)} | menor autovalor = {np.linalg.eigvalsh(K).min():.2e} (>= 0 salvo redondeo)")

print("\n== 4. Error de muestreo con 10 000 shots ==")
for p in (0.8199, 0.821):
    print(f"  p = {p}: error estandar sqrt(p(1-p)/N) = {np.sqrt(p * (1 - p) / 10000):.4f}")
print(f"  |0.8199 - 0.821| = {abs(0.8199 - 0.821):.4f} (< 1 desviacion tipica)")

print("\n== 5. Perceptron sin no linealidad y QNN ==")
W1, W2, W3 = (rng.normal(size=(4, 4)) for _ in range(3))
x = rng.normal(size=4)
print("  3 capas lineales == una sola matriz:", np.allclose(W3 @ (W2 @ (W1 @ x)), (W3 @ W2 @ W1) @ x))
Z = np.diag([1, -1])
th = lambda v: np.array([[np.cos(v / 2), -1j * np.sin(v / 2)], [-1j * np.sin(v / 2), np.cos(v / 2)]])      # RX


def f_qnn(x, w):
    psi = th(w) @ th(x) @ np.array([1, 0])
    return np.real(psi.conj() @ Z @ psi)


xs = np.linspace(0, 2 * np.pi, 9)
print("  f_QNN(x) para 1 qubit RX(w)RX(x), O=Z, w=0.7:", np.round([f_qnn(v, 0.7) for v in xs], 3))
print("  es cos(x + w) (no lineal en x):", np.allclose([f_qnn(v, 0.7) for v in xs], np.cos(xs + 0.7)))

print("\n== 6. Re-subida de datos con un qubit ==")


def f_reup(x, params, L):
    psi = np.array([1, 0], dtype=complex)
    for l in range(L):
        psi = th(x) @ psi
        a, b_, c = params[3 * l: 3 * l + 3]
        Rz = np.diag([np.exp(-1j * a / 2), np.exp(1j * a / 2)])
        Ry = np.array([[np.cos(b_ / 2), -np.sin(b_ / 2)], [np.sin(b_ / 2), np.cos(b_ / 2)]])
        Rz2 = np.diag([np.exp(-1j * c / 2), np.exp(1j * c / 2)])
        psi = Rz2 @ Ry @ Rz @ psi
    return np.real(psi.conj() @ Z @ psi)


xs = np.linspace(-np.pi, np.pi, 40)
obj = np.sign(np.sin(2 * xs)) * 0.9           # funcion con 4 cambios de signo, no alcanzable con 1 bloque
for L in (1, 3):
    mejor = 9.0
    for _ in range(15):
        p = rng.uniform(0, 2 * np.pi, 3 * L)
        c = lambda q: np.mean([(f_reup(v, q, L) - o) ** 2 for v, o in zip(xs, obj)])
        v0 = c(p)
        paso = 0.5
        for _ in range(300):
            q = p + rng.normal(scale=paso, size=p.size)
            vq = c(q)
            if vq < v0:
                p, v0 = q, vq
            else:
                paso = max(paso * 0.99, 0.02)
        mejor = min(mejor, v0)
    print(f"  L={L} bloques de re-subida: mejor error cuadratico medio = {mejor:.4f}")
