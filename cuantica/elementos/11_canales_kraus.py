"""Paso 11: canales cuanticos (leccion 'Quantum channels' del curso IBM 'General formulation').

Se verifica con numpy (matrices de densidad exactas):
  1. Kraus: completitud y que las dos representaciones del curso dan el mismo canal (Choi).
  2. Matrices de Choi citadas por el curso: J(dephasing)=diag(1,0,0,1), J(despolarizante)=I/2, etc.
  3. La transposicion es positiva pero no completamente positiva (Choi con autovalor negativo).
  4. Stinespring: ancilla |0>, unitaria, traza -> dephasing, y la variante H-CZ-H.
  5. Equivalencia Choi -> Kraus (2 => 3 del curso): reconstruir Kraus desde J.
  6. Canales PARCIALES del curso y su decaimiento de coherencias.
  7. FUERA del curso (derivacion propia, sin fuente): amortiguamiento de amplitud y T1/T2.
"""
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
k0, k1 = np.diag([1, 0]).astype(complex), np.diag([0, 1]).astype(complex)
E = lambda a, b: np.outer(np.eye(2)[a], np.eye(2)[b]).astype(complex)   # |a><b|


def aplicar(kraus, rho):
    return sum(A @ rho @ A.conj().T for A in kraus)


def completo(kraus):
    return np.allclose(sum(A.conj().T @ A for A in kraus), I2)


def choi(f):
    """J = sum_{a,b} |a><b| (x) f(|a><b|)  (entrada primero, como en el curso)."""
    return sum(np.kron(E(a, b), f(E(a, b))) for a in range(2) for b in range(2))


def rho_aleatoria(seed):
    r = np.random.default_rng(seed)
    M = r.normal(size=(2, 2)) + 1j * r.normal(size=(2, 2))
    R = M @ M.conj().T
    return R / np.trace(R)


# ---------------------------------------------------------------- 1. Kraus del curso
print("== 1. Representaciones de Kraus (curso) ==")
dephase_a = [k0, k1]
dephase_b = [I2 / np.sqrt(2), Z / np.sqrt(2)]
reset = [E(0, 0), E(0, 1)]
depol_a = [E(0, 0) / np.sqrt(2), E(0, 1) / np.sqrt(2), E(1, 0) / np.sqrt(2), E(1, 1) / np.sqrt(2)]
depol_b = [I2 / 2, X / 2, Y / 2, Z / 2]
for nombre, K in [("dephasing {|0><0|,|1><1|}", dephase_a), ("dephasing {I,Z}/sqrt2", dephase_b),
                  ("reset", reset), ("despolarizante (matrices unidad)", depol_a),
                  ("despolarizante (Pauli/2)", depol_b)]:
    print(f"  {nombre:<34} completitud sum A^dagA = I: {completo(K)}")
f = lambda K: (lambda r: aplicar(K, r))
print("  dos Kraus del dephasing = mismo canal (Choi):", np.allclose(choi(f(dephase_a)), choi(f(dephase_b))))
print("  dos Kraus del despolarizante = mismo canal  :", np.allclose(choi(f(depol_a)), choi(f(depol_b))))
rho = rho_aleatoria(1)
print("  despolarizante(rho) = Tr(rho) I/2           :", np.allclose(aplicar(depol_b, rho), np.trace(rho) * I2 / 2))
print("  reset(rho) = Tr(rho)|0><0|                  :", np.allclose(aplicar(reset, rho), np.trace(rho) * E(0, 0)))
print("  dephasing(rho) anula la fuera de diagonal   :", np.allclose(aplicar(dephase_a, rho), np.diag(np.diag(rho))))

# ---------------------------------------------------------------- 2. Choi
print("\n== 2. Matrices de Choi ==")
print("  J(dephasing) = diag(1,0,0,1):", np.allclose(choi(f(dephase_a)), np.diag([1, 0, 0, 1])))
print("  J(despolarizante) = I4/2    :", np.allclose(choi(f(depol_a)), np.eye(4) / 2))
J_id = choi(lambda r: r)
print("  J(Id): unos solo en (1,1),(1,4),(4,1),(4,4):", np.allclose(J_id, np.array(
    [[1, 0, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [1, 0, 0, 1]])), "| no es la identidad")
Jr = choi(f(reset))
print("  J(reset): 1 en (1,1) y (3,3)  :", np.allclose(np.diag(Jr), [1, 0, 1, 0]) and np.allclose(Jr, np.diag(np.diag(Jr))))
print("  rango de Choi = numero minimo de Kraus: dephasing", np.linalg.matrix_rank(choi(f(dephase_a))),
      "| despolarizante", np.linalg.matrix_rank(choi(f(depol_a))), "(el curso: al menos 4)")

# ---------------------------------------------------------------- 3. Transposicion
print("\n== 3. La transposicion: positiva pero no completamente positiva ==")
Jt = choi(lambda r: r.T)
print("  autovalores de J(transpuesta):", np.round(np.linalg.eigvalsh(Jt), 3), "-> hay uno negativo: no es CP")
print("  transpuesta de una rho es una rho valida (autovalores >= 0):", bool(np.all(np.linalg.eigvalsh(rho.T) > -1e-12)))
bell = np.zeros(4, dtype=complex)
bell[[0, 3]] = 1 / np.sqrt(2)
# transponer el segundo qubit del par de Bell: aplicar (Id (x) T)
R = np.outer(bell, bell.conj()).reshape(2, 2, 2, 2)           # [a,b,a',b'] con a primero
Rt = R.transpose(0, 3, 2, 1).reshape(4, 4)                     # transponer el 2.o qubit
print("  (Id (x) T) sobre un par de Bell: autovalores", np.round(np.linalg.eigvalsh(Rt), 3), "-> deja de ser un estado")

# ---------------------------------------------------------------- 4. Stinespring
print("\n== 4. Stinespring: ancilla |0>, unitaria, traza ==")
P0 = E(0, 0)
cnot = np.kron(P0, I2) + np.kron(E(1, 1), X)         # control = X (entrada, 1.o), objetivo = ancilla (2.o)


def traza_ancilla(M):     # M sobre (entrada (x) ancilla); se traza la ancilla
    return np.einsum("abcb->ac", M.reshape(2, 2, 2, 2))


rho_ent = np.kron(rho, P0)
sal = traza_ancilla(cnot @ rho_ent @ cnot.conj().T)
print("  CNOT(entrada->ancilla) y trazar ancilla = dephasing:", np.allclose(sal, aplicar(dephase_a, rho)))
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
cz = np.kron(I2, E(0, 0)) + np.kron(Z, E(1, 1))        # ancilla (2.o) como control, Z sobre la entrada
U = np.kron(I2, H) @ cz @ np.kron(I2, H)
sal2 = traza_ancilla(U @ rho_ent @ U.conj().T)
print("  H-CZ-H sobre la ancilla = 1/2 rho + 1/2 Z rho Z    :", np.allclose(sal2, 0.5 * rho + 0.5 * Z @ rho @ Z))
print("  ...y ese canal coincide con el dephasing completo  :", np.allclose(sal2, aplicar(dephase_a, rho)))
SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=complex)
sal3 = traza_ancilla(SWAP @ rho_ent @ SWAP.conj().T)         # tras el SWAP la entrada original queda en la ancilla
print("  SWAP con ancilla |0>, trazar la entrada = reset    :", np.allclose(sal3, aplicar(reset, rho)))

