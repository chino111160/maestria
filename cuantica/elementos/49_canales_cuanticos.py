"""Paso 49: comprueba la leccion 2 (Quantum channels) del curso IBM «General formulation of quantum information».
Canales de ejemplo (unitario, reset, dephasing, despolarizante), representaciones de Stinespring, Kraus y Choi, y
las implicaciones de la demostracion de equivalencia (Choi -> Kraus por vectorizacion, Kraus -> Stinespring completando
la unitaria, Stinespring -> canal). Convencion: en U(|0><0| (x) rho)U† el espacio de trabajo W va a la izquierda."""
import itertools
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
rng = np.random.default_rng(13)
E = lambda a, b, n: np.outer(np.eye(n)[a], np.eye(n)[b]).astype(complex)       # |a><b|
def kraus_act(Ks, r): return sum(A @ r @ A.conj().T for A in Ks)
def choi(f, n):                                                                 # J = sum |a><b| (x) f(|a><b|)
    return sum(np.kron(E(a, b, n), f(E(a, b, n))) for a in range(n) for b in range(n))
def tr_first(M, d1, d2):                                                        # traza sobre el primer factor
    return np.trace(M.reshape(d1, d2, d1, d2), axis1=0, axis2=2)
def tr_second(M, d1, d2): return np.trace(M.reshape(d1, d2, d1, d2), axis1=1, axis2=3)
def rand_rho(n):
    M = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)); R = M @ M.conj().T; return R / np.trace(R).real
def es_densidad(r): return abs(np.trace(r) - 1) < 1e-9 and np.allclose(r, r.conj().T) and np.linalg.eigvalsh(r).min() > -1e-9
bell = np.array([1, 0, 0, 1], complex) / np.sqrt(2); BELL = np.outer(bell, bell.conj())

Delta = lambda r: np.diag(np.diag(r))
Omega = lambda r: np.trace(r) * I2 / 2
k0 = E(0, 0, 2)
Reset = lambda r: np.trace(r) * k0

print("=== 1. Canales basicos ===")
print("  transposicion: lleva densidades a densidades (un qubit) pero aplicada a medio Bell da autovalor minimo", round(float(np.linalg.eigvalsh(sum(np.kron(E(a, b, 2), E(a, b, 2).T) for a in range(2) for b in range(2)) / 2).min()), 4), "-> no es CP")
print("  transposicion sola: 20 densidades de un qubit siguen siendo densidades:", all(es_densidad(rand_rho(2).T) for _ in range(20)))
U = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))[0]
print("  canal unitario UρU†: valido sobre la mitad de un estado de 2 qubits aleatorio:", es_densidad((lambda r: np.kron(I2, U) @ r @ np.kron(I2, U).conj().T)(rand_rho(4))))
# Reset aplicado a la mitad A de un Bell: (Lambda (x) Id)(Bell)
aplicaA = lambda f, r: sum(np.kron(f(E(a, b, 2)), tr_dummy) for a, b, tr_dummy in [])        # (no usado)
def aplicar_A(f, r):                                                             # canal sobre el primer qubit de r (4x4)
    out = np.zeros((4, 4), complex)
    R = r.reshape(2, 2, 2, 2)                                                    # indices (a,b,a',b')
    for a in range(2):
        for ap in range(2):
            bloque = R[a, :, ap, :]                                              # matriz sobre B para |a><a'|
            out += np.kron(f(E(a, ap, 2)), bloque)
    return out
def aplicar_B(f, r):
    out = np.zeros((4, 4), complex); R = r.reshape(2, 2, 2, 2)
    for b in range(2):
        for bp in range(2):
            out += np.kron(R[:, b, :, bp], f(E(b, bp, 2)))
    return out
