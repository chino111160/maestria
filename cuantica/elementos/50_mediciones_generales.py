"""Paso 50: relectura directa de la leccion 3 («General measurements») del curso
IBM «General formulation of quantum information». Verifica con NumPy:
mediciones generales, medicion tetraedrica, medicion como canal (Kraus y Choi),
mediciones parciales, teorema de Naimark, discriminacion (Helstrom, HYKL) y
tomografia (Pauli y tetraedrica)."""
import numpy as np

rng = np.random.default_rng(50)
I2 = np.eye(2)
sx = np.array([[0, 1], [1, 0]], complex)
sy = np.array([[0, -1j], [1j, 0]])
sz = np.array([[1, 0], [0, -1]], complex)
ok_all = []


def chk(nombre, cond, extra=""):
    ok_all.append(bool(cond))
    print(("OK   " if cond else "FALLA"), nombre, extra)


def ket(*v):
    return np.array(v, complex).reshape(-1, 1)


def proj(v):
    v = np.asarray(v, complex).reshape(-1, 1)
    return v @ v.conj().T


def psd(M, tol=1e-9):
    return np.linalg.eigvalsh((M + M.conj().T) / 2).min() > -tol


def rand_state(n, rank=None):
    rank = rank or n
    G = rng.normal(size=(n, rank)) + 1j * rng.normal(size=(n, rank))
    R = G @ G.conj().T
    return R / np.trace(R).real


def sqrtm_psd(P):
    w, V = np.linalg.eigh((P + P.conj().T) / 2)
    return (V * np.sqrt(np.clip(w, 0, None))) @ V.conj().T


def ptrace(M, dims, keep):
    """traza parcial; dims lista, keep lista de indices a conservar"""
    n = len(dims)
    M = M.reshape(dims + dims)
    idx = list(range(n))
    trace_out = [i for i in idx if i not in keep]
    cur = n
    for k, i in enumerate(sorted(trace_out, reverse=True)):
        M = np.trace(M, axis1=i, axis2=i + cur)
        cur -= 1
    d = int(np.prod([dims[i] for i in keep]))
    return M.reshape(d, d)


def rand_povm(n, m):
    G = [rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)) for _ in range(m)]
    A = [g @ g.conj().T for g in G]
    S = sum(A)
    Sm = np.linalg.inv(sqrtm_psd(S))
    return [Sm @ a @ Sm for a in A]


print("== 1. Ejemplos de la pagina ==")
P0 = np.array([[2, 1], [1, 1]]) / 3
P1 = np.array([[1, -1], [-1, 2]]) / 3
chk("P0+P1 = I", np.allclose(P0 + P1, I2))
chk("P0 y P1 semidefinidas positivas", psd(P0) and psd(P1))
ev = np.sort(np.linalg.eigvalsh(P0))
chk("autovalores de P0 = 1/2 -+ sqrt(5)/6", np.allclose(ev, [0.5 - np.sqrt(5) / 6, 0.5 + np.sqrt(5) / 6]), str(ev))
ev1 = np.sort(np.linalg.eigvalsh(P1))
chk("autovalores de P1 tambien 1/2 -+ sqrt(5)/6", np.allclose(ev1, ev), str(ev1))
chk("ni P0 ni P1 son proyectores", not np.allclose(P0 @ P0, P0) and not np.allclose(P1 @ P1, P1))
rho_plus = proj([1, 1]) / 2
p0 = np.trace(P0 @ rho_plus).real
p1 = np.trace(P1 @ rho_plus).real
chk("probabilidades sobre |+>: 5/6 y 1/6", np.isclose(p0, 5 / 6) and np.isclose(p1, 1 / 6), f"{p0:.4f} {p1:.4f}")

print("== 2. Medicion tetraedrica ==")
w = np.exp(2j * np.pi / 3)
phis = [ket(1, 0),
        ket(1 / np.sqrt(3), np.sqrt(2 / 3)),
        ket(1 / np.sqrt(3), np.sqrt(2 / 3) * w),
        ket(1 / np.sqrt(3), np.sqrt(2 / 3) * np.conj(w))]
