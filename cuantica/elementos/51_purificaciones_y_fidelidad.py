"""Paso 51: relectura directa de la leccion 4 («Purifications and fidelity») del curso
IBM «General formulation of quantum information». Verifica con NumPy: purificaciones,
descomposicion de Schmidt, equivalencia unitaria, superdense coding, bit commitment,
teorema de Hughston-Jozsa-Wootters, fidelidad (propiedades, Fuchs-van de Graaf,
medicion suave) y teorema de Uhlmann."""
import numpy as np

rng = np.random.default_rng(51)
ok_all = []


def chk(nombre, cond, extra=""):
    ok_all.append(bool(cond))
    print(("OK   " if cond else "FALLA"), nombre, extra)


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


def rand_vec(d):
    v = rng.normal(size=d) + 1j * rng.normal(size=d)
    return v / np.linalg.norm(v)


def rand_unitary(n):
    Q, R = np.linalg.qr(rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    return Q * (np.diag(R) / abs(np.diag(R)))


def sqrtm_psd(P):
    w, V = np.linalg.eigh((P + P.conj().T) / 2)
    return (V * np.sqrt(np.clip(w, 0, None))) @ V.conj().T


def ptrace(M, dims, keep):
    n = len(dims)
    M = M.reshape(dims + dims)
    cur = n
    for i in sorted([i for i in range(n) if i not in keep], reverse=True):
        M = np.trace(M, axis1=i, axis2=i + cur)
        cur -= 1
    d = int(np.prod([dims[i] for i in keep]))
    return M.reshape(d, d)


def tnorm(M):
    return np.linalg.svd(M, compute_uv=False).sum()


def F(r, s):
    sr = sqrtm_psd(r)
    return np.linalg.svd(sr @ sqrtm_psd(s), compute_uv=False).sum()


def Ffull(r, s):
    sr = sqrtm_psd(r)
    return np.trace(sqrtm_psd(sr @ s @ sr)).real


def red_X(psi, dX, dY):
    return ptrace(proj(psi), [dX, dY], [0])


def red_Y(psi, dX, dY):
    return ptrace(proj(psi), [dX, dY], [1])


def complete_basis(cols, d):
    A = np.hstack([cols, rng.normal(size=(d, d - cols.shape[1])) + 1j * rng.normal(size=(d, d - cols.shape[1]))])
    Q, _ = np.linalg.qr(A)
    # QR puede cambiar fases de las primeras columnas: restaurarlas
    for k in range(cols.shape[1]):
        ph = (Q[:, k].conj() @ cols[:, k])
        Q[:, k] *= ph / abs(ph)
    return Q


def purif_unitary(psi, phi, dX, dY):
    """unitaria U en Y con (I (x) U) psi = phi, siguiendo la prueba de la pagina"""
    rho = red_X(psi, dX, dY)
    w, V = np.linalg.eigh(rho)
    idx = [k for k in range(dX) if w[k] > 1e-12]
    Psi = psi.reshape(dX, dY)
    Phi = phi.reshape(dX, dY)
    us = np.array([(V[:, k].conj() @ Psi) / np.sqrt(w[k]) for k in idx]).T
    vs = np.array([(V[:, k].conj() @ Phi) / np.sqrt(w[k]) for k in idx]).T
    Ub = complete_basis(us, dY)
    Vb = complete_basis(vs, dY)
    return Vb @ Ub.conj().T


print("== 1. Existencia de purificaciones ==")
for (n, rk) in [(3, 3), (4, 2), (4, 1), (2, 2)]:
    rho = rand_state(n, rk)
    w, V = np.linalg.eigh(rho)
    idx = [k for k in range(n) if w[k] > 1e-12]
    chk(f"n={n}: rango {rk} detectado", len(idx) == rk)
    psi = sum(np.sqrt(w[k]) * np.kron(V[:, k], np.eye(rk)[j]) for j, k in enumerate(idx))
    chk(f"n={n}, rango {rk}: Y con rank(rho) estados purifica", np.allclose(red_X(psi, n, rk), rho))
    # cualquier conjunto ortonormal gamma en un Y mayor
    dY = rk + 2
    G = np.linalg.qr(rng.normal(size=(dY, rk)) + 1j * rng.normal(size=(dY, rk)))[0]
    psi2 = sum(np.sqrt(w[k]) * np.kron(V[:, k], G[:, j]) for j, k in enumerate(idx))
    chk(f"n={n}, rango {rk}: cualquier base ortonormal gamma de un Y mayor tambien purifica", np.allclose(red_X(psi2, n, dY), rho))
# necesidad: con Y de dimension < rango no se puede (rango de la reducida <= dim Y)
rho = rand_state(3, 3)
mx = 0
for _ in range(2000):
    psi = rand_vec(3 * 2)
    mx = max(mx, np.linalg.norm(red_X(psi, 3, 2) - rho))
chk("con dim Y = 2 < rango(rho) = 3 no se logra purificar (el rango de Tr_Y <= dim Y)",
    all(np.linalg.matrix_rank(red_X(rand_vec(6), 3, 2), tol=1e-10) <= 2 for _ in range(50)))
# descomposicion no espectral con n arbitrario (n = 5 > dim) y estados no ortogonales
ph = [rand_vec(2) for _ in range(5)]
pp = rng.dirichlet(np.ones(5))
rho5 = sum(p * proj(f) for p, f in zip(pp, ph))
psi5 = sum(np.sqrt(p) * np.kron(f, np.eye(5)[a]) for a, (p, f) in enumerate(zip(pp, ph)))
chk("combinacion convexa de 5 estados puros no ortogonales de un qubit: sum sqrt(p)|phi>|a> purifica", np.allclose(red_X(psi5, 2, 5), rho5))

print("== 2. Ejemplo de la pagina ==")
rho_e = np.array([[3, 1], [1, 1]]) / 4
th = lambda t: np.array([np.cos(t), np.sin(t)])
c2, s2 = np.cos(np.pi / 8) ** 2, np.sin(np.pi / 8) ** 2
chk("rho = cos^2(pi/8)|psi_{pi/8}><.| + sin^2(pi/8)|psi_{5pi/8}><.|", np.allclose(rho_e, c2 * proj(th(np.pi / 8)) + s2 * proj(th(5 * np.pi / 8))))
chk("autovalores de rho = cos^2(pi/8), sin^2(pi/8)", np.allclose(np.sort(np.linalg.eigvalsh(rho_e)), [s2, c2]))
psiA = np.cos(np.pi / 8) * np.kron(th(np.pi / 8), [1, 0]) + np.sin(np.pi / 8) * np.kron(th(5 * np.pi / 8), [0, 1])
chk("purificacion espectral del ejemplo", np.allclose(red_X(psiA, 2, 2), rho_e))
plus = np.array([1, 1]) / np.sqrt(2)
chk("rho = |0><0|/2 + |+><+|/2 (no espectral)", np.allclose(rho_e, 0.5 * proj([1, 0]) + 0.5 * proj(plus)))
psiB = (np.kron([1, 0], [1, 0]) + np.kron(plus, [0, 1])) / np.sqrt(2)
chk("purificacion |0>|0>/sqrt2 + |+>|1>/sqrt2", np.allclose(red_X(psiB, 2, 2), rho_e))
chk("1/2 no es autovalor de rho y |0>,|+> no son ortogonales", not np.any(np.isclose(np.linalg.eigvalsh(rho_e), 0.5)) and abs(plus[0]) > 0.1)

print("== 3. Descomposicion de Schmidt ==")
for (dX, dY) in [(2, 2), (3, 4), (4, 2)]:
    psi = rand_vec(dX * dY)
    Psi = psi.reshape(dX, dY)
    Uu, s, Vh = np.linalg.svd(Psi)
    coef = s ** 2
    rx = np.sort(np.linalg.eigvalsh(red_X(psi, dX, dY)))[::-1]
    ry = np.sort(np.linalg.eigvalsh(red_Y(psi, dX, dY)))[::-1]
    r = min(dX, dY)
    chk(f"{dX}x{dY}: coeficientes de Schmidt (cuadrados de valores singulares) = autovalores de la reducida de X y de Y",
        np.allclose(rx[:r], coef) and np.allclose(ry[:r], coef) and np.allclose(rx[r:], 0) and np.allclose(ry[r:], 0))
    rec = sum(s[k] * np.kron(Uu[:, k], Vh[k, :]) for k in range(r))
    chk(f"{dX}x{dY}: la descomposicion sum sqrt(p) |x>|y> reconstruye psi", np.allclose(rec, psi))
    # z_a = (<x_a| (x) I) psi ortogonales con ||z||^2 = p_a  si x_a autovectores de rho_X
    w, V = np.linalg.eigh(red_X(psi, dX, dY))
    Z = np.array([V[:, k].conj() @ Psi for k in range(dX)])
    gram = Z.conj() @ Z.T
    chk(f"{dX}x{dY}: z_a ortogonales con <z_a|z_a> = p_a", np.allclose(gram, np.diag(w), atol=1e-10))
# base no ortogonal: z_a = (<w_a| (x) I) psi con <w_a|x_b> = delta
dX, dY = 3, 3
psi = rand_vec(9); Psi = psi.reshape(3, 3)
Xb = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))       # columnas x_b, base no ortogonal
Wd = np.linalg.inv(Xb).conj().T                                      # columnas w_a: <w_a|x_b> = delta
Zn = [(Wd[:, a].conj() @ Psi) for a in range(3)]
rec = sum(np.kron(Xb[:, a], Zn[a]) for a in range(3))
chk("base no ortonormal: z_a = (<w_a| (x) I) psi con <w_a|x_b> = delta reconstruye psi", np.allclose(rec, psi))
# unicidad de coeficientes: otra eleccion de x_a (fase) no cambia nada; las y quedan determinadas
chk("coeficientes de Schmidt unicos (misma lista con otra SVD)", np.allclose(np.linalg.svd(Psi, compute_uv=False) ** 2, np.sort(np.linalg.eigvalsh(red_X(psi, 3, 3)))[::-1]))

