"""Paso 23: metodos de kernel cuantico (curso IBM 'Quantum machine learning', Leccion 4 'Quantum kernel methods').

Pagina leida completa (39 490 caracteres, sin truncar segun el subagente). Se verifica con datos SINTETICOS (no se descargo el CSV):
  1. P0 = |<0|Phi(xj)^dag Phi(xi)|0>|^2 es el kernel |<psi(xj)|psi(xi)>|^2; 2^10 = 1024; 0.9^10 = 0.3487 (pregunta 2 del curso).
  2. Ruido de lectura: con error p por bit, la probabilidad de leer todo 0 es (1-p)^N (muestreo Monte Carlo).
  3. Matriz de entrenamiento 90x90 (solo la mitad superior + diagonal fija a 1) = matriz completa; matriz de test 30x90; K simetrica, PSD.
  4. SVC(kernel='precomputed') con K cuantico (sintetico) clasifica; se compara con kernel gaussiano.
  5. Observacion PROPIA (el curso no la hace como tal): el valor medio del kernel de un mapa tipo ZZ entre puntos al azar decrece con el numero de qubits.
NO se verifica: ningun resultado en hardware real (0.6525, 0.0015, 0.0138), las profundidades 9/10/251/165/60, ni el score 1.0 del curso.
"""
import math
import time

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import unitary_overlap, z_feature_map, zz_feature_map
from qiskit.quantum_info import Statevector

rng = np.random.default_rng(23)

print("== 1. P0 = kernel ==")
def mapa(x):
    n = len(x)
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for i in range(n):
        qc.rz(x[i], i)
    for i in range(n - 1):
        qc.cz(i, i + 1)
    for i in range(n):
        qc.rx(x[i], i)
    return qc


xa, xb = rng.uniform(0, 2 * np.pi, 3), rng.uniform(0, 2 * np.pi, 3)
p0 = Statevector(unitary_overlap(mapa(xa), mapa(xb))).probabilities()[0]
k = abs(np.vdot(Statevector(mapa(xa)).data, Statevector(mapa(xb)).data)) ** 2
print(f"  P(0...0) en el circuito de solapamiento = {p0:.10f} | |<psi|psi'>|^2 = {k:.10f}")
print(f"  2^10 = {2 ** 10} estados medibles en 10 qubits | 0.90^10 = {0.9 ** 10:.4f} (el curso: alrededor del 35 %)")

print("\n== 2. Ruido de lectura ==")
for N, p in ((3, 0.1), (7, 0.1), (10, 0.1), (21, 0.05)):
    sh = 200000
    flips = rng.random((sh, N)) < p
    emp = np.mean(~flips.any(axis=1))
    print(f"  N={N}, p={p}: P(todo 0) empirica = {emp:.4f} | (1-p)^N = {(1 - p) ** N:.4f}")

print("\n== 3. Matrices de kernel 90x90 y 30x90 ==")
nq = 3
d = 2 * nq
Xtr = rng.uniform(0, 2 * np.pi, (90, d))
Xte = rng.uniform(0, 2 * np.pi, (30, d))
w = 2 * np.pi * rng.uniform(size=d)


def etiqueta(X):
    return np.where(np.cos(X[:, 0]) * np.sin(X[:, 1]) + 0.3 * np.cos(X[:, 2] - X[:, 3]) > 0, 1, -1)


ytr, yte = etiqueta(Xtr), etiqueta(Xte)


def feat(x):                                     # 2 caracteristicas por qubit (RZ y RX), como el mapa del curso
    qc = QuantumCircuit(nq)
    qc.ry(np.pi / 2, range(nq))
    for i in range(nq - 1):
        qc.cz(i, i + 1)
    for i in range(nq):
        qc.rz(x[2 * i], i)
        qc.rx(x[2 * i + 1], i)
    return qc