Pt = [proj(f) / 2 for f in phis]
chk("sum P_a = I (tetraedrica)", np.allclose(sum(Pt), I2))
G = np.array([[abs((a.conj().T @ b)[0, 0]) ** 2 for b in phis] for a in phis])
chk("|<phi_a|phi_b>|^2 = 1 si a=b, 1/3 si no", np.allclose(G, np.where(np.eye(4) == 1, 1, 1 / 3)))
# matrices de la pagina
M1 = np.array([[1 / 3, np.sqrt(2) / 3], [np.sqrt(2) / 3, 2 / 3]])
M2 = np.array([[1 / 3, -1 / (3 * np.sqrt(2)) - 1j / np.sqrt(6)], [-1 / (3 * np.sqrt(2)) + 1j / np.sqrt(6), 2 / 3]])
M3 = M2.conj()
chk("matrices |phi_a><phi_a| de la pagina", np.allclose(proj(phis[1]), M1) and np.allclose(proj(phis[2]), M2) and np.allclose(proj(phis[3]), M3))
bl = []
for f in phis:
    r = proj(f)
    bl.append([np.trace(r @ s).real for s in (sx, sy, sz)])
bl = np.array(bl)
chk("vectores de Bloch (0,0,1), (2sqrt2/3,0,-1/3), (-sqrt2/3, +-sqrt(2/3), -1/3)",
    np.allclose(bl[0], [0, 0, 1]) and np.allclose(bl[1], [2 * np.sqrt(2) / 3, 0, -1 / 3])
    and np.allclose(bl[2], [-np.sqrt(2) / 3, np.sqrt(2 / 3), -1 / 3])
    and np.allclose(bl[3], [-np.sqrt(2) / 3, -np.sqrt(2 / 3), -1 / 3]))
D = bl @ bl.T
chk("forman un tetraedro regular (producto escalar -1/3)", np.allclose(D, np.where(np.eye(4) == 1, 1, -1 / 3)))
chk("las cuatro |phi_a><phi_a| son linealmente independientes",
    np.linalg.matrix_rank(np.array([proj(f).reshape(-1) for f in phis]), tol=1e-9) == 4)

print("== 3. Medicion como canal (Kraus y Choi) ==")
def kraus_act(Ks, rho):
    return sum(K @ rho @ K.conj().T for K in Ks)

Ps = rand_povm(3, 5)
chk("POVM aleatorio 3x3 con 5 resultados valido", np.allclose(sum(Ps), np.eye(3)) and all(psd(P) for P in Ps))
m = len(Ps)
rho = rand_state(3)
Phi = lambda r: sum(np.trace(P @ r) * np.diag(np.eye(m)[a]) for a, P in enumerate(Ps)).astype(complex)
out = Phi(rho)
chk("Phi(rho) diagonal con probabilidades Tr(P_a rho)", np.allclose(out, np.diag([np.trace(P @ rho).real for P in Ps])))
chk("Delta o Phi = Phi (salida ya clasica)", np.allclose(np.diag(np.diag(out)), out))
# Kraus: A_{a,k} = |a><k| sqrt(P_a)
Ks = []
for a, P in enumerate(Ps):
    for k in range(3):
        Ks.append(np.outer(np.eye(m)[a], np.eye(3)[k]) @ sqrtm_psd(P))
chk("Kraus |a><k| sqrt(P_a): sum A^dag A = I", np.allclose(sum(K.conj().T @ K for K in Ks), np.eye(3)))
chk("Kraus reproducen la medicion", np.allclose(kraus_act(Ks, rho), out))
# Choi J = sum P_a^T (x) |a><a|  (orden X (x) Y)
J = sum(np.kron(P.T, np.diag(np.eye(m)[a])) for a, P in enumerate(Ps))
Jdef = sum(np.kron(np.outer(np.eye(3)[i], np.eye(3)[j]), Phi(np.outer(np.eye(3)[i], np.eye(3)[j]))) for i in range(3) for j in range(3))
chk("Choi = sum P_a^T (x) |a><a| coincide con la definicion", np.allclose(J, Jdef))
chk("Choi PSD y Tr_Y J = I", psd(J) and np.allclose(ptrace(J, [3, m], [0]), np.eye(3)))
chk("Phi(rho) = Tr_X[(rho^T (x) I) J]", np.allclose(ptrace(np.kron(rho.T, np.eye(m)) @ J, [3, m], [1]), out))