print("== 4. Equivalencia unitaria de purificaciones ==")
for (dX, dY, rk) in [(2, 2, 2), (3, 3, 2), (2, 4, 2), (3, 5, 3), (4, 4, 1)]:
    rho = rand_state(dX, rk)
    w, V = np.linalg.eigh(rho)
    idx = [k for k in range(dX) if w[k] > 1e-12]
    def purif(Gm):
        return sum(np.sqrt(w[k]) * np.kron(V[:, k], Gm[:, j]) for j, k in enumerate(idx))
    G1 = np.linalg.qr(rng.normal(size=(dY, rk)) + 1j * rng.normal(size=(dY, rk)))[0]
    G2 = np.linalg.qr(rng.normal(size=(dY, rk)) + 1j * rng.normal(size=(dY, rk)))[0]
    p1, p2 = purif(G1), purif(G2)
    U = purif_unitary(p1, p2, dX, dY)
    chk(f"dX={dX}, dY={dY}, rango {rk}: existe U en Y con (I (x) U)|psi> = |phi>",
        np.allclose(U.conj().T @ U, np.eye(dY)) and np.allclose(np.kron(np.eye(dX), U) @ p1, p2))

print("== 5. Superdense coding ==")
bell = {"phi+": np.array([1, 0, 0, 1]) / np.sqrt(2), "phi-": np.array([1, 0, 0, -1]) / np.sqrt(2),
        "psi+": np.array([0, 1, 1, 0]) / np.sqrt(2), "psi-": np.array([0, 1, -1, 0]) / np.sqrt(2)}