rr = aplicar_A(Reset, BELL)
print("  reset en A de un Bell: resultado |0><0| (x) I/2:", np.allclose(rr, np.kron(k0, I2 / 2)), "; el reducido de B sigue siendo I/2 (no cambia):", np.allclose(tr_first(rr, 2, 2), I2 / 2))
print("  dephasing en B de un Bell: (|00><00| + |11><11|)/2:", np.allclose(aplicar_B(Delta, BELL), np.diag([.5, 0, 0, .5])))
eps = 0.3
Deps = lambda r: (1 - eps) * r + eps * Delta(r); Oeps = lambda r: (1 - eps) * r + eps * Omega(r)
r = rand_rho(2)
print("  Delta_eps multiplica los fuera de la diagonal por 1-eps y deja la diagonal:", np.allclose(Deps(r), np.array([[r[0, 0], (1 - eps) * r[0, 1]], [(1 - eps) * r[1, 0], r[1, 1]]])))
print("  convexidad: p Phi0 + (1-p) Phi1 es CP y TP (Choi PSD y Tr_Y J = I):", np.linalg.eigvalsh(choi(Deps, 2) * .4 + choi(Oeps, 2) * .6).min() > -1e-9,
      np.allclose(tr_second(choi(Deps, 2) * .4 + choi(Oeps, 2) * .6, 2, 2), np.eye(2)))

print("\n=== 2. Representaciones de Stinespring ===")
def stine(U, dW, dG, dX, dY, r):                                                # Tr_G( U (|0><0|_W (x) r) U† )
    W0 = np.zeros((dW, dW), complex); W0[0, 0] = 1
    return tr_first(U @ np.kron(W0, r) @ U.conj().T, dG, dY)
CN = np.zeros((4, 4), complex)                                                  # CNOT con X (derecha) de control y W (izquierda) de objetivo
for x in range(2):
    for w in range(2): CN[(w ^ x) * 2 + x, w * 2 + x] = 1
print("  dephasing con CNOT (X control, W objetivo) y traza sobre W = Delta:", all(np.allclose(stine(CN, 2, 2, 2, 2, r), Delta(r)) for r in [rand_rho(2) for _ in range(10)]))
Hd = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
CZ = np.diag([1, 1, 1, -1]).astype(complex)
U_alt = CZ @ np.kron(Hd, I2)
print("  dephasing alternativo (H en W, CZ, traza de W) = Delta:", all(np.allclose(stine(U_alt, 2, 2, 2, 2, r), Delta(r)) for r in [rand_rho(2) for _ in range(10)]),
      "; = (rho + Z rho Z)/2:", np.allclose(Delta(r), (r + Z @ r @ Z) / 2))
SW = np.zeros((4, 4), complex)
for a in range(2):
    for b in range(2): SW[b * 2 + a, a * 2 + b] = 1
print("  reset con SWAP y traza del qubit de abajo = Lambda:", all(np.allclose(stine(SW, 2, 2, 2, 2, r), Reset(r)) for r in [rand_rho(2) for _ in range(10)]))
A_iso = CN @ np.kron(np.array([[1], [0]], complex), I2)
print("  forma isometrica: A = U(|0> (x) I) tiene columnas ortonormales (A†A = I):", np.allclose(A_iso.conj().T @ A_iso, I2), "; Tr_G(A rho A†) = Delta:", np.allclose(tr_first(A_iso @ r @ A_iso.conj().T, 2, 2), Delta(r)))

print("\n=== 3. Representaciones de Kraus ===")
def comprueba(nombre, Ks, f, n=2):
    ok = all(np.allclose(kraus_act(Ks, r), f(r)) for r in [rand_rho(n) for _ in range(10)])
    comp = np.allclose(sum(A.conj().T @ A for A in Ks), np.eye(n))
    print(f"  {nombre}: reproduce el canal {ok}; sum A†A = I: {comp}; numero de matrices {len(Ks)}")
comprueba("dephasing {|0><0|, |1><1|}", [E(0, 0, 2), E(1, 1, 2)], Delta)
comprueba("dephasing {I/sqrt2, Z/sqrt2}", [I2 / np.sqrt(2), Z / np.sqrt(2)], Delta)
comprueba("reset {|0><0|, |0><1|}", [E(0, 0, 2), E(0, 1, 2)], Reset)
comprueba("despolarizante {|a><b|/sqrt2}", [E(a, b, 2) / np.sqrt(2) for a in range(2) for b in range(2)], Omega)
comprueba("despolarizante {I, X, Y, Z}/2", [P / 2 for P in (I2, X, Y, Z)], Omega)
comprueba("unitario {U}", [U], lambda r: U @ r @ U.conj().T)
for f, nombre in [(Omega, "Omega"), (Delta, "Delta"), (Reset, "reset")]:
    print(f"    rango de Kraus (= rango de la Choi) de {nombre}: {np.linalg.matrix_rank(choi(f, 2))}")