print("== 4. Mediciones parciales y estados cuantico-clasicos ==")
dX, dZ = 2, 3
Pq = rand_povm(dX, 3)
rhoXZ = rand_state(dX * dZ)
pa = [np.trace(np.kron(P, np.eye(dZ)) @ rhoXZ).real for P in Pq]
chk("p(a) = Tr((P_a (x) I) rho) suman 1", np.isclose(sum(pa), 1) and min(pa) >= 0)
sig = [ptrace(np.kron(P, np.eye(dZ)) @ rhoXZ, [dX, dZ], [1]) / p for P, p in zip(Pq, pa)]
chk("sigma_a son estados (PSD, traza 1)", all(psd(s) and np.isclose(np.trace(s).real, 1) for s in sig))
rhoZ = ptrace(rhoXZ, [dX, dZ], [1])
chk("sum_a p(a) sigma_a = rho_Z (el medir X no altera la marginal de Z)", np.allclose(sum(p * s for p, s in zip(pa, sig)), rhoZ))
# estado cuantico-clasico: (Phi (x) Id)(rho)
mm = 3
def cq(rho_xz):
    out = np.zeros((mm * dZ, mm * dZ), complex)
    # Phi(X) = sum_a Tr(P_a X)|a><a|  aplicado a la parte X
    for a, P in enumerate(Pq):
        Za = ptrace(np.kron(P, np.eye(dZ)) @ rho_xz, [dX, dZ], [1])
        out += np.kron(np.diag(np.eye(mm)[a]), Za)
    return out
cqs = cq(rhoXZ)
chk("estado cuantico-clasico = sum p(a) |a><a| (x) sigma_a",
    np.allclose(cqs, sum(p * np.kron(np.diag(np.eye(mm)[a]), s) for a, (p, s) in enumerate(zip(pa, sig)))))
# r = 3 sistemas, mediciones producto
Pa_ = rand_povm(2, 2); Pb_ = rand_povm(2, 3); Pc_ = rand_povm(2, 2)
r3 = rand_state(8)
tot = 0
for A in Pa_:
    for B in Pb_:
        for C in Pc_:
            tot += np.trace(np.kron(np.kron(A, B), C) @ r3).real
chk("r=3: probabilidades conjuntas Tr((P (x) Q (x) R) rho) suman 1", np.isclose(tot, 1))
# probabilidad conjunta = secuencial (primero medir A, luego B|a, luego C|ab)
a0, b0, c0 = 1, 2, 0
joint = np.trace(np.kron(np.kron(Pa_[a0], Pb_[b0]), Pc_[c0]) @ r3).real
pA = np.trace(np.kron(np.kron(Pa_[a0], I2), I2) @ r3).real
s1 = ptrace(np.kron(np.kron(Pa_[a0], I2), I2) @ r3, [2, 2, 2], [1, 2]) / pA
pB = np.trace(np.kron(Pb_[b0], I2) @ s1).real
s2 = ptrace(np.kron(Pb_[b0], I2) @ s1, [2, 2], [1]) / pB
pC = np.trace(Pc_[c0] @ s2).real
chk("p conjunta = p(a) p(b|a) p(c|ab) con los estados condicionados de la pagina", np.isclose(joint, pA * pB * pC))

print("== 5. Teorema de Naimark ==")
def naimark_unitary(Ps, rng2):
    m, n = len(Ps), Ps[0].shape[0]
    first = np.vstack([sqrtm_psd(P) for P in Ps])         # (m n) x n
    chk_ortho = np.allclose(first.conj().T @ first, np.eye(n))
    # completar con Gram-Schmidt sobre vectores aleatorios
    cols = [first[:, i] for i in range(n)]
    while len(cols) < m * n:
        v = rng2.normal(size=m * n) + 1j * rng2.normal(size=m * n)
        for c in cols:
            v = v - c * (c.conj() @ v)
        for c in cols:
            v = v - c * (c.conj() @ v)
        nv = np.linalg.norm(v)
        if nv > 1e-8:
            cols.append(v / nv)
    return np.array(cols).T, chk_ortho

