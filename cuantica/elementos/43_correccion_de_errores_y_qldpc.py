"""Paso 43: comprueba la leccion 6 (Error correction II) del curso IBM «Tools for quantum advantage».
Solo calculo local (NumPy, Qiskit Statevector). Recalcula lo que se puede recalcular: codigo de repeticion,
distancias, ajuste del codigo de superficie, tabla kd^2/n, construccion bivariate-bicycle (rango sobre GF(2),
conmutacion, pesos y distancias por meet-in-the-middle), inyeccion de T, destilacion 15 a 1 y tabla de
busqueda del decodificador."""
import itertools
import time
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Operator

print("=== 1. Codigo de repeticion de 3 qubits ===")
def syn(flip):
    bits = [0, 0, 0]
    if flip is not None: bits[flip] ^= 1
    return (bits[0] ^ bits[1], bits[1] ^ bits[2])
print({("ninguno" if f is None else f"q{f}"): syn(f) for f in [None, 0, 1, 2]})
p = np.linspace(0, 1, 100001)
enc = 3 * p ** 2 - 2 * p ** 3
cross = p[np.where(np.diff(np.sign(enc - p)))[0]]
print("cruces de 3p^2-2p^3 con p en (0,1):", np.round(cross, 4), "; mejora solo para p < 1/2:", bool(np.all(enc[p < 0.5][1:] < p[p < 0.5][1:])))
# Monte Carlo
rng = np.random.default_rng(0)
for pp in (0.05, 0.3):
    flips = rng.random((400000, 3)) < pp
    print(f"  p={pp}: error tras voto mayoritario {np.mean(flips.sum(1) >= 2):.4f} (teorico {3 * pp ** 2 - 2 * pp ** 3:.4f})")

print("\n=== 2. Distancia: deteccion y correccion ===")
for nm, d in [("[[4,2,2]]", 2), ("Steane [[7,1,3]]", 3), ("gross [[144,12,12]]", 12)]:
    print(f"  {nm}: detecta peso <= {d - 1}, corrige peso <= {(d - 1) // 2}")

print("\n=== 3. Ajuste del codigo de superficie ===")
def eps(d, p=1e-3, pth=1e-2, A=0.1): return A * (p / pth) ** ((d + 1) / 2)
def q(d): return 2 * d * d - 1
d_t = next(d for d in range(3, 80, 2) if eps(d) <= 1e-12 + 1e-24)
print("d para 1e-12:", d_t, "qubits", q(d_t), "(pagina: 21 y 881); eps(21) =", eps(21))
for tgt in (1e-13, 1e-15):
    d2 = next(d for d in range(3, 80, 2) if eps(d) <= tgt * (1 + 1e-9))
    print(f"  objetivo {tgt:g}: d = {d2}, qubits {q(d2)} (+{q(d2) - q(d_t)})")
print("12 parches d=11:", 12 * q(11), "; d=12:", 12 * q(12), "; razon con 288:", round(12 * q(11) / 288, 2), "(d=11) y", round(12 * q(12) / 288, 2), "(d=12)")
print("2 extra de distancia = factor p/pth =", 1e-3 / 1e-2, "en el error logico")

print("\n=== 4. Tabla k d^2 / n ===")
for nm, n, k, d in [("rotada d=7", 7 * 7 * 2 - 1 - (7 * 7 - 1), 1, 7), ("planar d=7", 2 * 49 - 14 + 1, 1, 7), ("toric d=7", 2 * 49, 2, 7),
                    ("BB [[72,12,6]]", 72, 12, 6), ("gross", 144, 12, 12), ("2-gross", 288, 12, 18), ("[[90,8,10]]", 90, 8, 10), ("[[108,8,10]]", 108, 8, 10)]:
    print(f"  {nm:16s} n={n:4d} k={k:2d} d={d:2d}  k d^2/n = {k * d * d / n:.3f}")
print("  (rotada: se usa n = d^2 qubits de datos; la pagina escribe [[d^2,1,d]])")

print("\n=== 5. Construccion bivariate-bicycle ===")
def gf2_rank(M):
    M = (M.copy() % 2).astype(np.uint8); r = 0
    rows, cols = M.shape
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i, c]: piv = i; break
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]
        for i in range(rows):
            if i != r and M[i, c]: M[i] ^= M[r]
        r += 1
        if r == rows: break
    return r
def bb(ell, m, Apoly, Bpoly):
    Sl = np.roll(np.eye(ell, dtype=int), 1, axis=1); Sm = np.roll(np.eye(m, dtype=int), 1, axis=1)
    x = np.kron(Sl, np.eye(m, dtype=int)); y = np.kron(np.eye(ell, dtype=int), Sm)
    def pw(M, e):
        o = np.eye(M.shape[0], dtype=int)
        for _ in range(e): o = (o @ M) % 2
        return o
    def poly(terms):
        s = np.zeros_like(x)
        for v, e in terms: s = s + pw(x if v == "x" else y, e)
        return s % 2
    A, B = poly(Apoly), poly(Bpoly)
    return A, B, np.concatenate([A, B], 1), np.concatenate([B.T, A.T], 1)
