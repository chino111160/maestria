"""Paso 32: idea de SQD (curso IBM 'Quantum diagonalization algorithms', Leccion 0/1 'Introduction').

La pagina (3 822 caracteres, sin codigo ni formulas) solo afirma, sin demostrarlo, que en los metodos SQD las mediciones cuanticas
identifican subespacios en los que se proyecta la matriz y que la diagonalizacion de la matriz proyectada es enteramente clasica.
Este script es una ILUSTRACION PROPIA, no una verificacion de la pagina:
  - hamiltoniano de Ising de campo transversal H = -sum Z_i Z_{i+1} - g sum X_i (n = 10, cadena abierta);
  - se muestrea el estado fundamental exacto, se queda con los bitstrings distintos, se proyecta H sobre ese subespacio y se diagonaliza;
  - se mira el error de energia frente al numero de bitstrings y frente a g (mas o menos concentrado el estado).
Con el estado exacto muestreado, la ilusion es optimista: no pasa por ningun ordenador cuantico ni ruido.
"""
import sys

import numpy as np
from scipy.sparse import identity, kron, csr_matrix
from scipy.sparse.linalg import eigsh

sys.stdout.reconfigure(encoding="utf-8")
n = 10
X = csr_matrix([[0, 1], [1, 0]], dtype=float)
Z = csr_matrix([[1, 0], [0, -1]], dtype=float)
I2 = identity(2, format="csr")


def op(single, i):
    m = None
    for k in range(n):
        f = single if k == i else I2
        m = f if m is None else kron(m, f, format="csr")
    return m


ZZ = sum(op(Z, i) @ op(Z, i + 1) for i in range(n - 1))
SX = sum(op(X, i) for i in range(n))
rng = np.random.default_rng(32)
print(f"n = {n} qubits, dimension {2 ** n}")
for g in (0.3, 1.0, 2.0):
    H = (-ZZ - g * SX).tocsr()
    w, v = eigsh(H, k=1, which="SA")
    E0, psi = w[0], v[:, 0]
    p = np.abs(psi) ** 2
    p /= p.sum()
    print(f"\ng = {g}: E0 exacta = {E0:.6f}; participacion efectiva (1/sum p^2) = {1 / np.sum(p ** 2):.1f} de {2 ** n} estados")
    for shots in (10, 100, 1000, 10000):
        idx = np.unique(rng.choice(2 ** n, size=shots, p=p))
        Hs = H[idx][:, idx].toarray()
        Es = np.linalg.eigvalsh(Hs)[0]
        print(f"  {shots:6d} disparos -> {len(idx):4d} bitstrings distintos, E_proyectada = {Es:.6f}, error = {Es - E0:.2e}")