for (n, m) in [(2, 3), (2, 4), (3, 5), (4, 6)]:
    Pn = rand_povm(n, m)
    U, orto = naimark_unitary(Pn, rng)
    chk(f"n={n}, m={m}: las n primeras columnas son ortonormales (<c|gamma>=<c|d>)", orto)
    chk(f"n={n}, m={m}: U unitaria", np.allclose(U.conj().T @ U, np.eye(m * n)))
    rho_n = rand_state(n)
    ket0 = np.zeros((m, m)); ket0[0, 0] = 1
    sigma = U @ np.kron(ket0, rho_n) @ U.conj().T
    rY = ptrace(sigma, [m, n], [0])
    chk(f"n={n}, m={m}: diag de sigma_Y = Tr(P_a rho)",
        np.allclose(np.real(np.diag(rY)), [np.trace(P @ rho_n).real for P in Pn]))
    # bloques de sigma = sqrt(P_a) rho sqrt(P_b)
    ok_b = all(np.allclose(sigma[a * n:(a + 1) * n, b * n:(b + 1) * n], sqrtm_psd(Pn[a]) @ rho_n @ sqrtm_psd(Pn[b]))
               for a in range(m) for b in range(m))
    chk(f"n={n}, m={m}: bloques de sigma = sqrt(P_a) rho sqrt(P_b)", ok_b)
    # estados posteriores de X
    deph = np.zeros_like(sigma)
    for a in range(m):
        deph[a * n:(a + 1) * n, a * n:(a + 1) * n] = sigma[a * n:(a + 1) * n, a * n:(a + 1) * n]
    post = [deph[a * n:(a + 1) * n, a * n:(a + 1) * n] for a in range(m)]
    pr = [np.trace(P @ rho_n).real for P in Pn]
    chk(f"n={n}, m={m}: estado condicionado = sqrt(P_a) rho sqrt(P_a)/Tr(P_a rho)",
        all(np.allclose(post[a] / pr[a], sqrtm_psd(Pn[a]) @ rho_n @ sqrtm_psd(Pn[a]) / pr[a]) for a in range(m)))
    # otra completacion da las mismas probabilidades
    U2, _ = naimark_unitary(Pn, np.random.default_rng(7))
    s2 = U2 @ np.kron(ket0, rho_n) @ U2.conj().T
    chk(f"n={n}, m={m}: otra completacion de U da las mismas probabilidades",
        np.allclose(np.real(np.diag(ptrace(s2, [m, n], [0]))), pr) and not np.allclose(U, U2))
    # libertad V_a: U' = sum |a><a| (x) V_a  . U
    Vs = []
    for _ in range(m):
        Q, _ = np.linalg.qr(rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
        Vs.append(Q)
    Vb = np.zeros((m * n, m * n), complex)
    for a in range(m):
        Vb[a * n:(a + 1) * n, a * n:(a + 1) * n] = Vs[a]
    s3 = Vb @ sigma @ Vb.conj().T
    pr3 = [np.trace(s3[a * n:(a + 1) * n, a * n:(a + 1) * n]).real for a in range(m)]
    chk(f"n={n}, m={m}: con V_a las probabilidades no cambian",
        np.allclose(pr3, pr) and all(np.allclose(s3[a * n:(a + 1) * n, a * n:(a + 1) * n] / pr[a],
                                                  Vs[a] @ sqrtm_psd(Pn[a]) @ rho_n @ sqrtm_psd(Pn[a]) @ Vs[a].conj().T / pr[a]) for a in range(m)))
    # Kraus A_a = V_a sqrt(P_a): sum A^dag A = I y estado condicionado
    Ak = [Vs[a] @ sqrtm_psd(Pn[a]) for a in range(m)]
    chk(f"n={n}, m={m}: Kraus V_a sqrt(P_a) cumplen sum A^dag A = I",
        np.allclose(sum(A.conj().T @ A for A in Ak), np.eye(n)))
    chk(f"n={n}, m={m}: A_a^dag A_a = P_a, prob. Tr(A^dag A rho) = Tr(P_a rho)",
        all(np.allclose(A.conj().T @ A, P) for A, P in zip(Ak, Pn)))
# raiz cuadrada unica y Q^2 = P
Ptest = rand_povm(3, 2)[0]
Q = sqrtm_psd(Ptest)
chk("raiz cuadrada PSD: Q^2 = P y Q es PSD", np.allclose(Q @ Q, Ptest) and psd(Q))
Qrot = Q @ np.linalg.qr(rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3)))[0]
chk("una raiz no PSD (Q U) tambien cumple (QU)(QU)^dag = P pero no es la raiz PSD", np.allclose(Qrot @ Qrot.conj().T, Ptest) and not psd(Qrot))

