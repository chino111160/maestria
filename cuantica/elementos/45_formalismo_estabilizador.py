"""Paso 45: comprueba la leccion 2 (Stabilizer formalism) del curso IBM «Foundations of quantum error correction».
Se comprueban con simulacion local: conmutacion de Paulis, observables y medida no destructiva con un qubit de
control, dimension 2^(n-r) y proyector como promedio del estabilizador, condicion -I fuera del estabilizador,
sindromes, Clifford (H, S, CNOT) conjuga Paulis en Paulis, distancia del Steane y la correccion de peso minimo,
y el reparto de 4^n Paulis entre los sindromes."""
import itertools
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Pauli, PauliList, Operator, Statevector, StabilizerState, Clifford, DensityMatrix

rng = np.random.default_rng(7)

print("=== 1. Algebra de Pauli ===")
n = 3
labs = ["".join(p) for p in itertools.product("IXYZ", repeat=n)]
ok = True
for a in labs:
    for b in rng.choice(labs, 8):
        A, B = Pauli(a), Pauli(b)
        anti = sum(1 for x, y in zip(a, b) if x != "I" and y != "I" and x != y)
        ok &= (A.commutes(B) == (anti % 2 == 0))
        AB = A.compose(B).to_matrix()
        ok &= np.allclose(AB @ AB.conj().T, np.eye(2 ** n))          # unitaria
print("conmutan <=> numero par de posiciones en conflicto:", ok)
print("Los 4^n productos tienen fases en {±1, ±i}:", all(np.round(Pauli(l).phase) in range(4) for l in labs))
P = Pauli("XYZ").to_matrix()
print("autovalores de un observable de Pauli:", sorted(set(np.round(np.linalg.eigvalsh(P), 6))), "; multiplicidad de cada uno:",
      [int(np.sum(np.isclose(np.linalg.eigvalsh(P), s))) for s in (-1, 1)], "(2^(n-1) = 4)")

print("\n=== 2. Medida no destructiva con un control (H, P controlada, H) ===")
def medida_no_destructiva(Pstr, psi):
    m = len(Pstr)
    qc = QuantumCircuit(m + 1)
    qc.h(m)
    qc.append(Pauli(Pstr).to_instruction().control(1), [m] + list(range(m)))
    qc.h(m)
    full = Statevector(psi).tensor(Statevector.from_label("0")) if False else None
    return qc
# estado aleatorio de 3 qubits; control es el qubit 3 (bit mas significativo en la tupla de Statevector)
psi = Statevector(rng.normal(size=8) + 1j * rng.normal(size=8)); psi = Statevector(psi.data / np.linalg.norm(psi.data))
Pstr = "XZY"
Pm = Pauli(Pstr).to_matrix()
p_plus_teor = float(np.real(psi.data.conj() @ ((np.eye(8) + Pm) / 2) @ psi.data))
qc = QuantumCircuit(4)
qc.h(3)
qc.append(Pauli(Pstr).to_instruction().control(1), [3, 0, 1, 2])
qc.h(3)
ini = Statevector.from_label("0").tensor(psi)            # control = qubit 3 (el mas significativo), datos = qubits 0-2
fin = ini.evolve(qc)
p0 = sum(abs(fin.data[i]) ** 2 for i in range(8))        # control en 0 -> bit 3 = 0 -> indices 0..7
print(f"P(+1) teorica {p_plus_teor:.6f}, circuito con un control {p0:.6f}; iguales: {np.isclose(p_plus_teor, p0)}")
# no destructivo: el estado de los datos, proyectado sobre el resultado 0, es el proyectado (I+P)/2 psi
post = fin.data[:8]; post = post / np.linalg.norm(post)
proy = ((np.eye(8) + Pm) / 2) @ psi.data; proy = proy / np.linalg.norm(proy)
print("estado de los datos tras el resultado 0 = proyeccion del original:", np.isclose(abs(np.vdot(post, proy)), 1.0))

print("\n=== 3. Codigos de estabilizador: dimension, proyector, condicion -I ===")
def generar_grupo(gens):
    """Matrices del grupo generado, con signos (fase global)."""
    mats = {}
    nq = len(gens[0])
    for bits in itertools.product([0, 1], repeat=len(gens)):
        M = np.eye(2 ** nq, dtype=complex)
        for b, g in zip(bits, gens):
            if b: M = M @ Pauli(g).to_matrix()
        mats[bits] = M
    return mats
