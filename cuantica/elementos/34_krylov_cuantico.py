"""Paso 34: Krylov (curso IBM 'Quantum diagonalization algorithms', Leccion 3 'Quantum Krylov methods').

Pagina leida completa (83 281 caracteres, con codigo y salidas de texto; sin imagenes ni video). Se verifica:
  A. Krylov a mano (A 3x3: r=1 -> 4; r=2 -> 3, 5; r=3 -> exacto) y la matriz de prueba 5x5 (la definicion exige SPD; la matriz tiene un autovalor negativo).
  B. El argumento del descenso por gradiente: span{R0..Rk} = span{R0, A R0, ..., A^k R0}.
  C. Tiempos (codigo de la pagina): Krylov frente a numpy en matrices aleatorias, hasta dimension 150.
  D. Cadena de Heisenberg de 10 qubits (JX=1, JY=3, JZ=2), referencia con una excitacion:
       - ¿es |0...0> un autoestado? (supuesto del Hadamard eficiente), energia de |0..0>, gs completo, gs en el sector de paridad impar,
         gs de la restriccion «de una particula» de la pagina (2.3915) y el bloque 10x10 correcto;
       - KQD ideal con evolucion exacta y con Trotter (4 pasos), Hadamard eficiente incluido, d = 1..4, y comparacion con la salida de hardware
         de la pagina (10.0, 5.934, 4.410, 3.921).
  E. Cota de la cola de Chebyshev del Apendice II: ¿es cierto |f(E)| <= 2 (1+delta)^(-d)?
"""
import itertools
import sys
import time
import warnings

import numpy as np
import scipy as sp
import scipy.linalg
from scipy.sparse.linalg import expm_multiply
from qiskit import QuantumCircuit
from qiskit.quantum_info import Pauli, SparsePauliOp, Statevector

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")

# ---------------------------------------------------------------- A
print("== A. Krylov a mano ==")
A = np.array([[4, -1, 0], [-1, 4, -1], [0, -1, 4]], float)
v = np.array([1.0, 0, 0])
basis = [v]
for r in range(2, 4):
    w = A @ basis[-1]
    for b in basis:
        w = w - (b @ w) * b
    basis.append(w / np.linalg.norm(w))
for r in (1, 2, 3):
    B = np.array(basis[:r])
    print(f"  r = {r}: autovalores de A proyectada = {np.round(np.linalg.eigvalsh(B @ A @ B.T), 6)}")
print(f"  exactos de A: {np.round(np.linalg.eigvalsh(A), 6)}")
M = np.array([[4, -1, 0, 1, 0], [-1, 4, -1, 2, 1], [0, -1, 4, 3, 3], [1, 2, 3, 4, 0], [0, 1, 3, 0, 4]], float)
ev = np.linalg.eigvalsh(M)
print(f"  matriz 5x5 de la pagina: simetrica = {np.allclose(M, M.T)}; autovalores {np.round(ev, 4)}; definida positiva = {ev.min() > 0} (la definicion de la pagina pide semidefinida positiva)")
v0 = np.array([0.5, 0.5, 0, 0.5, 0.5]); v0 = v0 / np.linalg.norm(v0)
Q = [v0]
errs = []
for r in range(1, 6):
    if r > 1:
        w = M @ Q[-1]
        for b in Q:
            w = w - (b @ w) * b
        Q.append(w / np.linalg.norm(w))
    Bm = np.array(Q)
    errs.append(np.linalg.eigvalsh(Bm @ M @ Bm.T).min() - ev.min())
print(f"  error del autovalor minimo para r = 1..5: {np.round(errs, 6)}")

# ---------------------------------------------------------------- B
print("\n== B. Descenso por gradiente y espacio de Krylov ==")
rng = np.random.default_rng(34)
N = 8
S0 = rng.normal(size=(N, N))
Spd = S0 @ S0.T + N * np.eye(N)
bvec = rng.normal(size=N)
x = rng.normal(size=N)
R = [bvec - Spd @ x]
for k in range(4):
    alpha = (R[-1] @ R[-1]) / (R[-1] @ Spd @ R[-1])
    x = x + alpha * R[-1]
    R.append(bvec - Spd @ x)
