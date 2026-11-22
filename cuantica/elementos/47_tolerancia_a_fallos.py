"""Paso 47: comprueba la leccion 4 (Fault-tolerant quantum computing) del curso IBM «Foundations of quantum error correction».
Propagacion de errores en CNOT, gadgets transversales (Paulis del Shor, Clifford del Steane, T no transversal),
T y S por magia (gate teleportation), destilacion con el codigo de 5 qubits (estado T-type frente a T|+>), extraccion
de sindrome de Steane (importa que el ancilla sea |+_L>) y de Shor (estado gato; un fallo toca a lo sumo un dato) y
concatenacion (Cp)^(2^k-1) p. Convencion: el qubit 0 es el factor de la izquierda del producto tensorial."""
import itertools
import numpy as np
from functools import reduce

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
Hd = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
S = np.diag([1, 1j]); T = np.diag([1, np.exp(1j * np.pi / 4)])
kron = lambda *a: reduce(np.kron, a)
def op(n, d): return kron(*[d.get(q, I2) for q in range(n)])
def cnot_m(n, c, t): return op(n, {c: np.diag([1, 0]).astype(complex)}) + op(n, {c: np.diag([0, 1]).astype(complex), t: X})
def cz_m(n, c, t): return op(n, {c: np.diag([1, 0]).astype(complex)}) + op(n, {c: np.diag([0, 1]).astype(complex), t: Z})
# operaciones sobre vectores (para 14 qubits)
def apply1(v, n, q, U): return np.moveaxis(np.tensordot(U, v.reshape((2,) * n), axes=([1], [q])), 0, q).reshape(-1)
def cnot_v(v, n, c, t):
    T_ = v.reshape((2,) * n).copy(); idx = [slice(None)] * n; idx[c] = 1
    ta = t - 1 if t > c else t
    T_[tuple(idx)] = np.flip(T_[tuple(idx)], axis=ta); return T_.reshape(-1)

print("=== 1. Propagacion de errores en un CNOT (control 0, objetivo 1) ===")
C01 = cnot_m(2, 0, 1)
nombres = {"XX": op(2, {0: X, 1: X}), "ZZ": op(2, {0: Z, 1: Z}), "XI": op(2, {0: X}), "IZ": op(2, {1: Z}), "ZI": op(2, {0: Z}), "IX": op(2, {1: X})}
for nombre, E in [("X en el control", op(2, {0: X})), ("Z en el objetivo", op(2, {1: Z})), ("Z en el control", op(2, {0: Z})), ("X en el objetivo", op(2, {1: X}))]:
    F = C01 @ E @ C01.conj().T
    print(f"  {nombre:18s} antes del CNOT -> despues: {[k for k, v in nombres.items() if np.allclose(F, v)]}")

print("\n=== 2. Paulis transversales del Shor (codificacion de la pagina) ===")
def tres(sig):
    a = np.zeros(8, complex); a[0b000] = 1; a[0b111] = sig; return a
c0 = kron(*(3 * [tres(1)])); c0 /= np.linalg.norm(c0)
c1 = kron(*(3 * [tres(-1)])); c1 /= np.linalg.norm(c1)
XL = op(9, {0: Z, 3: Z, 6: Z}); ZL = op(9, {0: X, 1: X, 2: X})
print("Z(1)Z(4)Z(7) intercambia |0_L> y |1_L> (X logico):", np.allclose(XL @ c0, c1) and np.allclose(XL @ c1, c0))
print("X(1)X(2)X(3) actua como Z logico (+1 en |0_L>, -1 en |1_L>):", np.allclose(ZL @ c0, c0) and np.allclose(ZL @ c1, -c1))
gens = [op(9, {0: Z, 1: Z}), op(9, {1: Z, 2: Z}), op(9, {3: Z, 4: Z}), op(9, {4: Z, 5: Z}), op(9, {6: Z, 7: Z}), op(9, {7: Z, 8: Z}),
        kron(*(6 * [X] + 3 * [I2])), kron(*(3 * [I2] + 6 * [X]))]
print("ambos estados son +1 en los 8 generadores:", all(np.allclose(g @ c0, c0) and np.allclose(g @ c1, c1) for g in gens))
no_detectado = []
for w in (1, 2):
    for pos in itertools.combinations(range(9), w):
        for tipos in itertools.product("XYZ", repeat=w):
            M = op(9, {p: {"X": X, "Y": Y, "Z": Z}[t] for p, t in zip(pos, tipos)})
            if all(np.allclose(M @ g, g @ M) for g in gens):
                ph = c0 @ M @ c0
                if not (np.allclose(M @ c0, ph * c0) and np.allclose(M @ c1, ph * c1)): no_detectado.append((pos, tipos))   # los que actuan como identidad estan en el estabilizador
print("Paulis de peso 1 o 2 no detectados que actuan de forma no trivial (no son estabilizador):", no_detectado, "(esperado: ninguno; el logico de peso minimo es 3)")

print("\n=== 3. Steane: Clifford transversales y T no transversal ===")
cod = [int(s, 2) for s in "0000000 0011110 0101101 0110011 1001011 1010101 1100110 1111000".split()]
def logico(shift):
    v = np.zeros(128, complex)
    for d in cod: v[d ^ shift] = 1
    return v / np.linalg.norm(v)
