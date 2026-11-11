"""Paso 35 - Comprueba la leccion 4 (Sample-based quantum diagonalization, vision general)
del curso IBM Quantum Learning "Quantum diagonalization algorithms".

Secciones:
 A. Los tres casos de la matriz 8x8 de la pagina (subespacio con/sin soporte del fundamental).
 B. La matriz "broad" H_new de 8x8 y su proyeccion en 4 vectores.
 C. Cota superior: la energia proyectada nunca baja del fundamental (entrelazamiento de Cauchy)
    y es monotona al anadir vectores; las muestras "ruidosas" no hacen dano solo si el
    soporte completo esta dentro.
 D. Funcion skewed 0.7/-0.7/0.1/-0.01: probabilidad de no muestrear los vectores raros.
 E. Muestreo uniforme (32 qubits) y la dimension 65780 citada en la pagina.
 F. Disperso frente a ancho con una cadena de Ising (10 qubits): dimension necesaria.
 G. "Sin varianza": la energia SQD cambia de una corrida a otra por el muestreo.
"""
import itertools
from math import comb

import numpy as np
from scipy.linalg import eigh

np.set_printoptions(precision=4, suppress=True, linewidth=110)

H = np.array([
    [0.2235, -0.039, -0.1035, -0.0818, 0.1746, 0.1091, 0.1165, -0.0104],
    [-0.0390, 0.6621, 0.0706, -0.1964, -0.0782, 0.2619, 0.1095, 0.0029],
    [-0.1035, 0.0706, 0.9961, 0.1724, 0.1067, -0.2299, -0.1817, 0.1571],
    [-0.0818, -0.1964, 0.1724, -0.1773, 0.1019, -0.4778, -0.1272, -0.0414],
    [0.1746, -0.0782, 0.1067, 0.1019, 0.1418, -0.1359, -0.1793, -0.0766],
    [0.1091, 0.2619, -0.2299, -0.4778, -0.1359, 0.1014, 0.1696, 0.0552],
    [0.1165, 0.1095, -0.1817, -0.1272, -0.1793, 0.1696, 0.4227, 0.2702],
    [-0.0104, 0.0029, 0.1571, -0.0414, -0.0766, 0.0552, 0.2702, 0.4456],
])
Hn = np.array([
    [-0.958, 0.1853, -0.2663, -0.3875, -0.0524, -0.3779, -0.0145, -0.3369],
    [0.1853, -0.4081, -0.8549, -0.2312, 0.0615, -0.2493, -0.3804, -0.3312],
    [-0.2663, -0.8549, -0.6929, -0.0063, -0.0478, -0.0236, -0.2494, -0.0669],
    [-0.3875, -0.2312, -0.0063, -0.4468, -0.6301, -0.4627, -0.1188, 0.0753],
    [-0.0524, 0.0615, -0.0478, -0.6301, -0.6664, -0.1514, -0.3571, -0.3644],
    [-0.3779, -0.2493, -0.0236, -0.4627, -0.1514, -0.9605, 0.0137, 0.0035],
    [-0.0145, -0.3804, -0.2494, -0.1188, -0.3571, 0.0137, -1.1449, 0.0433],
    [-0.3369, -0.3312, -0.0669, 0.0753, -0.3644, 0.0035, 0.0433, -1.2307],
])


def proy(M, idx):
    """Energia minima y vector de la proyeccion de M sobre los estados de base idx."""
    idx = list(idx)
    w, v = eigh(M[np.ix_(idx, idx)])
    return w[0], v[:, 0]


print("== A. Matriz 8x8 de la pagina ==")
w, v = eigh(H)
print("  simetrica:", np.allclose(H, H.T), "| fundamental =", round(w[0], 6))
gs = v[:, 0] * np.sign(v[3, 0])
print("  vector fundamental:", gs, "| soporte (|a|>1e-3):", [format(i, '03b') for i in np.where(abs(gs) > 1e-3)[0]])
for nombre, idx in [("caso 1 {011,101}", [3, 5]), ("caso 2 {000,011,110}", [0, 3, 6]), ("caso 3 {011,101,111}", [3, 5, 7])]:
    e, c = proy(H, idx)
    print(f"  {nombre}: E = {e:.6f} (exacto {w[0]:.6f}) amplitudes = {c * np.sign(c[0])}")

print("\n== B. Matriz H_new (ancha) ==")
wn, vn = eigh(Hn)
print("  simetrica:", np.allclose(Hn, Hn.T), "| fundamental =", round(wn[0], 6), "| vector =", abs(vn[:, 0]))
e, _ = proy(Hn, [0, 2, 5, 6])
print(f"  proyeccion en {{000,010,101,110}}: E = {e:.6f} (pagina -1.4267)")
# dimensiones intermedias: mejor y peor subespacio de cada tamano
for k in range(1, 9):
    es = [proy(Hn, s)[0] for s in itertools.combinations(range(8), k)]
    print(f"  k={k}: mejor {min(es):.4f}, peor {max(es):.4f}, error del mejor {min(es) - wn[0]:.4f}")