chk("la reducida de B es I/2 en los cuatro Bell", all(np.allclose(ptrace(proj(b), [2, 2], [1]), np.eye(2) / 2) for b in bell.values()))
Us = {k: purif_unitary(bell["phi+"], b, 2, 2) for k, b in bell.items()}   # (I (x) U) actua sobre el 2.o qubit; simetrico
# por simetria de Bell, tambien se logra actuando sobre el primero: usar sistemas intercambiados
sw = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
ok = True
for k, b in bell.items():
    Ua = purif_unitary(sw @ bell["phi+"], sw @ b, 2, 2)   # ahora el "Y" es el qubit A
    ok &= np.allclose(np.kron(Ua, np.eye(2)) @ bell["phi+"], b) and np.allclose(Ua.conj().T @ Ua, np.eye(2))
chk("para cada Bell existe una unitaria sobre A sola que lleva |phi+> a ese Bell", ok)
paulis = [np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[1, 0], [0, -1]]), np.array([[0, 1], [-1, 0]])]
st = [np.kron(P, np.eye(2)) @ bell["phi+"] for P in paulis]
chk("los cuatro Bell son ortonormales (I, X, Z, XZ sobre A)", np.allclose(np.array(st).conj() @ np.array(st).T, np.eye(4)))
d = 3
phid = np.eye(d).reshape(-1) / np.sqrt(d)
Ws = [np.kron(np.linalg.matrix_power(np.diag(np.exp(2j * np.pi * np.arange(d) / d)), a) @ np.roll(np.eye(d), b, axis=0), np.eye(d)) @ phid
      for a in range(d) for b in range(d)]
