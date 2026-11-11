"""Paso 16: purificaciones y fidelidad (lecciones 'Purifications and fidelity' del curso IBM 'General formulation').

Un vector de X (x) Y se guarda como matriz M de dX x dY (M[x, y]); el reducido de X es M M^dag y el de Y es (M^dag M)^T.
Se verifica con matrices exactas:
  1. Ejemplos del curso: rho = [[3/4,1/4],[1/4,1/4]] con autovalores cos^2(pi/8), sin^2(pi/8); y rho = (|0><0| + |+><+|)/2.
  2. Purificacion canonica sum_a sqrt(p_a)|phi_a>|a> (= M = sqrt(rho) en la base de autovectores) y libertad unitaria sobre Y.
  3. Schmidt: reducidos de X e Y tienen los mismos autovalores no nulos.
  4. Fidelidad F = Tr sqrt(sqrt(rho) sigma sqrt(rho)) (SIN cuadrado): simetria, = ||sqrt(rho) sqrt(sigma)||_1 = max_U |Tr(sqrt(sigma) sqrt(rho) U)|,
     caso de estados puros |<phi|psi>|, multiplicatividad.
  5. Monotonia bajo canales, Fuchs-van de Graaf, lema de la medicion suave.
  6. Uhlmann: F = max sobre purificaciones del solape |<phi|psi>|.
NO se verifica: las demostraciones, Hughston-Jozsa-Wootters, bit commitment.
"""
import numpy as np

rng = np.random.default_rng(21)
I2 = np.eye(2, dtype=complex)


def sqrtm_psd(P):
    w, V = np.linalg.eigh((P + P.conj().T) / 2)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None))) @ V.conj().T


def rho_al(d=2, rango=None):
    k = rango or d
    M = rng.normal(size=(d, k)) + 1j * rng.normal(size=(d, k))
    R = M @ M.conj().T
    return R / np.trace(R)


def traza_norm(M):
    return np.linalg.svd(M, compute_uv=False).sum()


def F(r, s):
    sr = sqrtm_psd(r)
    return float(np.trace(sqrtm_psd(sr @ s @ sr)).real)


def u_al(d):
    Q, R = np.linalg.qr(rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d)))
    return Q * (np.diag(R) / abs(np.diag(R)))


print("== 1. Ejemplos del curso ==")
rho1 = np.array([[3 / 4, 1 / 4], [1 / 4, 1 / 4]], dtype=complex)
w = np.linalg.eigvalsh(rho1)
print("  autovalores:", np.round(w, 5), "| sin^2(pi/8), cos^2(pi/8) =", np.round([np.sin(np.pi / 8) ** 2, np.cos(np.pi / 8) ** 2], 5))
psi = lambda t: np.array([np.cos(t), np.sin(t)], dtype=complex)
rec = np.cos(np.pi / 8) ** 2 * np.outer(psi(np.pi / 8), psi(np.pi / 8).conj()) + np.sin(np.pi / 8) ** 2 * np.outer(psi(5 * np.pi / 8), psi(5 * np.pi / 8).conj())
print("  descomposicion espectral del curso reproduce rho:", np.allclose(rec, rho1))
M1 = np.cos(np.pi / 8) * np.outer(psi(np.pi / 8), [1, 0]) + np.sin(np.pi / 8) * np.outer(psi(5 * np.pi / 8), [0, 1])
print("  purificacion cos(pi/8)|psi_pi/8>|0> + sin(pi/8)|psi_5pi/8>|1> -> M M^dag = rho:", np.allclose(M1 @ M1.conj().T, rho1), "| norma 1:", np.isclose(np.linalg.norm(M1), 1))
ket0, plus = np.array([1, 0], dtype=complex), np.array([1, 1], dtype=complex) / np.sqrt(2)
rho2 = 0.5 * np.outer(ket0, ket0.conj()) + 0.5 * np.outer(plus, plus.conj())
M2 = (np.outer(ket0, [1, 0]) + np.outer(plus, [0, 1])) / np.sqrt(2)
print("  rho = (|0><0| + |+><+|)/2 con (|0>|0> + |+>|1>)/sqrt2 -> M M^dag = rho:", np.allclose(M2 @ M2.conj().T, rho2), "| norma 1:", np.isclose(np.linalg.norm(M2), 1))