t0 = time.time()
S = np.array([Statevector(feat(x)).data for x in np.vstack([Xtr, Xte])])
Ktr_full = np.abs(S[:90].conj() @ S[:90].T) ** 2
Kte = np.abs(S[90:].conj() @ S[:90].T) ** 2
Ktr = np.zeros((90, 90))
for i in range(90):
    for j in range(i + 1, 90):
        Ktr[i, j] = Ktr[j, i] = Ktr_full[i, j]
np.fill_diagonal(Ktr, 1.0)
print(f"  mitad superior + espejo + diagonal 1 == matriz completa: {np.allclose(Ktr, Ktr_full)} ({time.time() - t0:.1f} s)")
print(f"  formas: train {Ktr.shape}, test {Kte.shape} | simetrica: {np.allclose(Ktr, Ktr.T)} | menor autovalor = {np.linalg.eigvalsh(Ktr).min():.2e}")

print("\n== 4. SVC con kernel precalculado ==")
try:
    from sklearn.svm import SVC
    for C in (1, 10, 100):
        clf = SVC(kernel="precomputed", C=C).fit(Ktr, ytr)
        print(f"  C={C}: exactitud train {clf.score(Ktr, ytr):.3f} | test {clf.score(Kte, yte):.3f}")
    g = SVC(kernel="rbf", gamma="scale").fit(Xtr, ytr)
    print(f"  referencia clasica RBF: train {g.score(Xtr, ytr):.3f} | test {g.score(Xte, yte):.3f}")
    print(f"  (clase positiva: {np.mean(ytr == 1):.2f} en train, {np.mean(yte == 1):.2f} en test)")
except ImportError:
    print("  scikit-learn no esta en .venv (no se instalo): se usa regresion ridge con kernel precalculado como sustituto de SVC")
    for lam in (1e-3, 1e-2, 1e-1):
        al = np.linalg.solve(Ktr + lam * np.eye(90), ytr)
        print(f"  lambda={lam}: exactitud train {np.mean(np.sign(Ktr @ al) == ytr):.3f} | test {np.mean(np.sign(Kte @ al) == yte):.3f}")
    d2 = ((Xtr[:, None] - Xtr[None]) ** 2).sum(-1)
    d2t = ((Xte[:, None] - Xtr[None]) ** 2).sum(-1)
    for gam in (0.05, 0.2):
        al = np.linalg.solve(np.exp(-gam * d2) + 1e-2 * np.eye(90), ytr)
        print(f"  referencia gaussiana (gamma={gam}, lambda=0.01): train {np.mean(np.sign(np.exp(-gam * d2) @ al) == ytr):.3f} | test {np.mean(np.sign(np.exp(-gam * d2t) @ al) == yte):.3f}")
    print(f"  (clase positiva: {np.mean(ytr == 1):.2f} en train, {np.mean(yte == 1):.2f} en test)")

print("\n== 5. Observacion propia: kernel medio entre puntos al azar ==")
for n in (2, 4, 6, 8, 10, 12):
    vals = []
    for _ in range(40):
        a, b = rng.uniform(0, 2 * np.pi, n), rng.uniform(0, 2 * np.pi, n)
        va = Statevector(zz_feature_map(n, reps=1, entanglement="linear").assign_parameters(a)).data
        vb = Statevector(zz_feature_map(n, reps=1, entanglement="linear").assign_parameters(b)).data
        vals.append(abs(np.vdot(va, vb)) ** 2)
    vz = []
    for _ in range(40):
        a, b = rng.uniform(0, 2 * np.pi, n), rng.uniform(0, 2 * np.pi, n)
        va = Statevector(z_feature_map(n, reps=1).assign_parameters(a)).data
        vb = Statevector(z_feature_map(n, reps=1).assign_parameters(b)).data
        vz.append(abs(np.vdot(va, vb)) ** 2)
    print(f"  n={n:2d}: K medio ZZFM = {np.mean(vals):.4f} (1/2^n = {2 ** -n:.4f}) | ZFM = {np.mean(vz):.4f}")
