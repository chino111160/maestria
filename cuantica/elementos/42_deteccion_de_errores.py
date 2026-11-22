"""Paso 42: comprueba la leccion 5 (Error correction I: deteccion y post-seleccion) del curso IBM
«Tools for quantum advantage». Sin hardware: reproduce con Qiskit/Aer lo que se puede calcular de forma
exacta (codigo [[4,2,2]], carga Clifford de 20 qubits con semilla 16, checks CPC, red de checks por la derecha)
y contrasta aritmeticamente las tablas de hardware de la pagina."""
import itertools
import numpy as np
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit.quantum_info import Pauli, Statevector, hellinger_fidelity
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import Collect2qBlocks, ConsolidateBlocks, UnitarySynthesis
from qiskit_aer import AerSimulator

print("=== 1. [[4,2,2]] ===")
Z4, X4 = Pauli("ZZZZ"), Pauli("XXXX")
print("ZZZZ y XXXX conmutan:", Z4.commutes(X4))
data = QuantumCircuit(4)
data.h(0); data.cx(0, 3); data.h(1); data.cx(1, 2)
sv = Statevector(data)
print("estado de la pagina en el codespace:", np.isclose(sv.expectation_value(Z4), 1), np.isclose(sv.expectation_value(X4), 1))
probs = sv.probabilities_dict()
print("distribucion de datos ideal:", {k: round(v, 3) for k, v in probs.items()})
# Sindromes de errores de un qubit (exacto, por conmutacion)
tab = {}
for name in "XYZ":
    for q in range(4):
        E = Pauli("I" * (3 - q) + name + "I" * q)
        sZ, sX = int(not E.commutes(Z4)), int(not E.commutes(X4))
        tab.setdefault((sX, sZ), set()).add(name)
print("sindrome (sX,sZ) -> tipo de error (identico para los 4 qubits):", {k: sorted(v) for k, v in tab.items()})
# Pesos 2: cuantos no se detectan
det = und = 0
und_list = {}
for q1, q2 in itertools.combinations(range(4), 2):
    for a, b in itertools.product("XYZ", repeat=2):
        lab = ["I"] * 4
        lab[3 - q1], lab[3 - q2] = a, b
        E = Pauli("".join(lab))
        if E.commutes(Z4) and E.commutes(X4):
            und += 1; und_list[a + b] = und_list.get(a + b, 0) + 1
        else:
            det += 1
print(f"errores de peso 2: {und} indetectables y {det} detectados de {und + det}; indetectables por tipo: {und_list}")
# Toy: despolarizante p por qubit antes de la extraccion
def toy(p):
    acc = bad_acc = bad_raw = 0.0
    stab = {Pauli("IIII"), Pauli("ZZZZ"), Pauli("XXXX"), Pauli("YYYY")}
    stab_lab = {s.to_label().lstrip("-") for s in stab}
    for combo in itertools.product("IXYZ", repeat=4):
        w = sum(c != "I" for c in combo)
        pr = (1 - p) ** (4 - w) * (p / 3) ** w
        E = Pauli("".join(combo))
        ok = E.commutes(Z4) and E.commutes(X4)
        trivial = "".join(combo) in stab_lab
        if not trivial:
            bad_raw += pr
        if ok:
            acc += pr
            if not trivial:
                bad_acc += pr
    return acc, bad_raw, bad_acc / acc
for p in (0.001, 0.01, 0.05):
    a, br, ba = toy(p)
    print(f"toy despolarizante p={p}: aceptacion {a:.4f}; error logico sin filtrar {br:.5f}; con filtro {ba:.5f}")
# Orden de los checks: un X entre el check Z y el check X no se detecta
print("X tras el check ZZZZ y antes del XXXX: conmuta con XXXX ->", Pauli("IIIX").commutes(X4),
      "(el check Z ya se hizo): pasa; tambien Z tras el check X:", Pauli("IIIZ").commutes(Z4))
# Aritmetica de las tablas de la pagina
print("falsos aceptados: 679/7475 =", round(679 / 7475, 4), "; 7475-679 =", 7475 - 679, "; 630+49 =", 630 + 49,
      "; impares 145+104+87+86+68+53+45+42 =", 145 + 104 + 87 + 86 + 68 + 53 + 45 + 42, "; pares 18+13+9+9 =", 18 + 13 + 9 + 9)
fa = 6796 / 7475
print("cota de Hellinger post-seleccion (reparto uniforme en el soporte ideal) =", round(fa, 4), "frente a 0.9071 medido")
print("GHZ: 8757-8482 =", 8757 - 8482, "(275 falsos aceptados de paridad par)", "; 1/A:", round(1 / 0.8757, 2), round(1 / 0.8482, 2),
      "; [[4,2,2]] 1/A:", round(1 / 0.9088, 2), round(1 / 0.7938, 2), round(1 / 0.7475, 2))
print("acierto de la pregunta A=0.6: 3000/0.6 =", 3000 / 0.6, "; dos checks independientes: 3000/0.36 =", round(3000 / 0.36))
print("16 puertas logicas de extraccion = 4 + (4+4+4) =", 4 + 12)

