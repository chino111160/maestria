"""Paso 44: comprueba la leccion 7 (Modern workflows) del curso IBM «Tools for quantum advantage».
La leccion es conceptual (sin codigo ejecutable): se comprueban con simulacion local las afirmaciones
calculables: retropropagacion de operadores, conos de luz y sensibilidad por tipo de error (Pauli), el caso del
error no unitario de T1, formulas multiproducto y las etapas de transpilacion. Samplomatic, Executor,
NoiseLearnerV3 y las demas herramientas no estan instaladas y no se ejecutan."""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Pauli, SparsePauliOp, Statevector, DensityMatrix, Operator, Kraus
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

rng = np.random.default_rng(5)
print("=== 1. Retropropagacion de operadores ===")
n = 6
ladder = QuantumCircuit(n)
for i in range(n - 1): ladder.cx(i, i + 1)
print("escalera cx(0,1),...,cx(4,5): profundidad", ladder.depth(), "; Z5 retropropagado:", Pauli("ZIIIII").evolve(ladder, frame="h").to_label(), "(esperado ZZZZZZ)")
rev = QuantumCircuit(n)
for i in reversed(range(n - 1)): rev.cx(i, i + 1)
print("escalera inversa cx(4,5),...,cx(0,1): Z5 retropropagado:", Pauli("ZIIIII").evolve(rev, frame="h").to_label(), "(peso 2: ZZ en los qubits 5 y 4; casi no crece)")
pre = QuantumCircuit(n)
for q in range(n): pre.ry(float(rng.uniform(0, np.pi)), q); pre.rz(float(rng.uniform(0, 2 * np.pi)), q)
for i in range(0, n - 1, 2): pre.cz(i, i + 1)
for q in range(n): pre.rx(float(rng.uniform(0, np.pi)), q)
full = pre.compose(ladder)
v_full = Statevector(full).expectation_value(SparsePauliOp("Z" + "I" * 5)).real
v_bp = Statevector(pre).expectation_value(SparsePauliOp("Z" * 6)).real
print(f"<Z5> con la escalera: {v_full:.6f}; <ZZZZZZ> sin la escalera: {v_bp:.6f}; iguales: {np.isclose(v_full, v_bp)}")
print("pesos tras retropropagar cada Pauli de un qubit por la escalera 0->5:")
for q in range(n):
    for P in "XYZ":
        lab = ["I"] * n; lab[n - 1 - q] = P
        e = Pauli("".join(lab)).evolve(ladder, frame="h")
        w = sum(c != "I" for c in e.to_label().lstrip("-"))
        print(f"   {P}{q}: {e.to_label():8s} peso {w}", end=" |")
    print()
print("profundidad de 2 qubits: escalera de 5 CNOT secuenciales =", ladder.depth(), "; si quedan 2 capas, 5 + 2 = 7 (coherente con 7 -> 2)")

print("\n=== 2. Error de T1 (no unitario) y el cono de luz ===")
bell = QuantumCircuit(2); bell.h(0); bell.cx(0, 1)
rho = DensityMatrix(bell)
g = 0.4
K = Kraus([np.array([[1, 0], [0, np.sqrt(1 - g)]]), np.array([[0, np.sqrt(g)], [0, 0]])])
rho0 = rho.evolve(K, qargs=[0])   # decaimiento en el qubit 0 tras la ultima puerta
def ev(rho, lab): return float(np.real(rho.expectation_value(Pauli(lab))))
print("marginal del qubit 1 (<Z1>, <X1>, <Y1>) sin / con decaimiento en el qubit 0:",
      [round(ev(rho, l), 4) for l in ("ZI", "XI", "YI")], [round(ev(rho0, l), 4) for l in ("ZI", "XI", "YI")])
print("correlacion <Z0 Z1> sin / con:", round(ev(rho, "ZZ"), 4), round(ev(rho0, "ZZ"), 4), "(las correlaciones si cambian)")
bell3 = QuantumCircuit(2); bell3.h(0); bell3.cx(0, 1); bell3.cx(0, 1)
print("el canal local en el qubit 0 al final no puede cambiar el qubit 1 (no senalizacion); solo antes de un puerta que los vuelva a conectar")
# Decaimiento ANTES de una ultima puerta entre ambos
b = QuantumCircuit(2); b.h(0); b.cx(0, 1)
rho_b = DensityMatrix(b).evolve(K, qargs=[0])
last = QuantumCircuit(2); last.cx(0, 1)
rho_c = rho_b.evolve(last)
print("decaimiento en el qubit 0 ANTES de una CX(0,1): <Z1> pasa de", round(ev(DensityMatrix(b.compose(last)), "ZI"), 4), "a", round(ev(rho_c, "ZI"), 4))

print("\n=== 3. Conos de luz y sensibilidad por tipo de error (carga Clifford aleatoria) ===")
N, D = 8, 6
layers = []
rr = np.random.RandomState(2)
for d in range(D):
    qc = QuantumCircuit(N)
    for q in range(N):
        if rr.randint(2): qc.h(q)
        if rr.randint(2): qc.s(q)
    for i in range(d % 2, N - 1, 2): qc.cz(i, i + 1)
    layers.append(qc)
obs = Pauli("I" * (N - 1 - 3) + "Z" + "I" * 3)  # Z en el qubit 3
# soporte del cono (estructural): hacia atras
cone = {3}; cones = [set(cone)]
for d in reversed(range(D)):
    for i in range(d % 2, N - 1, 2):
        if i in cone or i + 1 in cone: cone |= {i, i + 1}
    cones.append(set(cone))