codigos = {
    "repeticion 3 (ZZI, IZZ)": ["ZZI", "IZZ"],
    "5 qubits (XZZXI y ciclicos)": ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"],
    "Steane [[7,1,3]]": ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"],
    "[[4,2,2]]": ["XXXX", "ZZZZ"],
    "XZ (mal: anticonmutan)": ["XI", "ZI"],
    "-I en el grupo (mal)": ["ZI", "IZ", "-ZZ"],
}
for nombre, gens in codigos.items():
    gm = [g if not g.startswith("-") else g for g in gens]
    nq = len(gm[0].lstrip("-"))
    mats = [(-1 if g.startswith("-") else 1) * Pauli(g.lstrip("-")).to_matrix() for g in gens]
    conmutan = all(np.allclose(a @ b, b @ a) for a in mats for b in mats)
    if not conmutan:
        print(f"  {nombre:32s} NO conmutan -> no es codigo valido"); continue
    r = len(mats)
    grupo = []
    for bits in itertools.product([0, 1], repeat=r):
        M = np.eye(2 ** nq, dtype=complex)
        for b, A in zip(bits, mats):
            if b: M = M @ A
        grupo.append(M)
    proj = sum(grupo) / len(grupo)
    dim = int(round(np.real(np.trace(proj))))
    es_proy = np.allclose(proj @ proj, proj) and np.allclose(proj, proj.conj().T)
    menosI = any(np.allclose(M, -np.eye(2 ** nq)) for M in grupo)
    print(f"  {nombre:32s} r={r}, n={nq}: dim espacio de codigo = {dim} (2^(n-r) = {2 ** (nq - r)}), proyector valido {es_proy}, -I en el grupo: {menosI}")

print("\n=== 4. Sindromes, Clifford y codificador del Steane ===")
H7 = ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"]
G = PauliList(H7)
# codigo logico: |0_L> como +1 de los 6 generadores + ZZZZZZZ; |1_L> con XXXXXXX
proj7 = sum(np.linalg.matrix_power(1, 0) * np.eye(1) for _ in range(0))  # (no usado)
grupo7 = []
mats7 = [Pauli(g).to_matrix() for g in H7]
for bits in itertools.product([0, 1], repeat=6):
    M = np.eye(128, dtype=complex)
    for b, A in zip(bits, mats7):
        if b: M = M @ A
    grupo7.append(M)
Pr = sum(grupo7) / 64
print("dim del codigo de Steane:", int(round(np.trace(Pr).real)), "(esperado 2)")
w, v = np.linalg.eigh(Pr)
base = v[:, np.isclose(w, 1)]
logZ = Pauli("ZZZZZZZ").to_matrix(); logX = Pauli("XXXXXXX").to_matrix()
print("ZZZZZZZ y XXXXXXX conmutan con los generadores:", all(np.allclose(logZ @ M, M @ logZ) and np.allclose(logX @ M, M @ logX) for M in mats7),
      "; anticonmutan entre si:", np.allclose(logX @ logZ, -logZ @ logX))
# Sindrome de cada error de un qubit
tabla = {}
for q in range(7):
    for Pq in "XYZ":
        lab = ["I"] * 7; lab[q] = Pq
        E = Pauli("".join(lab))
        s = tuple(0 if E.commutes(Pauli(g)) else 1 for g in H7)
        tabla[(q, Pq)] = s
print("sindromes distintos entre los 21 errores de peso 1:", len(set(tabla.values())), "de 21, ninguno nulo:", all(any(s) for s in tabla.values()))
# Distancia: peso minimo de un Pauli que conmuta con todo el estabilizador y no esta en el
def en_estab(E):
    M = E.to_matrix()
    return any(np.allclose(M, A) or np.allclose(M, -A) for A in grupo7)
mejor = None
for peso in range(1, 8):
    for pos in itertools.combinations(range(7), peso):
        for tipos in itertools.product("XYZ", repeat=peso):
            lab = ["I"] * 7
            for q, t in zip(pos, tipos): lab[q] = t
            E = Pauli("".join(lab))
            if all(E.commutes(Pauli(g)) for g in H7) and not en_estab(E):
                mejor = (peso, "".join(lab)); break
        if mejor: break
    if mejor: break