L0 = logico(0); L1 = logico(int("0000111", 2))
print("|0_L|, |1_L| ortonormales:", np.isclose(L0 @ L0, 1), np.isclose(L1 @ L1, 1), np.isclose(L0 @ L1, 0))
B = np.stack([L0, L1], 1)
def transversal(U):
    out = []
    for col in (L0, L1):
        v = col
        for q in range(7): v = apply1(v, 7, q, U)
        out.append(v)
    out = np.stack(out, 1)
    M = B.conj().T @ out
    inv = np.allclose(B @ M, out)                       # sigue dentro del espacio de codigo
    return M, inv
for nombre, U in [("H", Hd), ("S†", S.conj().T), ("S", S), ("T", T)]:
    M, inv = transversal(U)
    lectura = [n for n, V in {"H": Hd, "S": S, "S†": S.conj().T, "I": I2}.items() if np.allclose(M, V)] if inv else "(sale del espacio de codigo)"
    print(f"  {nombre}^(x7): deja invariante el codigo {inv}; accion logica {lectura}")
res = {}
for i, j in itertools.product((0, 1), repeat=2):
    v = np.kron([L0, L1][i], [L0, L1][j])
    for q in range(7): v = cnot_v(v, 14, q, 7 + q)
    res[(i, j)] = np.allclose(v, np.kron([L0, L1][i], [L0, L1][(i + j) % 2]))
print("  CNOT transversal entre dos bloques de Steane = CNOT logico en la base:", all(res.values()))

print("\n=== 4. T por teleportacion de puerta y S con S|+> ===")
rng = np.random.default_rng(5)
psi = rng.normal(size=2) + 1j * rng.normal(size=2); psi /= np.linalg.norm(psi)
plus = np.array([1, 1]) / np.sqrt(2)
def gadget(magico, correccion, objetivo):
    e = cnot_m(2, 1, 0) @ np.kron(magico, psi)          # qubit 0 = magico (objetivo del CNOT), qubit 1 = dato (control)
    E = e.reshape(2, 2); out = []
    for r in (0, 1):
        v = E[r, :]; pr = np.linalg.norm(v) ** 2; v = v / np.linalg.norm(v)
        out.append((round(pr, 3), round(abs(np.vdot(objetivo @ psi, v)) ** 2, 6), round(abs(np.vdot(objetivo @ psi, correccion[r] @ v)) ** 2, 6)))
    return out
print("  T|+>: (probabilidad, fidelidad con T|psi> sin corregir, con correccion S si r=1) para r = 0, 1:", gadget(T @ plus, [I2, S], T))
print("  S|+>: (probabilidad, fidelidad con S|psi> sin corregir, con correccion Z si r=1) para r = 0, 1:", gadget(S @ plus, [I2, Z], S))
print("  S T† = T:", np.allclose(S @ T.conj().T, T))

print("\n=== 5. Destilacion con el codigo de 5 qubits ===")
def p5(s): return kron(*[{"I": I2, "X": X, "Y": Y, "Z": Z}[c] for c in s])
gens5 = ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]
Pi = np.eye(32, dtype=complex)
for g in gens5: Pi = Pi @ (np.eye(32) + p5(g)) / 2
XL5, ZL5 = p5("XXXXX"), p5("ZZZZZ"); YL5 = 1j * XL5 @ ZL5
print("rango del proyector del codigo de 5 qubits:", int(round(np.trace(Pi).real)), "(2); XXXXX y ZZZZZ conmutan con el estabilizador:",
      all(np.allclose(XL5 @ p5(g), p5(g) @ XL5) and np.allclose(ZL5 @ p5(g), p5(g) @ ZL5) for g in gens5))
def rho_de(r): return (I2 + r[0] * X + r[1] * Y + r[2] * Z) / 2
def destila(r):
    rho = kron(*(5 * [rho_de(r)])); acc = Pi @ rho @ Pi; ps = np.trace(acc).real
    return ps, np.array([np.trace(acc @ P).real for P in (XL5, YL5, ZL5)]) / ps
for nombre, r0 in [("T-type (1,1,1)/sqrt3", np.array([1, 1, 1]) / np.sqrt(3)), ("T|+> = (1,1,0)/sqrt2", np.array([1, 1, 0]) / np.sqrt(2)), ("H-type (1,0,1)/sqrt2", np.array([1, 0, 1]) / np.sqrt(2))]:
    ps, v = destila(r0)
    print(f"  entrada pura {nombre}: P(aceptar) = {ps:.4f}; Bloch de la salida {np.round(v, 4)}, longitud {np.linalg.norm(v):.4f} (1 = estado puro)")
tipoT = np.array([1, 1, 1]) / np.sqrt(3); v0 = destila(tipoT)[1]; v0 = v0 / np.linalg.norm(v0)
print("  estado T-type con ruido eps (mezcla con el ortogonal), salida:")
for eps in (0.2, 0.1, 0.05, 0.02, 0.01):
    ps, v = destila((1 - 2 * eps) * tipoT); err = (1 - v @ v0) / 2
    print(f"    eps = {eps:5.2f}: P(aceptar) = {ps:.4f}, error de salida {err:.6f}, 5 eps² = {5 * eps ** 2:.6f}, cociente err/eps² = {err / eps ** 2:.3f}")