cones = cones[::-1]
print("conos de luz hacia atras (qubits alcanzados antes de cada capa 0..D):", [sorted(c) for c in cones])
def sens(l, q, P):
    lab = ["I"] * N; lab[N - 1 - q] = P
    E = Pauli("".join(lab))
    for k in range(l, D): E = E.evolve(layers[k], frame="s")
    return not E.commutes(obs)
print("fallos de Pauli de un qubit que voltean Z3 al final, por posicion (despues de la capa l; l=D es justo antes de medir):")
for l in range(D + 1):
    row = {P: sum(sens(l, q, P) for q in range(N)) for P in "XYZ"}
    print(f"   l={l}: {row}   cono {len(cones[l])} qubits de {N}")
outside = [(l, q, P) for l in range(D + 1) for q in range(N) for P in "XYZ" if q not in cones[l] and sens(l, q, P)]
print("fallos fuera del cono que cambian la medida:", len(outside), "(esperado 0)")
print("Z justo antes de medir Z3: voltea?", sens(D, 3, "Z"), "; X: ", sens(D, 3, "X"))

print("\n=== 4. Formulas multiproducto (MPF) ===")
X = np.array([[0, 1], [1, 0]], complex); Z = np.diag([1, -1]).astype(complex); I2 = np.eye(2, dtype=complex)
H1 = np.kron(X, X); H2 = 0.8 * (np.kron(Z, I2) + np.kron(I2, Z))
H = H1 + H2
from scipy.linalg import expm
t = 1.0
psi0 = np.zeros(4, complex); psi0[0] = 1
O = np.kron(Z, I2)
exact = np.real(np.vdot(expm(-1j * H * t) @ psi0, O @ expm(-1j * H * t) @ psi0))
def trot(k):
    U = expm(-1j * H1 * t / k) @ expm(-1j * H2 * t / k)
    Uk = np.linalg.matrix_power(U, k)
    return np.real(np.vdot(Uk @ psi0, O @ Uk @ psi0)), k
vals = {k: trot(k)[0] for k in (1, 2, 4, 8)}
print("exacto", round(exact, 5), "; Trotter de 1er orden con k pasos:", {k: round(v, 5) for k, v in vals.items()})
print("error |Trotter - exacto|:", {k: round(abs(v - exact), 5) for k, v in vals.items()})
# MPF de dos terminos: pesos (-1, 2) para k = (1,2) -> sobre la amplitud, pero aqui sobre el valor esperado sera aproximado
def mpf_state(ks, ws):
    out = np.zeros(4, complex)
    for k, w in zip(ks, ws):
        U = expm(-1j * H1 * t / k) @ expm(-1j * H2 * t / k)
        out += w * (np.linalg.matrix_power(U, k) @ psi0)
    return out
for ks, ws in [((2, 4), (-1 / 3, 4 / 3)), ((1, 2), (-1, 2)), ((4, 8), (-1 / 3, 4 / 3))]:
    # primer orden: sum c = 1, sum c/k = 0 (no gana nada aqui; ver abajo el MPF de 2o orden)
    A = np.array([[1, 1], [1 / ks[0], 1 / ks[1]]]); w = np.linalg.solve(A, [1, 0])
    s = mpf_state(ks, w)
    val = np.real(np.vdot(s, O @ s)) / np.real(np.vdot(s, s))
    print(f"  MPF k={ks} pesos {np.round(w, 3)}: <O> = {val:.5f}, error {abs(val - exact):.5f}, pasos totales {sum(ks)}, profundidad maxima {max(ks)}; norma^2 {np.real(np.vdot(s, s)):.4f}")
print("  nota: la combinacion es sobre amplitudes; el valor esperado exige tambien los terminos cruzados <psi_i|O|psi_j> (circuitos extra), que la pagina resume como «ejecutar varios circuitos»")
print("  --- MPF con formulas simetricas de 2o orden (pesos en 1/k^2): el caso estandar ---")
def sym(k):
    U = expm(-1j * H2 * t / (2 * k)) @ expm(-1j * H1 * t / k) @ expm(-1j * H2 * t / (2 * k))
    return np.linalg.matrix_power(U, k) @ psi0
def ev_(s_): return np.real(np.vdot(s_, O @ s_)) / np.real(np.vdot(s_, s_))
print("  Trotter simetrico, error con k = 1,2,3,4,8:", [round(abs(ev_(sym(k)) - exact), 5) for k in (1, 2, 3, 4, 8)])
for ks in [(1, 2), (2, 4), (2, 3), (1, 2, 3)]:
    nn = len(ks); Am = np.array([[1 / k ** (2 * j) for k in ks] for j in range(nn)]); bb_ = np.zeros(nn); bb_[0] = 1
    w = np.linalg.solve(Am, bb_); s_ = sum(wi * sym(k) for wi, k in zip(w, ks))
    print(f"  MPF{ks} pesos {np.round(w, 3)}: error {abs(ev_(s_) - exact):.5f}; profundidad maxima {max(ks)}, norma^2 {np.real(np.vdot(s_, s_)):.4f}")

print("\n=== 5. Etapas del transpilador ===")
from qiskit.providers.fake_provider import GenericBackendV2
bk = GenericBackendV2(num_qubits=7, seed=1)
pmq = generate_preset_pass_manager(optimization_level=1, backend=bk)
print("etapas de Qiskit:", list(pmq.stages), "(la pagina lista capa, traduccion, enrutamiento; en Qiskit el enrutamiento va antes de la traduccion)")