print("== 6. Discriminacion de estados ==")
def trace_norm(M):
    return np.abs(np.linalg.eigvalsh((M + M.conj().T) / 2)).sum()

for n in (2, 3):
    r0, r1 = rand_state(n), rand_state(n)
    p = rng.uniform(0.2, 0.8)
    Dm = p * r0 - (1 - p) * r1
    w_, V = np.linalg.eigh(Dm)
    Pi0 = sum(proj(V[:, k]) for k in range(n) if w_[k] >= 0)
    Pi1 = np.eye(n) - Pi0
    pcorr = p * np.trace(Pi0 @ r0).real + (1 - p) * np.trace(Pi1 @ r1).real
    hel = (1 + trace_norm(Dm)) / 2
    chk(f"Helstrom n={n}: prob. de acierto de Pi = (1+||p r0-(1-p) r1||_1)/2", np.isclose(pcorr, hel), f"{pcorr:.5f}")
    # las tres expresiones de la correctitud con P0 arbitrario
    P0r = rand_povm(n, 2)[0]
    e1 = p * np.trace(P0r @ r0).real + (1 - p) * np.trace((np.eye(n) - P0r) @ r1).real
    e2 = np.trace(P0r @ Dm).real + 1 - p
    e3 = p - np.trace((np.eye(n) - P0r) @ Dm).real
    e4 = 0.5 * (np.trace((2 * P0r - np.eye(n)) @ Dm).real + 1)
    chk(f"Helstrom n={n}: las expresiones algebraicas de la pagina coinciden", np.allclose([e1, e2, e3], e1) and np.isclose(e4, e1))
    best = 0
    for _ in range(4000):
        Pr = rand_povm(n, 2)[0]
        best = max(best, p * np.trace(Pr @ r0).real + (1 - p) * np.trace((np.eye(n) - Pr) @ r1).real)
    chk(f"Helstrom n={n}: 4000 POVM aleatorios no superan el optimo", best <= hel + 1e-9, f"mejor aleatorio {best:.5f}")
# trace norm 1 si orthogonales / 0 si iguales
chk("estados ortogonales con p=1/2 se distinguen con prob. 1", np.isclose((1 + trace_norm(0.5 * proj([1, 0]) - 0.5 * proj([0, 1]))) / 2, 1))
chk("estados iguales con p=1/2: prob. 1/2", np.isclose((1 + trace_norm(0.5 * proj([1, 0]) - 0.5 * proj([1, 0]))) / 2, 0.5))