K = [np.linalg.matrix_power(Spd, k) @ R[0] for k in range(5)]
rank_union = np.linalg.matrix_rank(np.array(R + K), tol=1e-8 * np.linalg.norm(K[0]) * 1e3)
print(f"  dim span{{R0..R4}} = {np.linalg.matrix_rank(np.array(R), tol=1e-8 * 1e3)}; dim span{{R0, AR0, ..., A^4 R0}} = {np.linalg.matrix_rank(np.array(K), tol=1e-8 * 1e3 * 1e3)}; dim de la union = {rank_union}")

# ---------------------------------------------------------------- C
print("\n== C. Tiempos: Krylov frente a numpy (codigo de la pagina) ==")


def time_mus():
    return int(time.perf_counter() * 1e6)


def orthog_pair(vknown, vnext):
    vknown = vknown / np.sqrt(vknown.T @ vknown)
    return vnext - (vknown.T @ vnext) * vknown


def orthoset(v, s):
    v = v / np.sqrt(v.T @ v)
    temp = v
    for i in range(len(s)):
        temp = orthog_pair(s[i], temp)
    return temp / np.sqrt(temp.T @ temp)


def krylov_full_build(v0, matrix):
    t0 = time_mus()
    b = v0 / np.sqrt(v0 @ v0.T)
    Am = matrix
    ks = [b]
    Hs = [b.T @ Am @ b]
    eigs = [np.array([b.T @ Am @ b])]
    times = []
    for j in range(len(Am) - 1):
        vec = Am @ ks[j].T
        ortho = orthoset(vec, ks)
        ks.append(ortho)
        ksa = np.array(ks)
        Hs.append(ksa @ Am @ ksa.T)
        eigs.append(np.linalg.eig(Hs[j + 1]).eigenvalues)
        times.append(time_mus() - t0)
    return ks, Hs, eigs, times


np.random.seed(42)
mats = [np.random.rand(m, m) for m in range(1, 201)]
print("   dim | numpy (us) | Krylov hasta |err rel| < 0.05 (us) | dim. del subespacio")
for mm in range(9, 151, 20):
    t0 = time_mus()
    tgt = min(np.linalg.eig(mats[mm]).eigenvalues)
    t_np = time_mus() - t0
    _, _, eg, tt = krylov_full_build(np.ones(len(mats[mm])), mats[mm])
    t_k, dimk = None, None
    for j in range(len(mats[mm]) - 1):
        if abs((min(eg[j]) - tgt) / tgt) < 0.05:
            t_k, dimk = tt[j], j
            break
    print(f"  {mm + 1:4d} | {t_np:10d} | {t_k if t_k is not None else 'no alcanzado':>14} | {dimk}")

# ---------------------------------------------------------------- D
print("\n== D. Cadena de Heisenberg anisotropa de 10 qubits ==")
n = 10
JX, JY, JZ = 1, 3, 2
terms = []
for kind, J in (("Z", JZ), ("X", JX), ("Y", JY)):
    for i in range(n - 1):
        lab = ["I"] * n
        lab[i] = kind
        lab[i + 1] = kind
        terms.append(("".join(lab), J))
H_op = SparsePauliOp.from_list(terms)
Hs_ = H_op.to_matrix(sparse=True).tocsc()
Hd = Hs_.toarray()
w, V = np.linalg.eigh(Hd)
vac = np.zeros(2 ** n); vac[0] = 1
print(f"  <0..0|H|0..0> = {vac @ (Hs_ @ vac):.4f}; || H|0> - E|0> || = {np.linalg.norm(Hs_ @ vac - (vac @ (Hs_ @ vac)) * vac):.4f}  (si fuese 0, |0..0> seria autoestado: no lo es porque JX != JY)")
par = np.array([(-1) ** bin(k).count("1") for k in range(2 ** n)])
pe = np.einsum("ik,i,ik->k", V.conj(), par, V).real
print(f"  energia fundamental de H completo = {w[0]:.6f} (paridad {int(round(pe[0])):+d}); mejor en el sector de paridad impar = {min(w[pe < 0]):.6f}")