print("distancia del Steane (peso minimo de un logico no trivial):", mejor, "(esperado 3)")
# Clifford conjuga Paulis en Paulis
qc = QuantumCircuit(3); qc.h(0); qc.s(1); qc.cx(0, 2); qc.cx(1, 2); qc.h(2)
Cl = Clifford(qc)
todos = [Pauli(l) for l in labs]
imagenes = [P_.evolve(Cl) for P_ in todos]
print("Clifford: 64 Paulis -> 64 Paulis distintos (salvo signo):", len({im.to_label().lstrip("-i") for im in imagenes}) == 64)
U = Operator(qc).data
P1 = Pauli("XZY").to_matrix()
print("U P U† es un Pauli (matriz proporcional a un Pauli):", any(np.allclose(U @ P1 @ U.conj().T, ph * Pauli(l).to_matrix()) for l in labs for ph in (1, -1, 1j, -1j)))

print("\n=== 5. Correccion de peso minimo y el reparto de 4^n Paulis por sindrome ===")
for nombre, gens in [("repeticion 3", ["ZZI", "IZZ"]), ("Steane", H7), ("5 qubits", ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]), ("[[4,2,2]]", ["XXXX", "ZZZZ"])]:
    nq = len(gens[0]); r = len(gens)
    cuenta = {}
    for tup in itertools.product("IXYZ", repeat=nq):
        E = Pauli("".join(tup))
        s = tuple(0 if E.commutes(Pauli(g)) else 1 for g in gens)
        cuenta.setdefault(s, []).append("".join(tup))
    tam = {len(v) for v in cuenta.values()}
    print(f"  {nombre:12s}: {len(cuenta)} sindromes (2^r={2 ** r}), Paulis por sindrome {tam} (4^n/2^r = {4 ** nq // 2 ** r}); clases de equivalencia por sindrome {4 ** nq // 2 ** r // 2 ** r} (4^n/4^r = 2^(2(n-r)))")

# la regla de peso minimo corrige todo peso <= (d-1)/2: Steane con d=3
def peso(l): return sum(c != "I" for c in l)
mejor_por_s = {}
for tup in itertools.product("IXYZ", repeat=7):
    l = "".join(tup); E = Pauli(l)
    s = tuple(0 if E.commutes(Pauli(g)) else 1 for g in H7)
    if s not in mejor_por_s or peso(l) < peso(mejor_por_s[s]): mejor_por_s[s] = l
fallos = 0; total = 0
for q in range(7):
    for Pq in "XYZ":
        lab = ["I"] * 7; lab[q] = Pq; l = "".join(lab)
        s = tuple(0 if Pauli(l).commutes(Pauli(g)) else 1 for g in H7)
        C = Pauli(mejor_por_s[s]); E = Pauli(l); total += 1
        if not en_estab(C.compose(E)) and not np.allclose(C.compose(E).to_matrix(), np.eye(128) * C.compose(E).to_matrix()[0, 0]): fallos += 1
print(f"Steane: corregidos {total - fallos}/{total} errores de peso 1 con la correccion de peso minimo")
# peso 2: no todos se corrigen (d=3, 2 > (3-1)/2)
fallos2 = 0; total2 = 0
for q1, q2 in itertools.combinations(range(7), 2):
    for P1_, P2_ in itertools.product("XYZ", repeat=2):
        lab = ["I"] * 7; lab[q1] = P1_; lab[q2] = P2_; l = "".join(lab)
        s = tuple(0 if Pauli(l).commutes(Pauli(g)) else 1 for g in H7)
        CE = Pauli(mejor_por_s[s]).compose(Pauli(l))
        total2 += 1
        M = CE.to_matrix()
        if not (np.allclose(M, M[0, 0] * np.eye(128)) or en_estab(CE)): fallos2 += 1
print(f"Steane: errores de peso 2 NO corregidos por peso minimo: {fallos2}/{total2} (esperado: muchos, d=3)")

print("\n=== 6. Codificador Clifford del Steane (StabilizerState) ===")
cl = QuantumCircuit(7)
# codificador de |0_L>: pivotes 3, 5, 6 (cada uno en un solo generador X); H en el pivote y CNOT al resto del soporte
# (en la etiqueta de Qiskit el caracter de la derecha es el qubit 0: IIIXXXX -> qubits 0-3)
cl.h([3, 5, 6])
for piv, objetivos in [(3, [0, 1, 2]), (5, [0, 1, 4]), (6, [0, 2, 4])]:
    for t in objetivos: cl.cx(piv, t)
st = StabilizerState(cl)
sig = [st.expectation_value(Pauli(g)) for g in H7]
print("codificador de Steane con H y CNOT; valor esperado de cada generador (esperado todos +1):", [int(round(x)) for x in sig])
print("tamano del codificador: puertas", sum(cl.count_ops().values()), ", cada una de la familia Clifford:", set(cl.count_ops()))