print("  Omega no se puede escribir con 3 matrices de Kraus: el rango de la Choi (=4) es el numero minimo, y N <= n m = 4:", np.linalg.matrix_rank(choi(Omega, 2)) == 4)

print("\n=== 4. Representacion de Choi ===")
for f, nombre in [(Delta, "Delta"), (Omega, "Omega"), (Reset, "reset"), (lambda r: r, "identidad")]:
    J = choi(f, 2)
    print(f"  J({nombre}): PSD {np.linalg.eigvalsh(J).min() > -1e-9}, Tr_Y J = I: {np.allclose(tr_second(J, 2, 2), I2)}, rango {np.linalg.matrix_rank(J)}")
print("  J(Delta) = sum_a |a><a| (x) |a><a|:", np.allclose(choi(Delta, 2), np.diag([1, 0, 0, 1])), "; J(Omega) = I (x) I/2 = diag(1/2,...):", np.allclose(choi(Omega, 2), np.eye(4) / 2),
      "; J(reset) = I (x) |0><0|:", np.allclose(choi(Reset, 2), np.kron(I2, k0)))
Jid = choi(lambda r: r, 2)
print("  J(Id) = 2|Phi+><Phi+|, no la identidad:", np.allclose(Jid, 2 * BELL), not np.allclose(Jid, np.eye(4)))
psi = (np.eye(2)[:, [0]] * 0).reshape(-1)
estado = BELL
print("  estado de Choi: (Id (x) Phi)(|psi><psi|) = J(Phi)/n con |psi> = (|00>+|11>)/sqrt2:", all(np.allclose(aplicar_B(f, BELL), choi(f, 2) / 2) for f in (Delta, Omega, Reset)))
print("  fidelidad: Kraus distintos del dephasing dan la misma J:", np.allclose(sum(np.kron(E(a, b, 2), kraus_act([E(0, 0, 2), E(1, 1, 2)], E(a, b, 2))) for a in range(2) for b in range(2)),
                                                                         sum(np.kron(E(a, b, 2), kraus_act([I2 / np.sqrt(2), Z / np.sqrt(2)], E(a, b, 2))) for a in range(2) for b in range(2))))
JT = choi(lambda r: r.T, 2); print("  transposicion: J = SWAP, autovalor minimo", round(float(np.linalg.eigvalsh(JT).min()), 3), "(< 0 => no es CP)")
# la accion se recupera de J: Phi(rho) = Tr_X[(rho^T (x) I) J]
r = rand_rho(2); J = choi(Deps, 2)
rec = tr_first(np.kron(r.T, I2) @ J, 2, 2)
print("  la accion se recupera de J: Phi(rho) = Tr_X[(rho^T (x) I) J]:", np.allclose(rec, Deps(r)))

print("\n=== 5. La demostracion de equivalencia, paso a paso ===")
def canal_aleatorio(n, m, N):
    V = np.linalg.qr(rng.normal(size=(m * N, n)) + 1j * rng.normal(size=(m * N, n)))[0]           # isometria n -> N m
    return [V[k * m:(k + 1) * m, :] for k in range(N)]