# restriccion «de una particula» de la pagina
sp_H = np.zeros((n, n), dtype=complex)
for i in range(n):
    for j in range(i + 1):
        for p, coeff in H_op.to_list():
            p_x = Pauli(p).x
            p_z = Pauli(p).z
            if all(p_x[k] == ((i == k) + (j == k)) % 2 for k in range(n)):
                sgn = ((-1j) ** int(sum(p_z[k] and p_x[k] for k in range(n)))) * ((-1) ** int(p_z[i]))
            else:
                sgn = 0
            sp_H[i, j] += sgn * coeff
for i in range(n):
    for j in range(i + 1, n):
        sp_H[i, j] = np.conj(sp_H[j, i])
print(f"  bloque 10x10 «de una particula» (codigo de la pagina): minimo = {np.linalg.eigvalsh(sp_H)[0]:.6f}; norma espectral = {np.linalg.norm(sp_H, ord=2):.6f}; dt = pi/norma = {np.pi / np.linalg.norm(sp_H, ord=2):.6f} (pagina 0.17453)")
exc_state = lambda q: np.eye(2 ** n)[1 << q]
sec = [1 << q for q in range(n)]
print(f"  bloque 10x10 verdadero de H en los 10 estados de una excitacion: minimo = {np.linalg.eigvalsh(Hd[np.ix_(sec, sec)])[0]:.6f}")
Z_sector = [k for k in range(2 ** n) if bin(k).count("1") % 2 == 1]
print(f"  (el mejor del sector impar completo, {len(Z_sector)} estados, es el de arriba; la pagina compara con 2.391548)")

dt = np.pi / np.linalg.norm(sp_H, ord=2)
ex_site = n // 2 + 1  # = 6 (indice 0..9 del sistema): la pagina usa el qubit 6 en la preparacion y el qubit 5 del sistema en el Hadamard
psi = np.zeros(2 ** n); psi[1 << (ex_site - 1)] = 1  # qubit 5 del sistema, como el Hadamard eficiente


def gen_eig(Hm, Sm, thr=1e-1):
    s_vals, s_vecs = sp.linalg.eigh(Sm)
    good = np.array([vec for val, vec in zip(s_vals, s_vecs.T) if val > thr])
    h_r = good.conj() @ Hm @ good.T
    s_r = good.conj() @ Sm @ good.T
    return sp.linalg.eigh(h_r, s_r)[0][0]


def toeplitz_from_row(row):
    d = len(row)
    T = np.zeros((d, d), dtype=complex)
    for i, j in itertools.product(range(d), repeat=2):
        T[j, i] = row[i - j] if i >= j else np.conj(row[j - i])
    return T


krylov_dim = 4
Ur = [psi.astype(complex)]
for k in range(1, krylov_dim):
    Ur.append(expm_multiply(-1j * Hs_ * dt, Ur[-1]))
S_row = np.array([np.vdot(psi, u) for u in Ur])
H_row = np.array([np.vdot(psi, Hs_ @ u) for u in Ur])
S_ex, H_ex = toeplitz_from_row(S_row), toeplitz_from_row(H_row)
est_ex = [gen_eig(H_ex[:d, :d], S_ex[:d, :d]) for d in range(1, krylov_dim + 1)]
print(f"  KQD ideal con evolucion exacta (dt = {dt:.5f}): E(d=1..4) = {np.round(est_ex, 4)}")
print(f"  S[0,1] ideal = {S_row[1]:.4f} (|S01| = {abs(S_row[1]):.3f}); la pagina (hardware): 0.1493+0.2830i (|S01| = 0.320)")
print(f"  H[0,1] ideal = {H_row[1]:.4f}; la pagina: -3.0204+2.8072i")
# con umbrales distintos
print("  d = 4, otros umbrales: " + ", ".join(f"{t}: {gen_eig(H_ex, S_ex, t):.4f}" for t in (1e-3, 1e-2, 1e-1, 3e-1)))