# tetraedricos: exito 1/2 y condicion HYKL
rhos = [proj(f) for f in phis]
ps = [0.25] * 4
succ = sum(ps[a] * np.trace(Pt[a] @ rhos[a]).real for a in range(4))
chk("tetraedrica: probabilidad de acierto = 1/2", np.isclose(succ, 0.5), f"{succ}")
Y = sum(ps[b] * rhos[b] @ Pt[b] for b in range(4))
Qs = [Y - ps[a] * rhos[a] for a in range(4)]
chk("HYKL: Q_a = sum_b p_b rho_b P_b - p_a rho_a es PSD (tetraedrica optima)", all(psd(q) for q in Qs))
chk("Q_a = (I - |phi_a><phi_a|)/4", all(np.allclose(Qs[a], (I2 - rhos[a]) / 4) for a in range(4)))
# medicion estandar en la base de Z sobre cuatro estados: acierto?
Pz = [proj([1, 0]), proj([0, 1])]
# asignar a cada phi_a el resultado mas probable: 0->0, 1..3->1
succ_z = 0.25 * (np.trace(Pz[0] @ rhos[0]).real + sum(np.trace(Pz[1] @ rhos[a]).real for a in (1, 2, 3)))
Yz = 0.25 * (rhos[0] @ Pz[0] + sum(rhos[a] @ Pz[1] for a in (1, 2, 3)))
# P por resultado (a=0->P0, a=1,2,3 -> lo mismo no es una medicion de 4 resultados): usar medicion 4 resultados con ceros
Pz4 = [Pz[0], Pz[1], np.zeros((2, 2)), np.zeros((2, 2))]
Yz4 = sum(ps[b] * rhos[b] @ Pz4[b] for b in range(4))
Qz = [Yz4 - ps[a] * rhos[a] for a in range(4)]
chk("una medicion no optima (base Z con 2 de 4 resultados) viola HYKL", not all(psd(q) for q in Qz))
chk("tetraedrica: 20000 POVM aleatorios de 4 resultados no superan 1/2",
    max(sum(ps[a] * np.trace(Pr[a] @ rhos[a]).real for a in range(4)) for Pr in (rand_povm(2, 4) for _ in range(20000))) <= 0.5 + 1e-9)
# trio (trine): optimo 2/3 y HYKL
trine = []
for k in range(3):
    ang = 2 * np.pi * k / 3
    trine.append(proj([np.cos(ang / 2 * 1.0), np.sin(ang / 2 * 1.0)]) if False else proj([np.cos(np.pi * k / 3), np.sin(np.pi * k / 3)]))
Pr3 = [(2 / 3) * t for t in trine]
chk("trine: P_k = (2/3)|t_k><t_k| es una medicion", np.allclose(sum(Pr3), I2))
s3p = sum((1 / 3) * np.trace(Pr3[k] @ trine[k]).real for k in range(3))
Y3 = sum((1 / 3) * trine[b] @ Pr3[b] for b in range(3))
chk("trine: acierto 2/3 y HYKL se cumple", np.isclose(s3p, 2 / 3) and all(psd(Y3 - (1 / 3) * trine[a]) for a in range(3)), f"{s3p:.4f}")

print("== 7. Tomografia ==")
rho_t = rand_state(2)
def meas_probs(rho_, basis):
    return [np.trace(b @ rho_).real for b in basis]
true = [np.trace(rho_t @ s).real for s in (sx, sy, sz)]
chk("rho = (I + sum Tr(sigma rho) sigma)/2 para un qubit", np.allclose((I2 + sum(t * s for t, s in zip(true, (sx, sy, sz)))) / 2, rho_t))
plus, minus = ket(1, 1) / np.sqrt(2), ket(1, -1) / np.sqrt(2)
pi_, mi_ = ket(1, 1j) / np.sqrt(2), ket(1, -1j) / np.sqrt(2)
chk("<+|rho|+> - <-|rho|-> = Tr(sigma_x rho) (y los de y, z)",
    np.isclose((plus.conj().T @ rho_t @ plus - minus.conj().T @ rho_t @ minus)[0, 0].real, true[0])
    and np.isclose((pi_.conj().T @ rho_t @ pi_ - mi_.conj().T @ rho_t @ mi_)[0, 0].real, true[1])
    and np.isclose(rho_t[0, 0].real - rho_t[1, 1].real, true[2]))

def tomo_pauli(rho_, N, rng2):
    Nx = N // 3
    est = []
    for s in (sx, sy, sz):
        w_, V = np.linalg.eigh(s)
        probs = [np.trace(proj(V[:, k]) @ rho_).real for k in range(2)]
        c = rng2.multinomial(Nx, np.clip(probs, 0, None) / sum(probs))
        est.append((c[1] * 1 + c[0] * (-1)) / Nx)   # eigenvalores -1, +1 en orden ascendente
    return (I2 + sum(e * s for e, s in zip(est, (sx, sy, sz)))) / 2