Gm = np.array(Ws).conj() @ np.array(Ws).T
chk("d=3: los d^2 estados (Weyl (x) I)|Phi> son una base ortonormal de purificaciones de I/3",
    np.allclose(Gm, np.eye(9)) and all(np.allclose(ptrace(proj(w_), [3, 3], [1]), np.eye(3) / 3) for w_ in Ws))

print("== 6. Bit commitment (argumento de la pagina) ==")
dA, dB = 3, 4
rhoB = rand_state(dB, 3)
w, V = np.linalg.eigh(rhoB)
idx = [k for k in range(dB) if w[k] > 1e-12]
def pur(Gm):  # estado en B (x) A para igualar el formato (X=B, Y=A)
    return sum(np.sqrt(w[k]) * np.kron(V[:, k], Gm[:, j]) for j, k in enumerate(idx))
GA0 = np.linalg.qr(rng.normal(size=(dA, 3)) + 1j * rng.normal(size=(dA, 3)))[0]
GA1 = np.linalg.qr(rng.normal(size=(dA, 3)) + 1j * rng.normal(size=(dA, 3)))[0]
psi0, psi1 = pur(GA0), pur(GA1)
chk("dos estados puros con la misma reducida de Bob (rho_B0 = rho_B1: protocolo perfectamente ocultador)",
    np.allclose(red_X(psi0, dB, dA), red_X(psi1, dB, dA)))
U = purif_unitary(psi0, psi1, dB, dA)
chk("Alice cambia 0 -> 1 con una unitaria sobre A (no vinculante); U^dagger revierte",
    np.allclose(np.kron(np.eye(dB), U) @ psi0, psi1) and np.allclose(np.kron(np.eye(dB), U.conj().T) @ psi1, psi0))
# prueba de que si las reducidas difieren, ninguna unitaria sobre A sirve (conserva la reducida de B)
psi2 = rand_vec(dB * dA)
chk("si rho_B0 != rho_B1 ninguna unitaria sobre A transforma psi0 en psi1 (la reducida de Bob se conserva)",
    not np.allclose(red_X(psi0, dB, dA), red_X(psi2, dB, dA)) and
    all(np.allclose(red_X(np.kron(np.eye(dB), rand_unitary(dA)) @ psi0, dB, dA), red_X(psi0, dB, dA)) for _ in range(5)))