# Hadamard eficiente simulado (Trotter de 4 pasos), con las observables de la pagina
num_trotter = 4
dt_circ = dt / num_trotter


def evol_ops(tparam):
    ops = []
    for step in range(num_trotter):
        step_ops = []
        for color in ([(i, i + 1) for i in range(0, n - 1, 2)], [(i, i + 1) for i in range(1, n - 1, 2)]):
            for a, b in color:
                step_ops += [("rxx", 2 * JX * tparam, a, b), ("ryy", 2 * JY * tparam, a, b), ("rzz", 2 * JZ * tparam, a, b)]
        ops += step_ops if step % 2 == 0 else step_ops[::-1]
    return ops


def had_state(idx):
    qc = QuantumCircuit(n + 1)
    qc.h(0)
    qc.cx(0, ex_site)  # como la pagina: qubit 6 del registro = qubit 5 del sistema
    for name, ang, a, b in evol_ops(dt_circ * idx):
        getattr(qc, name)(ang, a + 1, b + 1)
    qc.x(0)
    qc.cx(0, ex_site)
    qc.x(0)
    return Statevector(qc)


states = [had_state(i) for i in range(1, krylov_dim)]
def evx(sv, label):
    return sv.expectation_value(Pauli(label)).real


vac_phase_sum = sum(c for p, c in H_op.to_list() if "Z" in p)
prefs = [np.exp(-1j * vac_phase_sum * i * dt) for i in range(1, krylov_dim)]
S_first = np.zeros(krylov_dim, dtype=complex); S_first[0] = 1
H_first = np.zeros(krylov_dim, dtype=complex); H_first[0] = 10
for i, sv in enumerate(states):
    S_first[i + 1] += prefs[i] * (evx(sv, "I" * n + "X") + 1j * evx(sv, "I" * n + "Y"))
    for pauli, coeff in zip(H_op.paulis, H_op.coeffs):
        lab = pauli[::-1].to_label()
        H_first[i + 1] += prefs[i] * coeff * (evx(sv, lab + "X") + 1j * evx(sv, lab + "Y"))
S_h, H_h = toeplitz_from_row(S_first), toeplitz_from_row(H_first)
est_h = [gen_eig(H_h[:d, :d], S_h[:d, :d]) for d in range(1, krylov_dim + 1)]
print(f"  Hadamard eficiente simulado (Trotter {num_trotter}, sin ruido, formulas de la pagina): E(d=1..4) = {np.round(est_h, 4)} (pagina en hardware: 10, 5.934, 4.410, 3.921)")
print(f"  S[0,1] = {S_first[1]:.4f}; H[0,1] = {H_first[1]:.4f}")
print(f"  diferencia entre la fila de S del Hadamard eficiente y la exacta: {np.abs(S_first - S_row).max():.3f}; de H: {np.abs(H_first - H_row).max():.3f}")

# ---------------------------------------------------------------- E
print("\n== E. Cota del Apendice II ==")
print("  beta(a, 1, d) = 1/T_d((1 + a)/(1 - a)), a = 1 - cos(delta*dt); comparacion con 2 (1 + delta)^(-d)")
for delta, dtt in ((0.5, 0.1745), (1.0, 0.1745), (0.1, 0.1745), (1.0, 1.0)):
    a = 1 - np.cos(delta * dtt)
    x0 = (1 + a) / (1 - a)
    row = []
    for d in (2, 5, 10, 20):
        beta = 1 / np.cosh(d * np.arccosh(x0))
        row.append(f"d={d}: beta {beta:.3g} / cota pagina {2 * (1 + delta) ** (-d):.3g}")
    print(f"  delta = {delta}, dt = {dtt}: " + " | ".join(row))