errs = {}
for N in (3000, 30000, 300000):
    e = np.mean([np.linalg.norm(tomo_pauli(rho_t, N, rng) - rho_t) for _ in range(60)])
    errs[N] = e
chk("tomografia Pauli: el error cae como 1/sqrt(N)", errs[300000] < errs[30000] < errs[3000]
    and 2.5 < errs[3000] / errs[30000] < 4.0 and 2.5 < errs[30000] / errs[300000] < 4.0,
    f"{errs[3000]:.4f} {errs[30000]:.4f} {errs[300000]:.4f}")
# estimador de estado casi puro puede no ser PSD
pure = proj([np.cos(0.3), np.sin(0.3) * np.exp(0.7j)])
neg = 0; trace_ok = True; herm = True
for _ in range(300):
    est = tomo_pauli(pure, 300, rng)
    trace_ok &= np.isclose(np.trace(est).real, 1)
    herm &= np.allclose(est, est.conj().T)
    neg += not psd(est, tol=1e-12)
chk("el estimador Pauli tiene traza 1 y es hermitico", trace_ok and herm)
chk("el estimador Pauli de un estado puro con N finito falla a menudo en ser PSD", neg > 50, f"{neg}/300 no PSD")
def redondear(M):
    w_, V = np.linalg.eigh(M)
    w_ = np.clip(w_, 0, None)
    R = (V * w_) @ V.conj().T
    return R / np.trace(R).real
estm = None
for _ in range(300):
    e_ = tomo_pauli(pure, 300, rng)
    if not psd(e_, tol=1e-12):
        estm = e_; break
R = redondear(estm)
chk("redondeo (autovalores negativos a 0 y renormalizar) devuelve una matriz de densidad", psd(R) and np.isclose(np.trace(R).real, 1)
    and np.linalg.norm(R - pure) <= np.linalg.norm(estm - pure) + 1e-12)

# tomografia tetraedrica
def tomo_tetra(rho_, N, rng2):
    probs = np.array([np.trace(P @ rho_).real for P in Pt])
    n = rng2.multinomial(N, probs / probs.sum())
    return sum((3 * n[a] / N - 0.5) * proj(phis[a]) for a in range(4))

rr = rand_state(2)
exact = sum((3 * np.trace(Pt[a] @ rr).real - 0.5) * proj(phis[a]) for a in range(4))
chk("formula rho = sum (3 Tr(P_a rho) - 1/2)|phi_a><phi_a| (rho aleatorio)", np.allclose(exact, rr))
vs = [rng.normal(size=2) + 1j * rng.normal(size=2) for _ in range(5)]
vs = [v / np.linalg.norm(v) for v in vs]
chk("... y para estados puros aleatorios", all(np.allclose(sum((3 * np.trace(Pt[a] @ proj(v)).real - 0.5) * proj(phis[a]) for a in range(4)), proj(v))
                                                for v in vs))
e1 = np.mean([np.linalg.norm(tomo_tetra(rho_t, 1000, rng) - rho_t) for _ in range(80)])
e2 = np.mean([np.linalg.norm(tomo_tetra(rho_t, 100000, rng) - rho_t) for _ in range(80)])
chk("tomografia tetraedrica converge (error ~ 1/sqrt(N))", 7 < e1 / e2 < 14, f"{e1:.4f} {e2:.4f}")
et = tomo_tetra(pure, 200, rng)
chk("estimador tetraedrico: hermitico y traza 1", np.allclose(et, et.conj().T) and np.isclose(np.trace(et).real, 1))
negt = sum(not psd(tomo_tetra(pure, 200, rng), tol=1e-12) for _ in range(300))
chk("estimador tetraedrico de un estado puro tambien puede no ser PSD", negt > 50, f"{negt}/300 no PSD")
# comparacion de coste en numero de ajustes
print("\nResultado:", "todo OK" if all(ok_all) else f"{ok_all.count(False)} FALLOS", f"({sum(ok_all)}/{len(ok_all)})")