print("\n== 2. Purificacion canonica y libertad unitaria ==")
r = rho_al(3)
w, V = np.linalg.eigh(r)
Mc = V @ np.diag(np.sqrt(np.clip(w, 0, None)))                 # sum_a sqrt(p_a)|phi_a>|a>
print("  purificacion sum sqrt(p_a)|phi_a>|a>: M M^dag = rho:", np.allclose(Mc @ Mc.conj().T, r), "| norma 1:", np.isclose(np.linalg.norm(Mc), 1))
U = u_al(3)
M_otra = Mc @ U.T                                               # (I (x) U)|psi>: actua sobre el indice de Y
print("  (I (x) U)|psi> sigue purificando rho:", np.allclose(M_otra @ M_otra.conj().T, r))
dosM = [Mc @ u_al(3).T for _ in range(3)]
p = r
ok = True
for Ma in dosM:                                                 # cualquier purificacion es (I x U)|psi>?
    # M_a = sqrt(rho) W con W unitaria (si Y tiene dimension >= X): comprobamos recuperando W
    W = np.linalg.pinv(sqrtm_psd(p)) @ Ma
    ok &= np.allclose(W @ W.conj().T, np.eye(3)) and np.allclose(sqrtm_psd(p) @ W, Ma)
print("  toda purificacion M = sqrt(rho) W con W unitaria (en 3 casos):", bool(ok))
rk = rho_al(4, rango=2)
wk = np.linalg.eigvalsh(rk)
print(f"  rango de rho (4x4, rango 2) = {np.sum(wk > 1e-12)}; purificacion con auxiliar de dimension 2:",
      end=" ")
wv, Vv = np.linalg.eigh(rk)
idx = np.argsort(wv)[::-1][:2]
Mr = Vv[:, idx] @ np.diag(np.sqrt(wv[idx]))
print(np.allclose(Mr @ Mr.conj().T, rk))

print("\n== 3. Schmidt ==")
Mg = rng.normal(size=(3, 5)) + 1j * rng.normal(size=(3, 5))
Mg /= np.linalg.norm(Mg)
sv = np.linalg.svd(Mg, compute_uv=False)
rX, rY = Mg @ Mg.conj().T, (Mg.conj().T @ Mg).T
print("  coeficientes de Schmidt^2:", np.round(sv ** 2, 5))
print("  autovalores no nulos de X:", np.round(np.sort(np.linalg.eigvalsh(rX))[::-1], 5), "| de Y:", np.round(np.sort(np.linalg.eigvalsh(rY))[::-1][:3], 5))

print("\n== 4. Fidelidad F = Tr sqrt(sqrt(rho) sigma sqrt(rho)) ==")
mx = [0.0, 0.0, 0.0]
for _ in range(100):
    a, b = rho_al(3), rho_al(3)
    f = F(a, b)
    mx[0] = max(mx[0], abs(f - F(b, a)))
    mx[1] = max(mx[1], abs(f - traza_norm(sqrtm_psd(a) @ sqrtm_psd(b))))
    s = sqrtm_psd(b) @ sqrtm_psd(a)
    mx[2] = max(mx[2], abs(f - abs(np.trace(s @ (lambda u, _s, vh: (u @ vh).conj().T)(*np.linalg.svd(s))))))
