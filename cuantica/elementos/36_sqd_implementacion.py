"""Paso 36 - Comprueba la leccion 5 (SQD Implementation) del curso IBM Quantum Learning
"Quantum diagonalization algorithms".

No hay PySCF, ffsim ni qiskit-addon-sqd en el entorno (y no se instalan), asi que:
 A. Aritmetica de la pagina: orbitales, qubits, dimensiones de subespacio, dimension FCI.
 B. Ejemplo de recuperacion de configuraciones (|1000>, N=2, M=4) con la ReLU modificada.
 C. Precision quimica y comparacion con CCSD usando los numeros de la pagina.
 D. Replica propia (NO es el N2): modelo de Hubbard de 7 sitios, 3 alfa + 3 beta; muestras con
    ruido de bit-flip, subespacio = (cadenas alfa unicas) x (cadenas beta unicas) como en la
    pagina, recuperacion de configuraciones autoconsistente con la formula de la pagina.
"""
from itertools import combinations
from math import comb, isqrt

import numpy as np

np.set_printoptions(precision=4, suppress=True, linewidth=110)

print("== A. Aritmetica de la pagina ==")
n_ao = 18  # N2 en 6-31g: 2 x (1s, 2s, 3s, 3 x 2p, 3 x 3p) = 2 x 9
n_act = n_ao - 2
n_el = 14 - 4
print(f"  orbitales atomicos 6-31g del N2 = {n_ao}; activos con 2 congelados = {n_act}; electrones activos = {n_el} ({n_el // 2} alfa + {n_el // 2} beta); qubits = {2 * n_act}")
nstr = comb(n_act, n_el // 2)
print(f"  cadenas por espin C(16,5) = {nstr}; dimension FCI = {nstr**2}")
dims = {0: [21609] * 5, 1: [609961, 616225, 627264, 633616, 624100], 2: [564001, 605284, 582169, 559504, 591361],
        3: [550564, 549081, 531441, 527076, 531441], 4: [544644, 580644, 527076, 531441, 537289]}
for it, ds in dims.items():
    lados = [isqrt(d) for d in ds]
    print(f"  iter {it}: lados = {lados} (cuadrados perfectos: {all(l*l == d for l, d in zip(lados, ds))}); fraccion de FCI = {np.mean(ds) / nstr**2:.3f}")
print(f"  la pagina dice que con samples_per_batch=500 el subespacio esta generado por 'max 500 vectores'; dimension real minima observada = {min(min(v) for v in dims.values())}, maxima = {max(max(v) for v in dims.values())}")

print("\n== B. Ejemplo de recuperacion (|1000>, N = 2, M = 4) ==")
n0 = np.array([0.64, 0.36, 0.36, 0.64])  # Q3 Q2 Q1 Q0, lote 0
psi1 = np.array([1, 1, 1]) / np.sqrt(3)
bits = np.array([[1, 0, 0, 1], [0, 1, 0, 1], [0, 1, 1, 0]])
n1 = (psi1**2) @ bits
n_med = (n0 + n1) / 2
print(f"  n lote 0 = {n0}, n lote 1 = {n1}, media = {n_med} (pagina: 0.49 0.51 0.35 0.65)")
delta, h = 0.01, 0.5


def w(y):
    return delta * y / h if y <= h else delta + (1 - delta) * (y - h) / (1 - h)


x = np.array([1, 0, 0, 0])
pflip = np.abs(x - n_med)
pflip[0] = 0
ws = np.array([w(y) if i else 0.0 for i, y in enumerate(pflip)])
print(f"  p(flip) = {pflip}; w = {ws} (pagina: 0, 0.03, 0.007, 0.31)")
print(f"  probabilidad normalizada de cada recuperada = {ws / ws.sum()}")

print("\n== C. Precision quimica y comparacion ==")
Ha_kcal = 627.5095
print(f"  1 kcal/mol = {1 / Ha_kcal * 1000:.4f} mHa (la pagina dice 1.6 mH; el codigo dibuja 'chemical accuracy' en 0.001 Ha)")
e_exact, e_sqd, e_hf, e_ccsd = -109.046671778080, -109.02234, -108.835236570774, -109.0398256929733
print(f"  error SQD = {(e_sqd - e_exact) * 1000:.2f} mHa; error CCSD = {(e_ccsd - e_exact) * 1000:.2f} mHa; error HF = {(e_hf - e_exact) * 1000:.1f} mHa")
print(f"  correlacion recuperada: CCSD {(e_ccsd - e_hf) / (e_exact - e_hf):.3%}; SQD {(e_sqd - e_hf) / (e_exact - e_hf):.3%}")
print(f"  E_corr CCSD de la pagina = -0.204589; E_ccsd - E_hf = {e_ccsd - e_hf:.6f}")
print(f"  SQD >= exacto (cota superior): {e_sqd >= e_exact}")

print("\n== D. Replica en un Hubbard de 7 sitios (3 alfa, 3 beta) ==")
M, Na, Nb = 7, 3, 3
t, U = 1.0, 4.0
cad = [sum(1 << i for i in c) for c in combinations(range(M), Na)]
idx = {c: i for i, c in enumerate(cad)}
n = len(cad)
T = np.zeros((n, n))
for c in cad:
    for i in range(M - 1):
        a, b = (c >> i) & 1, (c >> (i + 1)) & 1
        if a != b:
            c2 = c ^ (1 << i) ^ (1 << (i + 1))
            T[idx[c2], idx[c]] += -t  # saltos entre vecinos: sin signo de Jordan-Wigner
pop = np.array([bin(c).count("1") for c in cad])
I = np.eye(n)
Hf = np.kron(T, I) + np.kron(I, T)
dob = np.array([[bin(a & b).count("1") for b in cad] for a in cad]).ravel()
Hf = Hf + U * np.diag(dob)
wv, vv = np.linalg.eigh(Hf)
E0, gs = wv[0], vv[:, 0]
P = (gs**2).reshape(n, n)
print(f"  dimension FCI = {n * n}; E0 exacta = {E0:.6f}")
occ_exacta = (P.sum(1) @ np.array([[(c >> i) & 1 for i in range(M)] for c in cad]))
print(f"  ocupacion alfa exacta por sitio = {occ_exacta}")

rng = np.random.default_rng(11)


def muestrear(Nm, q):
    """Muestras del estado fundamental con bit-flip independiente de probabilidad q."""
    k = rng.choice(n * n, size=Nm, p=P.ravel())
    ia, ib = k // n, k % n
    sa, sb = np.array(cad)[ia], np.array(cad)[ib]
    fa = sum(((rng.random(Nm) < q).astype(int) << i) for i in range(M))
    fb = sum(((rng.random(Nm) < q).astype(int) << i) for i in range(M))
    return sa ^ fa, sb ^ fb


def pesos(c):
    return bin(c).count("1")


def energia_subespacio(sa, sb):
    """Proyecta H en el producto de cadenas alfa unicas x beta unicas (union de ambas, como en la leccion)."""
    union = sorted(set(sa) | set(sb))
    ii = [idx[c] for c in union]
    sub = np.array([a * n + b for a in ii for b in ii])
    Hs = Hf[np.ix_(sub, sub)]
    wv_, vv_ = (np.linalg.eigh(Hs) if len(Hs) < 300 else (lambda r: (r[0], r[1]))(__import__("scipy.sparse.linalg", fromlist=["eigsh"]).eigsh(Hs, k=1, which="SA")))
    p = (vv_[:, 0]**2).reshape(len(ii), len(ii))
    bits = np.array([[(c >> i) & 1 for i in range(M)] for c in union])
    occ_a = p.sum(1) @ bits
    occ_b = p.sum(0) @ bits
    return wv_[0], (occ_a, occ_b), len(ii)**2


def recuperar(c, N, nocc):
    """Corrige el numero de particulas de una cadena segun la formula de la pagina (modificada ReLU)."""
    hh = N / M
    while pesos(c) != N:
        if pesos(c) < N:
            cand = [i for i in range(M) if not (c >> i) & 1]
            y = [nocc[i] for i in cand]
        else:
            cand = [i for i in range(M) if (c >> i) & 1]
            y = [1 - nocc[i] for i in cand]
        ww = np.array([delta * v / hh if v <= hh else delta + (1 - delta) * (v - hh) / (1 - hh) for v in y]) + 1e-12
        i = cand[rng.choice(len(cand), p=ww / ww.sum())]
        c ^= (1 << i)
    return c


def sqd(Nm, q, spb, iters=5, nb=3, recovery=True):
    sa, sb = muestrear(Nm, q)
    ok = np.array([pesos(a) == Na and pesos(b) == Nb for a, b in zip(sa, sb)])
    frac_ok = ok.mean()
    occ = None
    hist = []
    for it in range(iters):
        if occ is None or not recovery:
            ta, tb = sa[ok], sb[ok]
        else:
            ta = np.array([c if pesos(c) == Na else recuperar(c, Na, occ[0]) for c in sa])
            tb = np.array([c if pesos(c) == Nb else recuperar(c, Nb, occ[1]) for c in sb])
        es, oc = [], []
        for _ in range(nb):
            sel = rng.choice(len(ta), size=min(spb, len(ta)), replace=False)
            e, o, d = energia_subespacio(ta[sel], tb[sel])
            es.append(e)
            oc.append(o)
        occ = (np.mean([o[0] for o in oc], axis=0), np.mean([o[1] for o in oc], axis=0))
        hist.append((min(es), d))
    return frac_ok, hist


for q in (0.02, 0.05):
    for rec in (False, True):
        fr, hist = sqd(4000, q, spb=30, recovery=rec)
        print(f"  q = {q} recuperacion = {rec!s:5}: configuraciones con peso correcto = {fr:.2f}; error por iteracion = "
              + ", ".join(f"{e - E0:.3f}" for e, _ in hist) + f"; dim. subespacio final = {hist[-1][1]} de {n * n}")
        assert all(e >= E0 - 1e-9 for e, _ in hist)

print("  dependencia de samples_per_batch (q = 0.02, con recuperacion, error final y dimension):")
for spb in (10, 30, 80, 200):
    fr, hist = sqd(4000, 0.02, spb=spb)
    print(f"    spb = {spb}: error = {hist[-1][0] - E0:.4f}, dim. = {hist[-1][1]} de {n * n}")