print("== 7. Teorema de Hughston-Jozsa-Wootters ==")
dX, dY = 2, 2
phi = rand_vec(dX * dY)
rho = red_X(phi, dX, dY)
for N in (3, 5, 8):
    # descomposicion convexa arbitraria de rho en N estados puros: sqrt(p_a)|psi_a> = sum_k V_{a k} sqrt(rho)_k , V isometria N x n
    S = sqrtm_psd(rho)
    Vi = np.linalg.qr(rng.normal(size=(N, dX)) + 1j * rng.normal(size=(N, dX)))[0]   # N x dX con columnas ortonormales
    vecs = [(Vi[a, :] @ S) for a in range(N)]            # fila a: vector sqrt(p_a) psi_a (como combinacion)  -- ver comprobacion
    # se necesita sum_a |v_a><v_a| = rho : comprobar y normalizar
    M = sum(np.outer(v.conj(), v) for v in vecs)
    # |v_a>: vector columna con componentes conj? usar directamente: v_a = S^T Vi[a,:]^T no; probar ambas
    cand = [sum(proj(S @ Vi[a, :].conj()) for a in range(N)), sum(proj(S @ Vi[a, :]) for a in range(N))]
    vsel = [S @ Vi[a, :].conj() for a in range(N)] if np.allclose(cand[0], rho) else [S @ Vi[a, :] for a in range(N)]
    chk(f"N={N}: descomposicion de rho en {N} vectores sin normalizar con sum |v><v| = rho", np.allclose(sum(proj(v) for v in vsel), rho))
    pa = np.array([np.linalg.norm(v) ** 2 for v in vsel])
    psis = [v / np.linalg.norm(v) for v in vsel]
    gamma0 = np.kron(phi, np.eye(N)[0])                       # (X,Y) con Z = |0>: orden X,Y,Z  -> X (x) (Y (x) Z)
    gamma0 = np.kron(phi.reshape(dX, dY), np.eye(N)[0]).reshape(-1) if False else np.kron(phi, np.eye(N)[0])
    gamma1 = sum(np.sqrt(pa[a]) * np.kron(np.kron(psis[a], np.eye(dY)[0]), np.eye(N)[a]) for a in range(N))
    # el segundo vector: X, Y=|0>, Z=|a>. Hay que ordenar como X (x) (Y Z)
    g0 = np.kron(phi.reshape(dX, dY).reshape(dX, dY), np.eye(N)[0]).reshape(dX, dY * N)       # X x (Y Z) con Z=|0>
    g0 = np.einsum("xy,z->xyz", phi.reshape(dX, dY), np.eye(N)[0]).reshape(dX, dY * N)
    g1 = sum(np.sqrt(pa[a]) * np.einsum("x,y,z->xyz", psis[a], np.eye(dY)[0], np.eye(N)[a]) for a in range(N)).reshape(dX, dY * N)
    chk(f"N={N}: gamma0 y gamma1 purifican el mismo rho", np.allclose(ptrace(proj(g0.reshape(-1)), [dX, dY * N], [0]), rho)
        and np.allclose(ptrace(proj(g1.reshape(-1)), [dX, dY * N], [0]), rho))
    Uyz = purif_unitary(g0.reshape(-1), g1.reshape(-1), dX, dY * N)
    chk(f"N={N}: U en (Y,Z) con (I (x) U)|gamma0> = |gamma1>", np.allclose(np.kron(np.eye(dX), Uyz) @ g0.reshape(-1), g1.reshape(-1)))
    # P_a = (I (x) <0|) U^dag (I (x) |a><a|) U (I (x) |0>)  actuando en Y
    e0 = np.zeros((dY * N, dY));
    for j in range(dY):
        e0[j * N + 0, j] = 1          # |j>_Y (x) |0>_Z  con orden Y (x) Z
    Pa = []
    for a in range(N):
        Za = np.kron(np.eye(dY), np.diag(np.eye(N)[a]))
        Pa.append(e0.conj().T @ Uyz.conj().T @ Za @ Uyz @ e0)
    chk(f"N={N}: P_a PSD y suman I", all(psd(P) for P in Pa) and np.allclose(sum(Pa), np.eye(dY)))
    # probabilidades y estados condicionados al medir Y con P_a en phi
    pr = [np.trace(np.kron(np.eye(dX), P) @ proj(phi)).real for P in Pa]
    chk(f"N={N}: probabilidades de los resultados = p_a", np.allclose(pr, pa))
    cond = [ptrace(np.kron(np.eye(dX), P) @ proj(phi), [dX, dY], [0]) / pr[a] for a, P in enumerate(Pa)]
    chk(f"N={N}: estado de X condicionado al resultado a = |psi_a><psi_a|", all(np.allclose(cond[a], proj(psis[a])) for a in range(N)))
print("   (N = 8 > dim X, dim Y = 2 se probo arriba)")

