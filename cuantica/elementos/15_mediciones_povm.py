"""Paso 15: mediciones generales (leccion 'General measurements' del curso IBM 'General formulation').

Se verifica con matrices exactas:
  1. POVM no proyectiva del curso: P0 = [[2/3,1/3],[1/3,1/3]], P1 = [[1/3,-1/3],[-1/3,2/3]]; autovalores 1/2 +- sqrt(5)/6,
     suma = I, probabilidades 5/6 y 1/6 con |+>.
  2. POVM tetraedrica P_a = |phi_a><phi_a|/2: suma = I, |<phi_a|phi_b>|^2 = 1/3.
  3. Naimark: unitaria U con sqrt(P_a) en la primera columna de bloques; medir el auxiliar da p(a) = Tr(P_a rho).
  4. Medicion como canal (Kraus P_a = sum A_k^dag |a><a| A_k) y estado posterior sqrt(P_a) rho sqrt(P_a) / p(a).
  5. Helstrom: P_exito = 1/2 + 1/2 ||p rho0 - (1-p) rho1||_1 y que ninguna POVM de 2 resultados aleatoria lo supera.
  6. Tetraedrica con 4 estados: acierta 1/2; condicion de optimalidad Q_a = (1/4)(I - |phi_a><phi_a|) >= 0.
  7. Tomografia: Pauli y tetraedrica, estimador, positividad y redondeo, convergencia ~ 1/sqrt(N).
NO se verifica: cotas de Hoeffding, mediciones conjuntas sobre N copias, instrumentos cuanticos.
"""
import numpy as np

rng = np.random.default_rng(7)
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
ket = lambda v: np.array(v, dtype=complex).reshape(-1, 1)
proy = lambda v: v @ v.conj().T


def sqrtm_psd(P):
    w, V = np.linalg.eigh(P)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None))) @ V.conj().T


def rho_aleatoria(d=2):
    M = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    R = M @ M.conj().T
    return R / np.trace(R)


print("== 1. POVM no proyectiva del curso ==")
P0 = np.array([[2 / 3, 1 / 3], [1 / 3, 1 / 3]], dtype=complex)
P1 = np.array([[1 / 3, -1 / 3], [-1 / 3, 2 / 3]], dtype=complex)
print("  autovalores P0:", np.round(np.linalg.eigvalsh(P0), 5), "| P1:", np.round(np.linalg.eigvalsh(P1), 5),
      "| 1/2 +- sqrt5/6 =", np.round([0.5 - np.sqrt(5) / 6, 0.5 + np.sqrt(5) / 6], 5))
print("  P0 + P1 = I:", np.allclose(P0 + P1, I2))
plus = proy(ket([1, 1]) / np.sqrt(2))
print("  Tr(P0 rho), Tr(P1 rho) con |+>:", np.round(np.trace(P0 @ plus).real, 5), np.round(np.trace(P1 @ plus).real, 5), "(5/6, 1/6)")
print("  no es proyectiva (P0^2 != P0):", not np.allclose(P0 @ P0, P0))

print("\n== 2. Medicion tetraedrica ==")
phi = [ket([1, 0])] + [ket([1 / np.sqrt(3), np.sqrt(2 / 3) * np.exp(2j * np.pi * k / 3)]) for k in range(3)]
Pt = [proy(f) / 2 for f in phi]
print("  suma P_a = I:", np.allclose(sum(Pt), I2))
print("  |<phi_a|phi_b>|^2 (a != b):", np.round([abs((phi[a].conj().T @ phi[b])[0, 0]) ** 2 for a in range(4) for b in range(a + 1, 4)], 5), "(1/3)")

print("\n== 3. Naimark: auxiliar |0>, unitaria, medir el auxiliar ==")


def naimark(Ps):
    m, n = len(Ps), Ps[0].shape[0]
    cols = np.vstack([sqrtm_psd(P) for P in Ps])          # (m n) x n: primera columna de bloques
    B = np.hstack([cols, rng.normal(size=(m * n, m * n - n)) + 0j])
    Qf, _ = np.linalg.qr(B)
    Qf[:, :n] = cols
    return Qf


for nombre, Ps in (("curso (2 resultados)", [P0, P1]), ("tetraedrica (4)", Pt)):
    m = len(Ps)
    U = naimark(Ps)
    print(f"  {nombre}: U unitaria: {np.allclose(U.conj().T @ U, np.eye(U.shape[0]))}", end=" | ")
    rho = rho_aleatoria()
    aux0 = np.zeros((m, m), dtype=complex)
    aux0[0, 0] = 1
    big = U @ np.kron(aux0, rho) @ U.conj().T                # auxiliar primero (indice de bloque), X despues
    p_aux = [np.trace(big[a * 2:(a + 1) * 2, a * 2:(a + 1) * 2]).real for a in range(m)]
    p_povm = [np.trace(P @ rho).real for P in Ps]
    print("p(a) Naimark == Tr(P_a rho):", np.allclose(p_aux, p_povm))