print(f"  max |F(a,b) - F(b,a)| = {mx[0]:.1e} | max |F - ||sqrt a sqrt b||_1| = {mx[1]:.1e} | max |F - max_U Tr(sqrt b sqrt a U)| = {mx[2]:.1e}")
u1, u2 = rng.normal(size=2) + 1j * rng.normal(size=2), rng.normal(size=2) + 1j * rng.normal(size=2)
u1, u2 = u1 / np.linalg.norm(u1), u2 / np.linalg.norm(u2)
print(f"  puros: F = {F(np.outer(u1, u1.conj()), np.outer(u2, u2.conj())):.6f} vs |<phi|psi>| = {abs(u1.conj() @ u2):.6f}")
s = rho_al(2)
print(f"  uno puro: F(|phi><phi|, s) = {F(np.outer(u1, u1.conj()), s):.6f} vs sqrt(<phi|s|phi>) = {np.sqrt((u1.conj() @ s @ u1).real):.6f}")
a1, a2, b1, b2 = rho_al(2), rho_al(2), rho_al(2), rho_al(2)
print(f"  multiplicativa: F(a1(x)a2, b1(x)b2) = {F(np.kron(a1, a2), np.kron(b1, b2)):.6f} vs F(a1,b1) F(a2,b2) = {F(a1, b1) * F(a2, b2):.6f}")
print(f"  F(a,a) = {F(a1, a1):.6f}; F de estados ortogonales |0>,|1> = {F(np.diag([1, 0]).astype(complex), np.diag([0, 1]).astype(complex)):.1e}")

print("\n== 5. Monotonia, Fuchs-van de Graaf, medicion suave ==")
g = 0.4
K = [np.array([[1, 0], [0, np.sqrt(1 - g)]], dtype=complex), np.array([[0, np.sqrt(g)], [0, 0]], dtype=complex)]
canal_ad = lambda r: sum(A @ r @ A.conj().T for A in K)
canal_dep = lambda r: 0.6 * r + 0.4 * np.trace(r) * I2 / 2
viol = {"amortiguamiento": 0, "despolarizante": 0}
fvg = [True, True]
for _ in range(500):
    a, b = rho_al(2), rho_al(2)
    f = F(a, b)
    viol["amortiguamiento"] += F(canal_ad(a), canal_ad(b)) < f - 1e-9
    viol["despolarizante"] += F(canal_dep(a), canal_dep(b)) < f - 1e-9
    d = 0.5 * np.abs(np.linalg.eigvalsh(a - b)).sum()
    fvg[0] &= (1 - d <= f + 1e-9)
    fvg[1] &= (f <= np.sqrt(max(0, 1 - d ** 2)) + 1e-9)
print("  violaciones de F(a,b) <= F(canal(a), canal(b)) en 500 pares:", viol)
print("  Fuchs-van de Graaf: 1 - T <= F ok:", fvg[0], "| F <= sqrt(1 - T^2) ok:", fvg[1], "(T = distancia traza = ||a-b||_1 / 2)")
ok_gm = True
for _ in range(300):
    r = rho_al(3)
    P0 = np.diag(rng.uniform(0.8, 1, 3)).astype(complex)       # 0 <= P0 <= I
    pr = np.trace(P0 @ r).real
    post = sqrtm_psd(P0) @ r @ sqrtm_psd(P0) / pr
    eps = 1 - pr + 1e-9
    ok_gm &= F(r, post) ** 2 > 1 - eps - 1e-9
print("  medicion suave: F(rho, post)^2 > 1 - eps cuando Tr(P0 rho) > 1 - eps (300 casos):", bool(ok_gm))

print("\n== 6. Uhlmann ==")
mejor, dif = 0.0, 0.0
for _ in range(50):
    a, b = rho_al(3), rho_al(3)
    Mphi = sqrtm_psd(a)                                         # purificacion de a
    # purificaciones de b: sqrt(b) W; el solape es Tr(Mphi^dag sqrt(b) W)
    X = Mphi.conj().T @ sqrtm_psd(b)
    u, _s, vh = np.linalg.svd(X)
    W_opt = (u @ vh).conj().T
    sol_opt = abs(np.trace(X @ W_opt))
    dif = max(dif, abs(sol_opt - F(a, b)))
    for _ in range(100):
        mejor = max(mejor, abs(np.trace(X @ u_al(3))) - F(a, b))
print(f"  max |solape optimo - F| en 50 pares: {dif:.1e}")
print(f"  mayor ventaja de una unitaria aleatoria sobre F: {mejor:.1e} (<= 0 si F es el maximo)")