Ar0 = np.array([1, 1, 0]) / np.sqrt(2)
print("  estado T|+> con ruido eps, salida (longitud del vector de Bloch y direccion respecto a la entrada ideal):")
for eps in (0.1, 0.02):
    ps, v = destila((1 - 2 * eps) * Ar0); print(f"    eps = {eps}: longitud de salida {np.linalg.norm(v):.4f} frente a entrada {1 - 2 * eps:.4f}")

print("\n=== 6. Extraccion de sindrome tolerante ===")
Hm = np.array([[int(c) for c in s] for s in ("1111000", "1100110", "1010101")])
perfil = {tuple(Hm @ np.eye(7, dtype=int)[k] % 2): k for k in range(7)}
a_, b_ = 0.6, 0.8j
datos = a_ * L0 + b_ * L1
def ec(ancilla, q):
    d = apply1(datos, 7, q, X)
    e = np.kron(d, ancilla)
    for k in range(7): e = cnot_v(e, 14, k, 7 + k)       # datos (control) -> ancilla (objetivo)
    E = e.reshape(128, 128); out = {}
    for s in range(128):
        col = E[:, s]; pr = np.linalg.norm(col) ** 2
        if pr < 1e-12: continue
        sind = tuple(Hm @ np.array([int(c) for c in format(s, "07b")]) % 2)
        v = col / np.linalg.norm(col)
        if any(sind): v = apply1(v, 7, perfil[sind], X)
        out[s] = (sind, abs(np.vdot(datos, v)) ** 2)
    return out
for nombre, anc in [("|+_L>", (L0 + L1) / np.sqrt(2)), ("|0_L>", L0)]:
    R = ec(anc, 3)
    print(f"  Steane, X en el qubit 3, ancilla {nombre}: sindromes observados {sorted({v[0] for v in R.values()})}, fidelidad de los datos tras corregir {sorted({round(v[1], 6) for v in R.values()})}")
nq = 8
cat = np.zeros(16, complex); cat[0] = cat[15] = 1 / np.sqrt(2)
def mide(dat):
    e = np.kron(cat, dat)
    for k in range(4): e = cz_m(nq, k, 4 + k) @ e         # cada qubit del gato toca un unico dato
    for k in range(4): e = op(nq, {k: Hd}) @ e            # medir el gato en base X
    E = e.reshape(16, 16); pr = {0: 0.0, 1: 0.0}
    for s in range(16): pr[bin(s).count("1") % 2] += np.linalg.norm(E[s]) ** 2
    return {k: round(v, 3) for k, v in pr.items()}
d_par = np.zeros(16, complex); d_par[0b0011] = 1; d_imp = np.zeros(16, complex); d_imp[0b0001] = 1
print("  Shor, medida de Z^(x4) con estado gato de 4 qubits (CZ gato->dato, medir el gato en X): datos 0011 ->", mide(d_par), "; datos 0001 ->", mide(d_imp), "(paridad de los resultados = sindrome)")
peor = 0
for k in range(4):
    U = reduce(np.matmul, [cz_m(nq, j, 4 + j) for j in range(3, k - 1, -1)])   # CZ restantes tras el fallo en el qubit k del gato
    for Pk in (X, Y, Z):
        F = U @ op(nq, {k: Pk}) @ U.conj().T
        tocados = sum((not np.allclose(F @ op(nq, {q: X}), op(nq, {q: X}) @ F)) or (not np.allclose(F @ op(nq, {q: Z}), op(nq, {q: Z}) @ F)) for q in range(4, 8))
        peor = max(peor, tocados)
print("  mayor numero de qubits de datos alcanzados por un fallo de Pauli en un qubit del gato tras los CZ restantes:", peor, "(esperado 1)")

print("\n=== 7. Concatenacion ===")
C, p = 100.0, 0.005
pk = p; it = []
for k in range(1, 5): pk = C * pk ** 2; it.append(pk)
print("  iterar p -> C p² con C = 100, p = 0,005:", [f"{x:.2e}" for x in it], "\n  formula cerrada (Cp)^(2^k-1) p:      ", [f"{(C * p) ** (2 ** k - 1) * p:.2e}" for k in range(1, 5)])
q = 0.02; seq = []
for k in range(4): q = C * q * q; seq.append(q)
print("  con p = 0,02 (> 1/C = 0,01):", [f"{x:.3g}" for x in seq], "(crece: concatenar empeora)")
g = 50
for N in (1e6, 1e9, 1e12, 1e15):
    k = 0; e = p
    while e * N > 0.01: e = C * e * e; k += 1
    print(f"  N = {N:.0e}: niveles k = {k} para N p_k < 0,01; sobrecoste g^k = {g ** k:.1e} (g = 50); (log2 N)^(log2 g) = {np.log2(N) ** np.log2(g):.1e}")