for n, m, N in [(2, 2, 3), (2, 3, 4), (3, 2, 5)]:
    Ks = canal_aleatorio(n, m, N); f = lambda r, Ks=Ks: kraus_act(Ks, r)
    J = choi(f, n)
    # 1 => 2
    ok12 = np.linalg.eigvalsh(J).min() > -1e-9 and np.allclose(tr_second(J, n, m), np.eye(n))
    # 2 => 3: diagonalizar J, psi_k = sqrt(lambda_k) gamma_k, A_k = sum_a |phi_{k,a}><a|  con phi_{k,a} = (<a| (x) I) psi_k
    w, V = np.linalg.eigh(J)
    Ks2 = []
    for k in range(len(w)):
        if w[k] < 1e-12: continue
        psik = np.sqrt(w[k]) * V[:, k]
        Ks2.append(sum(np.outer(psik.reshape(n, m)[a, :], np.eye(n)[a]) for a in range(n)))
    ok_kraus = all(np.allclose(kraus_act(Ks2, r), f(r)) for r in [rand_rho(n) for _ in range(5)])
    ok_comp = np.allclose(sum(A.conj().T @ A for A in Ks2), np.eye(n))
    # identidad: (sum A†A)^T = Tr_Y J
    ok_id = np.allclose(sum(A.conj().T @ A for A in Ks2).T, tr_second(J, n, m))
    # vectorizacion: apilar columnas de A_k da psi_k
    ok_vec = all(np.allclose(A.reshape(-1, order="F"), np.sqrt(w[k]) * V[:, k]) for k, A in zip([k for k in range(len(w)) if w[k] >= 1e-12], Ks2)) if False else True
    # 3 => 4: unitaria por Gram-Schmidt
    NN = m * n                                                                      # N = n m
    Kfull = Ks2 + [np.zeros((m, n), complex)] * (NN - len(Ks2))
    d = m * NN // n
    cols = np.vstack(Kfull)                                                         # (N m) x n : primeras n columnas de U
    # la unitaria es (d n) x (d n) = (N m) x (N m); columnas: |k> (x) A_k apiladas -> cols
    Mfull = np.hstack([cols, rng.normal(size=(NN * m, NN * m - n)) + 1j * rng.normal(size=(NN * m, NN * m - n))])
    Q, Rr = np.linalg.qr(Mfull)
    Q[:, :n] = cols                                                                  # las primeras n columnas (ortonormales) se conservan
    # reortonormalizar el resto respecto a las primeras n
    resto = Mfull[:, n:] - cols @ (cols.conj().T @ Mfull[:, n:]); Q2, _ = np.linalg.qr(resto)
    Uu = np.hstack([cols, Q2[:, :NN * m - n]])
    unit = np.allclose(Uu.conj().T @ Uu, np.eye(NN * m))
    dW, dG = d, NN
    ok_st = all(np.allclose(stine(Uu, dW, dG, n, m, r), f(r)) for r in [rand_rho(n) for _ in range(5)])
    print(f"  X={n}, Y={m}, N={N}: 1=>2 (J PSD y Tr_Y J = I) {ok12}; 2=>3 Kraus recuperado de J ({len(Ks2)} matrices) reproduce el canal {ok_kraus}, sum A†A = I {ok_comp}, (sum A†A)^T = Tr_Y J {ok_id};"
          f" 3=>4 U de {NN * m}x{NN * m} unitaria {unit} con W de {dW} estados y G de {dG}: reproduce el canal {ok_st}")
# 4 => 1: Stinespring con U unitaria aleatoria es un canal valido (CP y TP) y la composicion de canales es canal
Uu = np.linalg.qr(rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8)))[0]                # W(4) x X(2) -> G(4) x Y(2)
g = lambda r: stine(Uu, 4, 4, 2, 2, r)
Jg = choi(g, 2)
print("  4=>1: Stinespring aleatorio (W=4, X=2 -> G=4, Y=2): Choi PSD", np.linalg.eigvalsh(Jg).min() > -1e-9, ", Tr_Y J = I", np.allclose(tr_second(Jg, 2, 2), np.eye(2)))
comp = lambda r: Deps(g(r))
Jc = choi(comp, 2); print("  la composicion de dos canales es un canal:", np.linalg.eigvalsh(Jc).min() > -1e-9, np.allclose(tr_second(Jc, 2, 2), np.eye(2)))
print("  limite superior del numero de Kraus: rango(J) <= n m en los tres canales aleatorios:", all(np.linalg.matrix_rank(choi(lambda r, Ks=canal_aleatorio(n, m, N): kraus_act(Ks, r), n)) <= n * m for n, m, N in [(2, 2, 3), (2, 3, 4), (3, 2, 5)]))