print("== 8. Fidelidad ==")
r, s = rand_state(3), rand_state(3)
chk("F(rho,sigma) = Tr sqrt(sqrt(rho) sigma sqrt(rho)) = ||sqrt(rho) sqrt(sigma)||_1", np.isclose(Ffull(r, s), F(r, s)))
chk("simetrica F(rho,sigma) = F(sigma,rho)", np.isclose(F(r, s), F(s, r)))
M = sqrtm_psd(r) @ sqrtm_psd(s)
Uo, so, Vo = np.linalg.svd(M)
Wopt = (Uo @ Vo).conj().T
chk("||M||_1 = max_U |Tr(M U)|: el maximo se alcanza con la polar (U = (u v)^dag)", np.isclose(abs(np.trace(M @ Wopt)), tnorm(M)))
chk("... y 5000 unitarias aleatorias no lo superan", max(abs(np.trace(M @ rand_unitary(3))) for _ in range(5000)) <= tnorm(M) + 1e-9)
ph_ = rand_vec(3)
chk("F(|phi><phi|, sigma) = sqrt(<phi|sigma|phi>)", np.isclose(F(proj(ph_), s), np.sqrt((ph_.conj() @ s @ ph_).real)))
ps_ = rand_vec(3)
chk("F(|phi><phi|, |psi><psi|) = |<phi|psi>|", np.isclose(F(proj(ph_), proj(ps_)), abs(ph_.conj() @ ps_)))
ok = True
for _ in range(200):
    a, b = rand_state(3, rng.integers(1, 4)), rand_state(3, rng.integers(1, 4))
    f = F(a, b)
    ok &= -1e-9 <= f <= 1 + 1e-9
chk("0 <= F <= 1 en 200 pares aleatorios", ok)
chk("F = 1 si rho = sigma", np.isclose(F(r, r), 1))
o0, o1 = proj([1, 0, 0]), 0.5 * proj([0, 1, 0]) + 0.5 * proj([0, 0, 1])
chk("F = 0 con imagenes ortogonales", np.isclose(F(o0, o1), 0))
a2, b2 = rand_state(2), rand_state(2)
a3, b3 = rand_state(2), rand_state(3)
chk("multiplicativa: F(a (x) b, c (x) d) = F(a,c) F(b,d)",
    np.isclose(F(np.kron(a2, a3), np.kron(b2, b3[:2, :2] / np.trace(b3[:2, :2]).real)), F(a2, b2) * F(a3, b3[:2, :2] / np.trace(b3[:2, :2]).real)))
# monotonia bajo canales: Kraus aleatorios
def rand_channel(n, m, N):
    Ak = [rng.normal(size=(m, n)) + 1j * rng.normal(size=(m, n)) for _ in range(N)]
    S = sum(A.conj().T @ A for A in Ak)
    Sm = np.linalg.inv(sqrtm_psd(S))
    return [A @ Sm for A in Ak]
ok = True
for _ in range(100):
    Ks = rand_channel(3, 2, 4)
    a, b = rand_state(3), rand_state(3)
    ok &= F(a, b) <= F(sum(K @ a @ K.conj().T for K in Ks), sum(K @ b @ K.conj().T for K in Ks)) + 1e-9
chk("F(rho,sigma) <= F(Phi(rho),Phi(sigma)) con 100 canales aleatorios 3->2", ok)
# Fuchs-van de Graaf
ok = True
for _ in range(500):
    a, b = rand_state(3, rng.integers(1, 4)), rand_state(3, rng.integers(1, 4))
    f, t = F(a, b), tnorm(a - b)
    ok &= (1 - t / 2 <= f + 1e-9) and (f <= np.sqrt(1 - t ** 2 / 4) + 1e-9)
chk("Fuchs-van de Graaf 1 - ||.||_1/2 <= F <= sqrt(1 - ||.||_1^2/4) en 500 pares", ok)
# las cotas se alcanzan: la inferior con estados conmutantes (clasicos), la superior con puros
pc, qc = np.diag([0.7, 0.3]), np.diag([0.2, 0.8])
chk("estados clasicos: F = sum sqrt(p q) cumple la cota inferior 1 - ||.||_1/2 (no se alcanza en general)", np.isclose(F(pc, qc), np.sqrt(0.14) + np.sqrt(0.24)) and F(pc, qc) >= 1 - tnorm(pc - qc) / 2 - 1e-12,
    f"{F(pc, qc):.4f} >= {1 - tnorm(pc - qc) / 2:.4f}")
pa_, pb_ = proj(rand_vec(3)), proj(rand_vec(3))
chk("cota superior alcanzada con estados puros: F = sqrt(1 - ||.||_1^2/4)", np.isclose(F(pa_, pb_), np.sqrt(1 - tnorm(pa_ - pb_) ** 2 / 4)))