print("\n=== 2. Carga Clifford de 20 qubits (semilla 16) ===")
def create_payload_circuit(num_qubits, depth=5, seed=16):
    rng = np.random.RandomState(seed)
    circuit = QuantumCircuit(num_qubits)
    circuit.h(range(num_qubits))
    for d in range(depth):
        for i in range(d % 2, num_qubits - 1, 2):
            circuit.cz(i, i + 1)
        for q in range(num_qubits):
            if rng.randint(0, 2): circuit.sx(q)
            if rng.randint(0, 2): circuit.s(q)
            if rng.randint(0, 2): circuit.sx(q)
    return circuit

def apply_controlled_paulis(qc, pauli, anc, data_reg):
    for q in range(len(data_reg)):
        p = pauli[q].to_label()
        if p == "Z": qc.cz(anc, data_reg[q])
        elif p == "X":
            qc.h(data_reg[q]); qc.cz(anc, data_reg[q]); qc.h(data_reg[q])
        elif p == "Y":
            qc.sdg(data_reg[q]); qc.h(data_reg[q]); qc.cz(anc, data_reg[q]); qc.h(data_reg[q]); qc.s(data_reg[q])

N = 20
payload = create_payload_circuit(N, 5, 16)
print("payload:", payload.size(), "puertas, profundidad", payload.depth(), "(pagina: 220, 18); CZ:", payload.count_ops()["cz"], "(pagina: 48)")
R = Pauli("I" * 10 + "ZZ" + "I" * 8)
L = R.evolve(payload, frame="h")
print("R =", R.to_label(), " L =", L.to_label(), " peso L =", sum(L[q].to_label() != "I" for q in range(N)))
print("U L U^dag == R:", L.evolve(payload, frame="s").equiv(R))
qr = QuantumRegister(N, "data"); anc = QuantumRegister(1, "anc")
qcL = QuantumCircuit(qr, anc); qcL.h(anc); apply_controlled_paulis(qcL, L, anc[0], qr)
if L.phase == 2: qcL.z(anc)
qcL.h(anc)
qcR = QuantumCircuit(qr, anc); qcR.h(anc); apply_controlled_paulis(qcR, R, anc[0], qr); qcR.h(anc)
print("puertas del check R / L:", qcR.size(), "/", qcL.size(), "(pagina 4 / 10)")
qf = QuantumCircuit(qr, anc); qf.h(anc); apply_controlled_paulis(qf, L, anc[0], qr); qf.barrier()
qf.compose(payload, qubits=qr, inplace=True); qf.barrier(); apply_controlled_paulis(qf, R, anc[0], qr)
ph = (L.phase + R.phase) % 4
if ph == 2: qf.z(anc[0])
qf.h(anc[0])
print("circuito CPC completo:", qf.size(), "puertas, profundidad", qf.depth(), "(pagina: 232, 28); +", qf.size() - payload.size(),
      f"({(qf.size() - payload.size()) / payload.size() * 100:.1f} %)")
# CPC determinista en el circuito sin errores (stabilizer sim)
qm = qf.copy(); qm.add_register(ClassicalRegister(1, "f")); qm.measure(anc[0], 0)
c = AerSimulator(method="stabilizer").run(qm, shots=200, seed_simulator=3).result().get_counts()
print("ancilla del CPC sin ruido (esperado '0' en todos los disparos):", c)
# Barrido de errores
mid = len(payload.data) // 2
UA = QuantumCircuit(N); UB = QuantumCircuit(N)
for j, inst in enumerate(payload.data):
    (UA if j < mid else UB).append(inst)
R_mid = R.evolve(UB, frame="h")
byt = {E: sum(R_mid.anticommutes(Pauli(E), qargs=[q]) for q in range(N)) for E in "XYZ"}
supp = sum(R_mid[q].to_label() != "I" for q in range(N))
print("R en la mitad:", R_mid.to_label(), " soporte", supp, " detecta", byt, "total", sum(byt.values()), "/ 60; formula 2w/(3n) =", 2 * supp, "/", 3 * N)
for name, lab in [("X9", "I" * 10 + "X" + "I" * 9), ("Z9", "I" * 10 + "Z" + "I" * 9), ("X0", "I" * 19 + "X"), ("Z0", "I" * 19 + "Z")]:
    E = Pauli(lab)
    cr = R.commutes(E.evolve(UB, frame="s")); cl = L.commutes(E.evolve(UA.inverse(), frame="s"))
    print(f"  {name}: conmuta con R {cr}, con L {cl}")