print("\n== C. Cota superior y monotonia ==")
rng = np.random.default_rng(7)
viol = 0
mono_viol = 0
total = 0
for _ in range(2000):
    n = int(rng.integers(4, 12))
    A = rng.normal(size=(n, n))
    A = (A + A.T) / 2
    e0 = np.linalg.eigvalsh(A)[0]
    orden = rng.permutation(n)
    prev = np.inf
    for k in range(1, n + 1):
        ek = proy(A, orden[:k])[0]
        total += 1
        if ek < e0 - 1e-10:
            viol += 1
        if ek > prev + 1e-10:
            mono_viol += 1
        prev = ek
print(f"  {total} proyecciones en matrices aleatorias: por debajo del fundamental = {viol}; no monotona al anadir un vector = {mono_viol}")
# Ruido: vectores extra con soporte completo del fundamental -> no hacen dano; sin soporte completo -> si cambian el resultado
e_full, c_full = proy(H, [3, 5, 7])
e_part, c_part = proy(H, [3, 7])
print(f"  8x8: soporte completo + 1 extra: E = {e_full:.6f}, amplitud del extra = {abs(c_full[2]):.1e}")
print(f"  8x8: soporte parcial ({{011}}+extra 111): E = {e_part:.4f} (>{w[0]:.4f}); amplitud del extra = {abs(c_part[1]):.3f} (no es cero)")

print("\n== D. Funcion skewed ==")
psi = np.array([0.7, -0.7, 0.1, -0.01])
print(f"  norma^2 = {np.sum(psi**2):.4f}; probabilidades normalizadas = {psi**2 / np.sum(psi**2)}")
p = psi**2 / np.sum(psi**2)
for N in (100, 1000, 10000, 100000):
    print(f"  N={N}: P(no ver |101>) = {(1 - p[2])**N:.3g}; P(no ver |111>) = {(1 - p[3])**N:.3g}")
for N in (100, 1000):
    print(f"  N={N}: P(ver los 4) = {np.prod([1 - (1 - q)**N for q in p]):.3g}")

print("\n== E. Muestreo uniforme y la dimension citada ==")
print(f"  2^32 = {2**32}; fraccion cubierta por 10000 muestras = {10000 / 2**32:.2e}")
print(f"  C(26,5) = {comb(26, 5)} (la pagina dice que H tiene dimension 65780 x 65780 para N2 en cc-pVDZ)")
print(f"  C(28,7)^2 = {comb(28, 7)**2:.3e}; C(26,5)^2 = {comb(26, 5)**2:.3e} (dimension FCI con 2 orbitales de nucleo congelados)")

print("\n== F. Disperso frente a ancho: Ising transversal de 10 qubits ==")
n = 10
X = np.array([[0, 1], [1, 0]])
Z = np.diag([1, -1])
I2 = np.eye(2)


def op(o, i):
    return np.kron(np.kron(np.eye(2**i), o), np.eye(2**(n - i - 1)))


ZZ = sum(op(Z, i) @ op(Z, i + 1) for i in range(n - 1))
SX = sum(op(X, i) for i in range(n))
for g in (0.1, 0.3, 1.0, 2.0):
    Hi = -ZZ - g * SX
    wi, vi = np.linalg.eigh(Hi)
    p = vi[:, 0] ** 2
    orden = np.argsort(-p)
    cum = np.cumsum(p[orden])
    # dimension de proyeccion con los k estados mas probables (muestreo ideal, mejor caso)
    fila = []
    for k in (4, 16, 64, 256, 1024):
        idx = orden[:k]
        e = np.linalg.eigvalsh(Hi[np.ix_(idx, idx)])[0]
        fila.append(f"k={k}: err {e - wi[0]:.1e}")
    k99 = int(np.searchsorted(cum, 0.99)) + 1
    print(f"  g={g}: estados para 99% de probabilidad = {k99}/1024; " + " | ".join(fila))

print("\n== G. Varianza del resultado SQD por muestreo ==")
g = 0.5
Hi = -ZZ - g * SX
wi, vi = np.linalg.eigh(Hi)
p = vi[:, 0] ** 2
rng = np.random.default_rng(3)
for N in (50, 200, 1000):
    res = []
    for _ in range(300):
        muestras = np.unique(rng.choice(1024, size=N, p=p))
        res.append(np.linalg.eigvalsh(Hi[np.ix_(muestras, muestras)])[0] - wi[0])
    res = np.array(res)
    print(f"  N={N}: error medio {res.mean():.2e}, desv. est. {res.std():.2e}, min {res.min():.2e} (>=0: {np.all(res >= -1e-10)})")
