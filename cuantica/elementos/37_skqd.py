"""Paso 37 - Comprueba la leccion 6 (Sample-based Krylov quantum diagonalization) del curso
IBM Quantum Learning "Quantum diagonalization algorithms".

Cadena XXZ antiferromagnetica de 22 espines con condiciones periodicas, H = sum_aristas (0.3 XX + 0.3 YY + 1.0 ZZ).
Se simula en el ordenador (vector de estado de 2^22 amplitudes, sin ruido de hardware):
 A. Energia exacta de la pagina (-23.934184), norma de H, dt = pi/||H||, solapamiento del estado de Neel.
 B. SKQD: Neel + U^k con Trotter de Lie (6 pasos, dt = 0.15), 100 000 disparos por circuito, seleccion posterior
    por numero de unos y diagonalizacion en el subespacio de bitstrings acumulados.
    Dos ordenes de terminos: por arista (conserva Sz) y por tipo de Pauli (XX, luego YY, luego ZZ; filtra a otros sectores).
 C. Comparacion con una base aleatoria de la misma dimension y con dt distintos.
"""
import sys
import time
from itertools import combinations

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh

np.set_printoptions(precision=5, suppress=True, linewidth=120)
L = 22
JXY, JZ = 0.3, 1.0
EDGES = [(i, (i + 1) % L) for i in range(L)]


def p(*a):
    print(*a)
    sys.stdout.flush()


# ---- sector Sz = 0 (11 unos) ----
t0 = time.perf_counter()
x = np.arange(1 << L, dtype=np.int64)
pc = np.zeros(1 << L, dtype=np.int8)
for b in range(L):
    pc += ((x >> b) & 1).astype(np.int8)