def mitm_min_logical(Hchk, Hstab, maxw=6):
    """Peso minimo de vectores con sindrome cero bajo Hchk que no estan en el espacio fila de Hstab, hasta maxw (<=6) por 3+3."""
    n = Hchk.shape[1]
    col = [int("".join(map(str, Hchk[:, j].astype(int))), 2) for j in range(n)]
    rs = gf2_rank(Hstab)
    def is_logical(support):
        v = np.zeros((1, n), dtype=np.uint8); v[0, list(support)] = 1
        return gf2_rank(np.vstack([Hstab, v])) > rs
    found = {}
    for w in range(1, 4):
        for c in itertools.combinations(range(n), w):
            s = 0
            for j in c: s ^= col[j]
            found.setdefault(s, []).append(c)
    best = None
    # peso 1..3 directo (sindrome cero) y 4..6 por colision de dos conjuntos de peso <=3
    if 0 in found:
        for c in found[0]:
            if is_logical(c): return len(c)
    keys = list(found.keys())
    cands = []
    for s, lst in found.items():
        if s == 0: continue
        if len(lst) >= 2:
            for a, b in itertools.combinations(lst, 2):
                sup = set(a) ^ set(b)
                if sup and len(sup) <= maxw: cands.append(tuple(sorted(sup)))
    for sup in sorted(set(cands), key=len):
        if is_logical(sup): return len(sup)
    return None
t0 = time.time()
for nm, ell, m_, Ap, Bp in [("BB [[72,12,6]]", 6, 6, [("x", 3), ("y", 1), ("y", 2)], [("y", 3), ("x", 1), ("x", 2)]),
                            ("gross", 12, 6, [("x", 3), ("y", 1), ("y", 2)], [("y", 3), ("x", 1), ("x", 2)]),
                            ("toric 12x6", 12, 6, [("x", 0), ("x", 1)], [("y", 0), ("y", 1)])]:
    A, B, HX, HZ = bb(ell, m_, Ap, Bp)
    n = HX.shape[1]
    comm = not np.any((HX @ HZ.T) % 2)
    k = n - gf2_rank(HX) - gf2_rank(HZ)
    wr = set(HX.sum(1)); wc = set(HX.sum(0)) | set(HZ.sum(0))
    print(f"{nm}: n={n}, HX{HX.shape}, conmutan {comm}, k = {k}, peso de fila {wr}, peso de columna {wc}, densidad {HX.sum(1)[0] / n * 100:.2f} %")
    # distancia tipo Z/X por busqueda hasta peso 6
    if nm != "gross":
        dX = mitm_min_logical(HZ, HX, 6)   # vectores X: sindrome cero con Z-checks, no estabilizadores X
        dZ = mitm_min_logical(HX, HZ, 6)
        print(f"   distancia (busqueda exacta hasta peso 6): dX = {dX}, dZ = {dZ}")
    else:
        dX = mitm_min_logical(HZ, HX, 6); dZ = mitm_min_logical(HX, HZ, 6)
        print(f"   gross: no hay logicos de peso <= 6 en X ni en Z: {dX is None and dZ is None} (dX={dX}, dZ={dZ}); d >= 7, el 12 de la pagina se cita, no se recalcula")
print("   tiempo", round(time.time() - t0, 1), "s")

print("\n=== 6. Inyeccion de T ===")
def inject(psi, m):
    qc = QuantumCircuit(2)
    qc.initialize(psi, 0); qc.h(1); qc.t(1); qc.cx(0, 1)
    sv = Statevector(qc)
    # proyectar el ancilla en m
    amp = sv.data.reshape(2, 2)  # [ancilla, data]
    out = amp[m]; out = out / np.linalg.norm(out)
    return out
psi = np.array([0.6, 0.8j]); psi = psi / np.linalg.norm(psi)
T = np.diag([1, np.exp(1j * np.pi / 4)]); S = np.diag([1, 1j])
for mm in (0, 1):
    out = inject(psi, mm)
    f_T = abs(np.vdot(T @ psi, out)) ** 2; f_Td = abs(np.vdot(T.conj().T @ psi, out)) ** 2
    f_S = abs(np.vdot(T @ psi, S @ out)) ** 2
    print(f"  m={mm}: fidelidad con T|psi> {f_T:.4f}; con T^dag|psi> {f_Td:.4f}; tras S: {f_S:.4f}")

print("\n=== 7. Destilacion 15 a 1 ===")
H = np.array([[(j >> b) & 1 for j in range(1, 16)] for b in range(4)])
cnt = 0
for c in itertools.combinations(range(15), 3):
    if not np.any(H[:, list(c)].sum(1) % 2): cnt += 1
print("vectores de peso 3 con sindrome cero del [[15,1,3]] (coeficiente de p^3):", cnt, "(pagina: 35)")
pp = 1e-2
for r in range(4):
    print(f"  ronda {r}: p = {pp:.3e}, estados crudos por salida {15 ** r}")
    pp = 35 * pp ** 3
print("  con p=1e-3 en vez de 1e-2: una ronda daria", 35 * 1e-9)

print("\n=== 8. Tabla de busqueda y ritmo del decodificador ===")
for nm, c in [("repeticion", 2), ("Steane por tipo", 3), ("parche 50", 50), ("gross total X+Z", 144), ("gross por tipo", 72), ("bloque 450", 450)]:
    print(f"  {nm:18s} 2^{c} = {2.0 ** c:.3e}")
print("  la tabla del gross de la pagina (144) mezcla X+Z; las otras filas son por tipo (72 por tipo: 2^72 = 4.7e21 cada una)")
print("  ciclo de 1 us: sindromes por segundo =", 1e6)
V = np.array([10, 100, 1000, 10000]); pe = 1e-3
print("  aceptacion exp(-V p) con p=1e-3:", np.round(np.exp(-V * pe), 5), "; (1-p)^V =", np.round((1 - pe) ** V, 5))