print("\n== 4. Estado posterior sqrt(P_a) rho sqrt(P_a) / p(a) y Kraus ==")
rho = rho_aleatoria()
for a, P in enumerate((P0, P1)):
    A = sqrtm_psd(P)
    p = np.trace(A @ rho @ A.conj().T).real
    post = A @ rho @ A.conj().T / p
    print(f"  a={a}: p = {p:.4f} = Tr(P_a rho) = {np.trace(P @ rho).real:.4f} | traza posterior = {np.trace(post).real:.3f} | posterior hermitico: {np.allclose(post, post.conj().T)}")
print("  sum A_a^dag A_a = I con A_a = sqrt(P_a):", np.allclose(sqrtm_psd(P0).conj().T @ sqrtm_psd(P0) + sqrtm_psd(P1).conj().T @ sqrtm_psd(P1), I2))

print("\n== 5. Helstrom (dos estados) ==")
maxdif, mejor_rand = 0.0, 0.0
for _ in range(200):
    r0, r1, p = rho_aleatoria(), rho_aleatoria(), rng.uniform(0.1, 0.9)
    D = p * r0 - (1 - p) * r1
    w, V = np.linalg.eigh(D)
    Pi0 = V[:, w >= 0] @ V[:, w >= 0].conj().T
    exito = p * np.trace(Pi0 @ r0).real + (1 - p) * np.trace((I2 - Pi0) @ r1).real
    helstrom = 0.5 + 0.5 * np.abs(w).sum()
    maxdif = max(maxdif, abs(exito - helstrom))
    for _ in range(50):                                      # POVM de 2 resultados aleatoria: 0 <= E <= I
        M = rho_aleatoria() * rng.uniform(0, 2)
        wE, VE = np.linalg.eigh(M)
        E0 = VE @ np.diag(np.clip(wE, 0, 1)) @ VE.conj().T
        s = p * np.trace(E0 @ r0).real + (1 - p) * np.trace((I2 - E0) @ r1).real
        mejor_rand = max(mejor_rand, s - helstrom)
print(f"  max |P_exito(proyectores de D) - Helstrom| en 200 casos: {maxdif:.1e}")
print(f"  mayor ventaja de una POVM aleatoria sobre Helstrom: {mejor_rand:.1e} (<= 0 si Helstrom es optimo)")

print("\n== 6. Cuatro estados tetraedricos, probabilidades uniformes ==")
acierto = sum(np.trace(Pt[a] @ proy(phi[a]) / 4).real for a in range(4))
print(f"  P_acierto con la medicion tetraedrica = {acierto:.4f} (curso: 1/2)")
rhos = [proy(f) for f in phi]
ok = True
for a in range(4):
    Q = sum(0.25 * rhos[b] @ Pt[b] for b in range(4)) - 0.25 * rhos[a]
    ok &= np.allclose(Q, (I2 - rhos[a]) / 4)
    ok &= bool(np.all(np.linalg.eigvalsh((Q + Q.conj().T) / 2) > -1e-12))
print("  Q_a = (I - |phi_a><phi_a|)/4 >= 0 para los 4 (condicion de optimalidad):", ok)

print("\n== 7. Tomografia de un qubit ==")
rho_v = rho_aleatoria()


def redondear(R):
    w, V = np.linalg.eigh((R + R.conj().T) / 2)
    w = np.clip(w, 0, None)
    w /= w.sum()
    return V @ np.diag(w) @ V.conj().T


def dist_traza(A, B):
    return 0.5 * np.abs(np.linalg.eigvalsh(A - B)).sum()


print("  formula exacta: rho = sum_a (3 Tr(P_a rho) - 1/2)|phi_a><phi_a|:",
      np.allclose(sum((3 * np.trace(Pt[a] @ rho_v).real - 0.5) * proy(phi[a]) for a in range(4)), rho_v))
print("      N     Pauli (dist. traza)   tetraedrica (dist. traza)")
for N in (100, 1000, 10000, 100000):
    errs_p, errs_t = [], []
    for _ in range(30):
        n3 = N // 3
        alfa = []
        for S in (X, Y, Z):
            pplus = np.clip((1 + np.trace(S @ rho_v).real) / 2, 0, 1)
            k = rng.binomial(n3, pplus)
            alfa.append(2 * k / n3 - 1)
        Rp = (I2 + alfa[0] * X + alfa[1] * Y + alfa[2] * Z) / 2
        pa = np.array([np.trace(Pt[a] @ rho_v).real for a in range(4)])
        cuentas = rng.multinomial(N, pa / pa.sum())
        Rt = sum((3 * cuentas[a] / N - 0.5) * proy(phi[a]) for a in range(4))
        errs_p.append(dist_traza(redondear(Rp), rho_v))
        errs_t.append(dist_traza(redondear(Rt), rho_v))
    print(f"  {N:>6}      {np.mean(errs_p):.4f}               {np.mean(errs_t):.4f}")
print("  (el error baja ~ 1/sqrt(N); el estimador sin redondear puede tener autovalores negativos con N pequeno)")
neg = 0
for _ in range(200):
    cu = rng.multinomial(30, np.array([np.trace(Pt[a] @ proy(phi[0])).real for a in range(4)]) / 2)
    R = sum((3 * cu[a] / 30 - 0.5) * proy(phi[a]) for a in range(4))
    neg += np.linalg.eigvalsh(R).min() < -1e-12
print(f"  estados puros |0>, N=30: estimador no semidefinido positivo en {neg}/200 casos")