print("== 9. Lema de la medicion suave ==")
ok = True; okb = True; okc = True
for _ in range(200):
    n = 3
    A = rand_state(n)
    # P0 con valores propios en [0,1], P1 = I - P0
    wv = rng.uniform(0.7, 1, size=n)
    Vv = rand_unitary(n)
    P0 = (Vv * wv) @ Vv.conj().T
    rho = rand_state(n)
    pr0 = np.trace(P0 @ rho).real
    post = sqrtm_psd(P0) @ rho @ sqrtm_psd(P0) / pr0
    okb &= np.trace(sqrtm_psd(P0) @ rho).real >= pr0 - 1e-12
    f2 = F(rho, post) ** 2
    ok &= f2 >= pr0 - 1e-9
    okc &= np.isclose(F(rho, post), np.trace(sqrtm_psd(P0) @ rho).real / np.sqrt(pr0))
chk("Tr(sqrt(P0) rho) >= Tr(P0 rho)", okb)
chk("F(rho, sqrt(P0) rho sqrt(P0)/Tr(P0 rho)) = Tr(sqrt(P0) rho)/sqrt(Tr(P0 rho)) (exacto)", okc)
chk("F^2 >= Tr(P0 rho) > 1 - eps en 200 casos aleatorios", ok)

print("== 10. Teorema de Uhlmann ==")
n = 3
for trial in range(3):
    rho, sig = rand_state(n, 3 - trial % 2), rand_state(n)
    p, U_ = np.linalg.eigh(rho)
    q, V_ = np.linalg.eigh(sig)
    phi_ = sum(np.sqrt(max(p[a], 0)) * np.kron(U_[:, a], U_[:, a].conj()) for a in range(n))
    psi_ = sum(np.sqrt(max(q[b], 0)) * np.kron(V_[:, b], V_[:, b].conj()) for b in range(n))
    chk(f"prueba {trial}: phi y psi (con vectores conjugados) purifican rho y sigma",
        np.allclose(red_X(phi_, n, n), rho) and np.allclose(red_X(psi_, n, n), sig))
    Uu, Vv = rand_unitary(n), rand_unitary(n)
    inner = (np.kron(np.eye(n), Uu) @ phi_).conj() @ (np.kron(np.eye(n), Vv) @ psi_)
    formula = np.trace(sqrtm_psd(rho) @ sqrtm_psd(sig) @ (Uu.conj().T @ Vv).T)
    chk(f"prueba {trial}: <phi|(I (x) U^dag)(I (x) V)|psi> = Tr(sqrt(rho) sqrt(sigma) (U^dag V)^T)", np.isclose(inner, formula))
    M = sqrtm_psd(rho) @ sqrtm_psd(sig)
    Uo, so, Vo = np.linalg.svd(M)
    Wo = (Uo @ Vo).conj().T                      # maximiza |Tr(M W)|
    Wt = Wo.T                                    # W = (U^dag V)^T  ->  U^dag V = W^T
    Vv2 = Wt                                     # U = I
    best = abs((phi_.conj()) @ (np.kron(np.eye(n), Vv2) @ psi_))
    chk(f"prueba {trial}: la pareja optima alcanza F(rho,sigma) = {F(rho, sig):.5f}", np.isclose(best, F(rho, sig)))
    mx = 0
    for _ in range(3000):
        mx = max(mx, abs(phi_.conj() @ (np.kron(np.eye(n), rand_unitary(n)) @ psi_)))
    chk(f"prueba {trial}: 3000 purificaciones aleatorias no superan F", mx <= F(rho, sig) + 1e-9, f"{mx:.5f}")
# con otras purificaciones aleatorias cualesquiera (dim Y = n) el maximo sigue siendo F
rho, sig = rand_state(3), rand_state(3)
def rand_pur(r_):
    w_, V_ = np.linalg.eigh(r_)
    G_ = rand_unitary(3)
    return sum(np.sqrt(max(w_[k], 0)) * np.kron(V_[:, k], G_[:, k]) for k in range(3))
mx = max(abs(rand_pur(rho).conj() @ rand_pur(sig)) for _ in range(5000))
chk("5000 pares de purificaciones aleatorias cualesquiera: |<phi|psi>| <= F", mx <= F(rho, sig) + 1e-9, f"{mx:.5f} <= {F(rho, sig):.5f}")

print("\nResultado:", "todo OK" if all(ok_all) else f"{ok_all.count(False)} FALLOS", f"({sum(ok_all)}/{len(ok_all)})")