print("  nota: R = Z8 Z9 (qubits 8 y 9); la pagina dice «cerca de R: qubit 9, 10».")
# Checks por la derecha: red en linea
def right_only_network(stabilizers, num_data):
    n, m = num_data, len(stabilizers)
    qc = QuantumCircuit(n + m, m)
    pos = [("d", i) for i in range(n)] + [("a", j) for j in range(m)]
    qc.h(range(n, n + m))
    n_swaps = n_fused = 0
    while True:
        pairs = [p for p in range(n + m - 1) if pos[p][0] == "d" and pos[p + 1][0] == "a"]
        if not pairs: break
        for p in pairs:
            i, j = pos[p][1], pos[p + 1][1]
            f = stabilizers[j][i].to_label()
            if f == "X": qc.cx(p + 1, p)
            elif f == "Y": qc.cy(p + 1, p)
            elif f == "Z": qc.cz(p + 1, p)
            qc.swap(p, p + 1)
            pos[p], pos[p + 1] = pos[p + 1], pos[p]
            n_swaps += 1; n_fused += f != "I"
    for p, (kind, j) in enumerate(pos):
        if kind == "a":
            if stabilizers[j].phase == 2: qc.z(p)
            qc.h(p); qc.measure(p, j)
    return qc, n_swaps, n_fused
stabs = [Pauli("I" * (N - 1 - j) + "Z" + "I" * j).evolve(payload, frame="s") for j in range(N)]
net, ns, nf = right_only_network(stabs, N)
allc = QuantumCircuit(2 * N, N); allc.compose(payload, qubits=range(N), inplace=True); allc.barrier(); allc.compose(net, inplace=True)
cnt = AerSimulator(method="stabilizer").run(allc, shots=1000, seed_simulator=7).result().get_counts()
print("sin ruido, los 20 ancillas dan 0:", cnt == {"0" * N: 1000})
basis = ["cz", "rz", "sx", "x"]
fuse = PassManager([Collect2qBlocks(), ConsolidateBlocks(basis_gates=basis), UnitarySynthesis(basis_gates=basis)])
cz = fuse.run(net).count_ops().get("cz", 0)
w = [sum(S[q].to_label() != "I" for q in range(N)) for S in stabs]
print(f"pesos de R_j: {min(w)} a {max(w)}; swaps {ns} (=20*20); fusionados {nf}; CZ {cz} (pagina 1104); 1104/48 = {1104 / 48:.1f}")
print("recuento a mano: 3*(400-96) + 2*96 =", 3 * (400 - 96) + 2 * 96, "; los fusionados cuestan 2 CZ y el resto de swaps 3")
# CPC de un lado
os_ = QuantumCircuit(qr, anc, ClassicalRegister(N, "meas"), ClassicalRegister(1, "flag"))
os_.h(anc[0]); apply_controlled_paulis(os_, L, anc[0], qr)
if L.phase == 2: os_.z(anc[0])
os_.h(anc[0]); os_.compose(payload, qubits=qr, inplace=True)
rs = [8, 9]
circs = []
for inj in (False, True):
    q = os_.copy()
    if inj: q.x(qr[rs[0]])
    q.measure(qr, q.cregs[0]); q.measure(anc[0], q.cregs[1][0]); circs.append(q)
res = AerSimulator(method="stabilizer").run(circs, shots=256, seed_simulator=7).result()
for j, lab in enumerate(["sin fallo", "X8 tras U"]):
    cs = res.get_counts(j); a = 0
    for bs, n in cs.items():
        fl, dt = bs.split()
        a += n * ((int(fl) + sum(int(dt[-1 - q]) for q in rs)) % 2 == 0)
    print(f"un lado, {lab}: P(sindrome 0) = {a / sum(cs.values()):.3f}")
# el ancilla mide L en el estado de entrada: aleatorio
cs = res.get_counts(0)
print("la bandera sola es aleatoria (mide L sobre |0..0>):", {k.split()[0] for k in cs})

print("\n=== 3. Aritmetica de la tabla de hardware (Paulice) ===")
A = np.array([1.0, 0.7418, 0.6344, 0.4777, 0.2974]); raw = np.array([0.3293, 0.3047, 0.2888, 0.2799, 0.2255])
post = np.array([0.3293, 0.3503, 0.3727, 0.4505, 0.4830]); g = np.array([0, .0210, .0434, .1212, .1537])
print("1/A:", np.round(1 / A, 4), "(pagina 1.0, 1.3481, 1.5764, 2.0933, 3.3623)")
print("post - raw(B0):", np.round(post - raw[0], 4), "(pagina", g, ")")
print("post - raw propio:", np.round(post - raw, 4))
print("raw bajo B0 en todos los checks:", bool(np.all(raw[1:] < raw[0])))
print("IC raw B0 aprox: 1.96*sqrt(10*(1-0.3293**2)/4096)/10 =", round(1.96 * np.sqrt(10 * (1 - 0.3293 ** 2) / 4096) / 10, 4), "(pagina 0.0091)")
print("IC post P9 aprox:", round(1.96 * np.sqrt(10 * (1 - 0.4830 ** 2) / (0.2974 * 4096)) / 10, 4), "(pagina 0.0155)")
print("eficiencia: ganancia por unidad de sobrecarga:", np.round(g[1:] / (1 / A[1:] - 1), 3))
print("tiros aceptados totales con 4096 por circuito: ", np.round(A * 4096).astype(int))
print("lambda de Pauli-Lindblad para p=0.005: -0.5*ln(1-2p/15) =", round(-0.5 * np.log(1 - 2 * 0.005 / 15), 6), "; gamma = exp(2 sum lambda)")