# ---------------------------------------------------------------- F
print("\n== F. Hadamard eficiente frente a evolucion directa (Trotter y exacta) ==")


def case(JX_, JY_, JZ_):
    terms_ = []
    for kind, J in (("Z", JZ_), ("X", JX_), ("Y", JY_)):
        for i in range(n - 1):
            lab = ["I"] * n
            lab[i] = kind
            lab[i + 1] = kind
            terms_.append(("".join(lab), J))
    Hop = SparsePauliOp.from_list(terms_)
    Hsp = Hop.to_matrix(sparse=True).tocsc()
    dt_ = dt  # mismo paso que la pagina
    dtc = dt_ / num_trotter

    def ops_(tp):
        out = []
        for step in range(num_trotter):
            so = []
            for color in ([(i, i + 1) for i in range(0, n - 1, 2)], [(i, i + 1) for i in range(1, n - 1, 2)]):
                for a, b in color:
                    so += [("rxx", 2 * JX_ * tp, a, b), ("ryy", 2 * JY_ * tp, a, b), ("rzz", 2 * JZ_ * tp, a, b)]
            out += so if step % 2 == 0 else so[::-1]
        return out

    # fila «directa» con Trotter, sin ancilla
    rowS_t, rowH_t = [1 + 0j], [complex(np.vdot(psi, Hsp @ psi))]
    for idx in range(1, krylov_dim):
        q = QuantumCircuit(n)
        for name, ang, a, b in ops_(dtc * idx):
            getattr(q, name)(ang, a, b)
        phi = Statevector(psi).evolve(q).data
        rowS_t.append(np.vdot(psi, phi)); rowH_t.append(np.vdot(psi, Hsp @ phi))
    # fila exacta
    u = [psi.astype(complex)]
    for k in range(1, krylov_dim):
        u.append(expm_multiply(-1j * Hsp * dt_, u[-1]))
    rowS_e = [np.vdot(psi, x) for x in u]
    rowH_e = [np.vdot(psi, Hsp @ x) for x in u]
    # fila Hadamard eficiente simulada
    pre = [np.exp(-1j * sum(c for p, c in Hop.to_list() if "Z" in p) * i * dt_) for i in range(1, krylov_dim)]
    rowS_h, rowH_h = [1 + 0j], [complex(np.vdot(psi, Hsp @ psi))]
    for idx in range(1, krylov_dim):
        qc = QuantumCircuit(n + 1)
        qc.h(0); qc.cx(0, ex_site)
        for name, ang, a, b in ops_(dtc * idx):
            getattr(qc, name)(ang, a + 1, b + 1)
        qc.x(0); qc.cx(0, ex_site); qc.x(0)
        sv = Statevector(qc)
        rowS_h.append(pre[idx - 1] * (evx(sv, "I" * n + "X") + 1j * evx(sv, "I" * n + "Y")))
        h = 0j
        for pauli, coeff in zip(Hop.paulis, Hop.coeffs):
            lab = pauli[::-1].to_label()
            h += coeff * (evx(sv, lab + "X") + 1j * evx(sv, lab + "Y"))
        rowH_h.append(pre[idx - 1] * h)
    f = lambda a, b: np.abs(np.array(a) - np.array(b)).max()
    vac = np.zeros(2 ** n); vac[0] = 1
    print(f"  J = ({JX_}, {JY_}, {JZ_}): ||H|0> - E|0>|| = {np.linalg.norm(Hsp @ vac - (vac @ (Hsp @ vac)) * vac):.3f} | "
          f"|Hadamard - directo Trotter|: S {f(rowS_h, rowS_t):.3e}, H {f(rowH_h, rowH_t):.3e} | |Trotter - exacto|: S {f(rowS_t, rowS_e):.3e}, H {f(rowH_t, rowH_e):.3e}")


case(1, 3, 2)
case(2, 2, 2)
