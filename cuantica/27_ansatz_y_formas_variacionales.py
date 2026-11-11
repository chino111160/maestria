"""Paso 27: ansatz y formas variacionales (curso IBM 'Variational algorithm design', Leccion 3 'Ansaetze and variational forms').

Pagina leida completa (12 237 caracteres de texto, via navegador integrado; con el codigo, sin las imagenes de salida).
Se verifica:
  1. U_A(theta) = U_V(theta) U_R; circuito parametrizado con Parameter y assign_parameters.
  2. Dimensionalidad: la pagina dice D = 2^(2n); se compara con 4^n - 1 (SU(2^n)) y 2^(n+1) - 2 (estados puros) [comparacion PROPIA].
  3. NLocal de 5 qubits (RX y CRZ, Toffoli en 4 ternas, reps=2), TwoLocal(5, rx+rz, cx, lineal, reps=2), efficient_su2(4, rx+y, lineal, reps=1):
     numero de parametros y de puertas.
  4. Max-cut: el hamiltoniano ZZII+IZZI+ZIIZ+IZIZ+IIZZ corresponde a las aristas del grafo; min <H> = 5 - 2 maxcut;
     y se comprueba la afirmacion de la pagina sobre cual es la particion maxima.
  5. QAOAAnsatz(H, reps=2): parametros y estructura; QAOA con COBYLA.
  6. VQC: zz_feature_map ligado + TwoLocal(ry, rz, cz, reps=2): parametros.
  7. Compromiso velocidad/precision: mas capas -> mejor energia minima, mas evaluaciones (con rotaciones RY y RZ; con solo RY el
     ansatz tiene amplitudes reales y no alcanza el fundamental de un hamiltoniano con terminos Y, lo que enmascara el efecto).
Se registran los avisos de deprecacion de Qiskit que aparezcan.
"""
import itertools
import sys
import warnings

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.circuit.library import QAOAAnsatz, efficient_su2, zz_feature_map
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
avisos = []

print("== 1. Ansatz = forma variacional por referencia ==")
theta = Parameter("θ")
qc = QuantumCircuit(3)
qc.rx(theta, 0); qc.cx(0, 1); qc.x(2)
print(f"  parametros libres: {qc.num_parameters}")
for ang in (np.pi / 3, np.pi / 2):
    b = qc.assign_parameters({theta: ang})
    print(f"  theta = {ang:.4f}: parametros libres tras asignar = {b.num_parameters}", end=" | ")
print()
UR = QuantumCircuit(2); UR.x(0)
UV = QuantumCircuit(2); UV.ry(0.7, 0); UV.cx(0, 1)
ans = UR.compose(UV)
print("  U_V U_R |0> == aplicar U_R y luego U_V:", np.allclose(Statevector(ans).data, Statevector(Statevector(UR).evolve(UV)).data))

print("\n== 2. Dimensionalidad (comparacion propia) ==")
print("  n:                       ", [1, 2, 3, 4, 5])
print("  2^(2n) (la pagina):      ", [2 ** (2 * n) for n in range(1, 6)])
print("  4^n - 1 (parametros de SU(2^n)):", [4 ** n - 1 for n in range(1, 6)])
print("  2^(n+1) - 2 (estados puros, parametros reales):", [2 ** (n + 1) - 2 for n in range(1, 6)])

print("\n== 3. NLocal, TwoLocal y efficient_su2 ==")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    from qiskit.circuit.library import CCXGate, CRZGate, NLocal, RXGate, TwoLocal
    th = Parameter("θ")
    nl = NLocal(num_qubits=5, rotation_blocks=[RXGate(th), CRZGate(th)], entanglement_blocks=CCXGate(),
                entanglement=[[0, 1, 2], [0, 2, 3], [4, 2, 1], [3, 1, 0]], reps=2, insert_barriers=True)
    tl = TwoLocal(num_qubits=5, rotation_blocks=["rx", "rz"], entanglement_blocks="cx", entanglement="linear", reps=2, insert_barriers=True)
    es = efficient_su2(4, su2_gates=["rx", "y"], entanglement="linear", reps=1)
    avisos += [f"{x.category.__name__}: {str(x.message)[:140]}" for x in w]
for nombre, c in (("NLocal (RX, CRZ, Toffoli)", nl), ("TwoLocal rx+rz, cx, lineal", tl), ("efficient_su2 rx+y", es)):
    ops = dict(c.decompose(reps=3).count_ops())
    print(f"  {nombre}: {c.num_qubits} qubits, {c.num_parameters} parametros | puertas: { {k: v for k, v in ops.items() if k != 'barrier'} }")