# ---------------------------------------------------------------- 5. Choi -> Kraus
print("\n== 5. Equivalencia Choi -> Kraus (2 => 3 del curso) ==")
J = choi(f(depol_b))
w, V = np.linalg.eigh(J)
kraus_rec = []
for lam, v in zip(w, V.T):
    if lam > 1e-12:
        psi = np.sqrt(lam) * v                           # vec(|psi_k>) con indices [a, y]
        A = psi.reshape(2, 2).T                          # A_k = sum_a |phi_{k,a}><a|
        kraus_rec.append(A)
print("  operadores reconstruidos:", len(kraus_rec), "| completitud:", completo(kraus_rec))
print("  reproducen el canal:", all(np.allclose(aplicar(kraus_rec, rho_aleatoria(s)), np.trace(rho_aleatoria(s)) * I2 / 2) for s in range(5)))
print("  condicion 2) del curso: J >= 0:", bool(np.all(w > -1e-12)), "| Tr_Y J = I:",
      np.allclose(np.einsum("abcb->ac", J.reshape(2, 2, 2, 2)), I2))

# ---------------------------------------------------------------- 6. Canales parciales
print("\n== 6. Canales parciales del curso ==")
eps = 0.3
dephase_full = lambda r: aplicar(dephase_a, r)
parcial_d = lambda r: (1 - eps) * r + eps * dephase_full(r)
parcial_o = lambda r: (1 - eps) * r + eps * np.trace(r) * I2 / 2
out = parcial_d(rho)
print(f"  dephasing parcial (eps={eps}): coherencia x {abs(out[0, 1] / rho[0, 1]):.3f} (esperado 1-eps = {1 - eps}); diagonal intacta: {np.allclose(np.diag(out), np.diag(rho))}")
print("  despolarizante parcial: la parte traceless se reduce a (1-eps):",
      np.allclose(parcial_o(rho) - I2 / 2, (1 - eps) * (rho - I2 / 2)))
# el curso no da Kraus de los parciales: son mixed-unitary -> se pueden dar
K_par = [np.sqrt(1 - eps / 2) * I2, np.sqrt(eps / 2) * Z]
print("  (derivado aqui) Kraus {sqrt(1-eps/2) I, sqrt(eps/2) Z} reproduce el dephasing parcial:",
      completo(K_par) and np.allclose(aplicar(K_par, rho), parcial_d(rho)))

# ---------------------------------------------------------------- 7. Fuera del curso
print("\n== 7. FUERA del curso (derivacion propia, SIN fuente): amortiguamiento de amplitud ==")
g = 0.2
Ad0 = np.array([[1, 0], [0, np.sqrt(1 - g)]], dtype=complex)
Ad1 = np.array([[0, np.sqrt(g)], [0, 0]], dtype=complex)
AD = [Ad0, Ad1]
print("  completitud:", completo(AD))
r1 = E(1, 1)
print("  |1><1| -> poblacion de |1> =", np.round(aplicar(AD, r1)[1, 1].real, 3), "(1-g)")
print("  coherencia -> x sqrt(1-g):", np.isclose(abs(aplicar(AD, rho)[0, 1] / rho[0, 1]), np.sqrt(1 - g)))
# con g = 1 - exp(-t/T1): la poblacion de |1> decae como exp(-t/T1)
T1, t = 100.0, 30.0
gT = 1 - np.exp(-t / T1)
KT = [np.diag([1, np.sqrt(1 - gT)]).astype(complex), np.array([[0, np.sqrt(gT)], [0, 0]], dtype=complex)]
print(f"  g = 1-exp(-t/T1): P(|1>) = {aplicar(KT, r1)[1, 1].real:.4f} vs exp(-t/T1) = {np.exp(-t / T1):.4f}")
print("  (que T1 sea la constante de esta caida es la definicion habitual, pero NINGUNA fuente leida la da;")
print("   la relacion de T2 con T1 y el desfase puro tampoco esta respaldada)")