basis = x[pc == L // 2]
nb = len(basis)
del x
diag = np.zeros(nb)
rows, cols = [], []
for (i, j) in EDGES:
    bi, bj = (basis >> i) & 1, (basis >> j) & 1
    diag += JZ * (1 - 2 * (bi ^ bj)).astype(float)  # +1 si iguales, -1 si distintos
    dif = np.nonzero(bi != bj)[0]
    nuevo = basis[dif] ^ ((1 << i) | (1 << j))
    rows.append(dif)
    cols.append(np.searchsorted(basis, nuevo))
rows, cols = np.concatenate(rows), np.concatenate(cols)
Hsec = sp.csr_matrix((np.full(len(rows), 2 * JXY), (rows, cols)), shape=(nb, nb)) + sp.diags(diag)
p(f"sector Sz=0: dimension {nb} (C(22,11) = 705432); construido en {time.perf_counter() - t0:.1f} s")

p("\n== A. Energia exacta, norma y solapamiento ==")
w, v = eigsh(Hsec, k=2, which="SA")
E0 = w[0]
p(f"  E0 (sector Sz=0) = {E0:.6f}; primer excitado = {w[1]:.6f}; la pagina usa -23.934184")
Emax = eigsh(Hsec, k=1, which="LA", tol=1e-3, ncv=30, maxiter=300)[0][0]
suma = L * (2 * JXY + JZ)
p(f"  E_max (sector) = {Emax:.4f}; ||H|| >= max(|E0|, |Emax|) = {max(abs(E0), abs(Emax)):.4f}; suma de |coef.| = {suma:.2f}")
p(f"  pi/||H||: con el espectro del sector = {np.pi / max(abs(E0), abs(Emax)):.4f}, con la suma de coeficientes = {np.pi / suma:.4f}; la pagina usa dt = 0.15")
neel = sum(1 << i for i in range(0, L, 2))
ineel = int(np.searchsorted(basis, neel))
gs = v[:, 0]
p(f"  Neel = {neel:#x}, popcount {bin(neel).count('1')}; |<Neel|GS>|^2 = {gs[ineel]**2:.4e}; peso del GS en los 1000 estados mas probables = {np.sort(gs**2)[::-1][:1000].sum():.3f}")
p(f"  numero de estados con |amplitud|^2 > 1e-6 en el GS: {(gs**2 > 1e-6).sum()} de {nb}")


# ---- vector de estado completo ----
def puerta2(psi, U, a, b):
    """Aplica la puerta 4x4 U (indice mayor = qubit a) sobre los qubits a y b del vector de estado (qubit q <-> eje L-1-q)."""
    ea, eb = L - 1 - a, L - 1 - b
    out = np.tensordot(U.reshape(2, 2, 2, 2), psi, axes=([2, 3], [ea, eb]))
    return np.moveaxis(out, [0, 1], [ea, eb])


I2 = np.eye(2)
Xm = np.array([[0, 1], [1, 0]], dtype=complex)
Ym = np.array([[0, -1j], [1j, 0]])
Zm = np.diag([1.0, -1.0]).astype(complex)
XX, YY, ZZ = np.kron(Xm, Xm), np.kron(Ym, Ym), np.kron(Zm, Zm)


def exp_pauli(P, theta):
    return np.cos(theta) * np.eye(4) - 1j * np.sin(theta) * P


def paso_trotter(psi, tau, orden):
    if orden == "arista":
        g = np.diag(np.exp(-1j * tau * JZ * np.diag(ZZ).real)) @ (np.cos(tau * JXY) * np.eye(4) - 1j * np.sin(tau * JXY) * XX) @ (np.cos(tau * JXY) * np.eye(4) - 1j * np.sin(tau * JXY) * YY)
        for (i, j) in EDGES:
            psi = puerta2(psi, g, i, j)
    else:
        for P, c in ((XX, JXY), (YY, JXY), (ZZ, JZ)):
            g = exp_pauli(P, tau * c)
            for (i, j) in EDGES:
                psi = puerta2(psi, g, i, j)
    return psi


def krylov_estados(dt, reps, r, orden):
    psi = np.zeros((2,) * L, dtype=complex)
    psi.reshape(-1)[neel] = 1.0
    estados = [psi.copy().reshape(-1)]
    for _ in range(1, r):
        for _ in range(reps):
            psi = paso_trotter(psi, dt / reps, orden)
        estados.append(psi.copy().reshape(-1))
    return estados


rng = np.random.default_rng(5)


def skqd(estados, shots=100_000):
    acum = set()
    sal = []
    for psi in estados:
        pr = np.abs(psi)**2
        pr /= pr.sum()
        m = rng.multinomial(shots, pr) if False else None
        muestras = rng.choice(1 << L, size=shots, p=pr)
        acum |= set(int(s) for s in np.unique(muestras))
        validos = np.array(sorted(s for s in acum if bin(s).count("1") == L // 2))
        idx = np.searchsorted(basis, validos)
        Hs = Hsec[idx][:, idx]
        e = eigsh(Hs, k=2, which="SA")[0] if len(idx) > 3 else np.array([np.nan])
        sal.append((e.min(), len(idx), 1 - np.mean([bin(s).count('1') == L // 2 for s in muestras])))
    return sal


p("\n== B. SKQD simulado (Neel + Trotter de Lie, 6 pasos, 100 000 disparos/circuito) ==")
for orden in ("arista", "tipo"):
    t0 = time.perf_counter()
    est = krylov_estados(0.15, 6, 5, orden)
    p(f"  orden por {orden}: tiempo de simulacion {time.perf_counter() - t0:.0f} s")
    for k, psi in enumerate(est):
        pr = np.abs(psi)**2
        pw = pr[np.array([bin(s).count('1') == L // 2 for s in range(0)] or [False])] if False else None
    res = skqd(est)
    for k, (e, d, fuera) in enumerate(res, 1):
        p(f"    r = {k}: E = {e:.5f} (error {e - E0:.5f}); dim. del subespacio = {d}; fraccion de disparos fuera de Sz=0 en este circuito = {fuera:.3f}")

p("\n== C. Referencia: subespacio aleatorio de la misma dimension, y el efecto de dt ==")
est = krylov_estados(0.15, 6, 5, "arista")
res = skqd(est)
for k, (e, d, _) in enumerate(res, 1):
    sel = np.sort(rng.choice(nb, size=d, replace=False))
    sel = np.union1d(sel, [ineel])
    e_al = eigsh(Hsec[sel][:, sel], k=1, which="SA")[0][0]
    p(f"  r = {k}: SKQD {e - E0:.5f} frente a aleatorio de dim. {len(sel)} (con Neel): {e_al - E0:.4f}")
for dt in (0.05, 0.09, 0.15, 0.3, 0.6):
    est = krylov_estados(dt, 6, 5, "arista")
    res = skqd(est)
    p(f"  dt = {dt}: error por r = " + ", ".join(f"{e - E0:.4f}" for e, _, _ in res) + f"; dim. final = {res[-1][1]}")