print("  TwoLocal: 5 qubits x 2 rotaciones x (reps+1) = 30 parametros; CX = 4 pares x reps = 8")
print("  efficient_su2 con 'y' (sin parametro): 4 qubits x 1 parametrica x 2 capas = 8 parametros")

print("\n== 4. Max-cut ==")
edges = [(0, 1), (0, 2), (0, 3), (1, 2), (2, 3)]
terms = {"ZZII": (3, 2), "IZZI": (2, 1), "ZIIZ": (3, 0), "IZIZ": (2, 0), "IIZZ": (1, 0)}
print("  cada termino Z coincide con una arista del grafo (el qubit 0 es el de la derecha):",
      sorted(tuple(sorted(v)) for v in terms.values()) == sorted(edges))
cortes = {}
for bits in itertools.product([0, 1], repeat=4):
    cortes[bits] = sum(bits[a] != bits[b] for a, b in edges)
mx = max(cortes.values())
mejores = sorted({tuple(sorted([i for i in range(4) if b[i] == 0] if b[0] == 0 else [i for i in range(4) if b[i] == 1])) for b, c in cortes.items() if c == mx})
print(f"  corte maximo = {mx}; particiones optimas (el grupo que contiene al nodo 0): {mejores}")
print(f"  la particion {{0}} frente a {{1,2,3}} (la que dice la pagina) corta {cortes[(0, 1, 1, 1)]} aristas")
H = SparsePauliOp.from_list([(k, 1) for k in terms])
lam = np.linalg.eigvalsh(H.to_matrix())
print(f"  min <H> = {lam[0]:.1f} = 5 - 2 x maxcut = {5 - 2 * mx}: {np.isclose(lam[0], 5 - 2 * mx)}")

print("\n== 5. QAOAAnsatz ==")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    qa = QAOAAnsatz(H, reps=2)
    avisos += [f"{x.category.__name__}: {str(x.message)[:140]}" for x in w]
ops = dict(qa.decompose(reps=3).count_ops())
print(f"  {qa.num_qubits} qubits, {qa.num_parameters} parametros ({[p.name for p in qa.parameters]}) | puertas: { {k: v for k, v in ops.items() if k != 'barrier'} }")
best = 9.0
nev = 0
for s in range(10):
    r = np.random.default_rng(s)

    def f(t):
        return Statevector(qa.assign_parameters(t)).expectation_value(H).real

    res = minimize(f, r.uniform(0, np.pi, qa.num_parameters), method="COBYLA", options={"maxiter": 200})
    best = min(best, res.fun)
print(f"  QAOA reps=2, mejor energia (10 inicios) = {best:.4f} | minimo exacto = {lam[0]:.1f} | cociente = {best / lam[0]:.3f}")

print("\n== 6. VQC: feature map ligado + forma variacional ==")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    fm = zz_feature_map(feature_dimension=2, reps=2).assign_parameters([0.1, 0.2])
    vf = TwoLocal(2, ["ry", "rz"], "cz", reps=2)
    vqc = fm.compose(vf)
    avisos += [f"{x.category.__name__}: {str(x.message)[:140]}" for x in w]
print(f"  parametros libres: {vqc.num_parameters} (2 rotaciones x 2 qubits x 3 capas = 12)")

print("\n== 7. Velocidad frente a precision ==")
rng = np.random.default_rng(27)
Hp = SparsePauliOp.from_list([(a + b + c, float(rng.normal())) for a, b, c in itertools.product("IXYZ", repeat=3) if (a + b + c).count("I") < 3][:25])
Hm = Hp.to_matrix()
l0 = np.linalg.eigvalsh(Hm)[0]
print(f"  H de 3 qubits con 25 terminos aleatorios; lambda_min = {l0:.4f}")
for reps in (0, 1, 2, 3, 4):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = TwoLocal(3, ["ry", "rz"], "cx", entanglement="linear", reps=reps)
    mejor, evs = 9.0, []
    for s in range(8):
        r = np.random.default_rng(s)
        n = [0]

        def f(t):
            n[0] += 1
            return Statevector(a.assign_parameters(t)).expectation_value(Hp).real

        res = minimize(f, r.uniform(0, 2 * np.pi, a.num_parameters), method="COBYLA", options={"maxiter": 600, "tol": 1e-7})
        mejor = min(mejor, res.fun)
        evs.append(n[0])
    print(f"  reps={reps}: {a.num_parameters:2d} parametros | mejor energia {mejor:+.5f} | brecha {mejor - l0:.2e} | evaluaciones medias {np.mean(evs):6.1f}")

print("\n== Avisos de deprecacion de Qiskit registrados ==")
for x in sorted(set(avisos)):
    print("  ", x)
if not avisos:
    print("   (ninguno)")
