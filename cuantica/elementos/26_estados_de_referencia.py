"""Paso 26: estados de referencia (curso IBM 'Variational algorithm design', Leccion 2 'Reference states').

Pagina leida completa (4 529 caracteres de texto, via navegador integrado; con el codigo de 5 celdas, sin sus imagenes de salida).
Se verifica:
  1. Estado por defecto |0>^n con U_R = I; estado clasico |001> = X_0|000> (orden de Qiskit: qubit 0 = bit menos significativo).
  2. Estado cuantico (|100> + |111>)/sqrt2 con H_0, CNOT_01, X_2. (La pagina escribe U_R = X2 CNOT01 H0 |000>, incluyendo el estado: errata de notacion.)
  3. TwoLocal(2, 'rx', 'cz', entanglement='linear', reps=1) con theta = [pi/2, pi/3, pi/3, pi/2] frente a la construccion manual.
  4. zz_feature_map(2, reps=2) con data = [0.1, 0.2] frente a (H, P(2x), RZZ(2(pi-x0)(pi-x1))) dos veces.
  5. Efecto del estado de referencia sobre la convergencia ('probablemente converge mas rapido'): con el hamiltoniano de 2 qubits de la
     leccion 1 y un ansatz fijo, se compara la referencia |00>, |01>, |10>, |11> (energia inicial, evaluaciones y energia final) en 20 inicios.
NO se verifica: nada con primitivas de IBM ni que la referencia ayude en problemas grandes.
"""
import warnings

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.circuit.library import zz_feature_map
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import minimize

warnings.filterwarnings("ignore")
rng = np.random.default_rng(26)

print("== 1. Referencia por defecto y clasica ==")
print("  |000>:", Statevector(QuantumCircuit(3)).probabilities_dict())
qc = QuantumCircuit(3)
qc.x(0)
print("  X_0|000> :", Statevector(qc).probabilities_dict(), "(el curso: |001>)")

print("\n== 2. Referencia cuantica ==")
qc = QuantumCircuit(3)
qc.h(0); qc.cx(0, 1); qc.x(2)
d = Statevector(qc).probabilities_dict()
print("  H_0, CNOT_01, X_2:", {k: round(v, 4) for k, v in d.items()}, "(el curso: (|100> + |111>)/sqrt2)")
want = np.zeros(8, complex)
want[0b100] = want[0b111] = 1 / np.sqrt(2)
print("  coincide con (|100> + |111>)/sqrt2:", np.allclose(Statevector(qc).data, want))

print("\n== 3. TwoLocal con parametros fijos ==")
th = [np.pi / 2, np.pi / 3, np.pi / 3, np.pi / 2]
man = QuantumCircuit(2)
man.rx(th[0], 0); man.rx(th[1], 1); man.cz(0, 1); man.rx(th[2], 0); man.rx(th[3], 1)
try:
    from qiskit.circuit.library import TwoLocal
    tl = TwoLocal(2, "rx", "cz", entanglement="linear", reps=1)
    print(f"  TwoLocal: {tl.num_parameters} parametros")
    tl = tl.assign_parameters(th)
    ov = abs(np.vdot(Statevector(tl).data, Statevector(man).data)) ** 2
    print(f"  solapamiento con la construccion manual (rx, rx, cz, rx, rx) = {ov:.12f}")
except Exception as e:
    print("  TwoLocal no disponible en esta version de Qiskit:", type(e).__name__, e)

print("\n== 4. zz_feature_map(2, reps=2) con data = [0.1, 0.2] ==")
zz = zz_feature_map(2, reps=2).assign_parameters([0.1, 0.2])
ref = QuantumCircuit(2)
for _ in range(2):
    ref.h([0, 1])
    ref.p(2 * 0.1, 0); ref.p(2 * 0.2, 1)
    ref.rzz(2 * (np.pi - 0.1) * (np.pi - 0.2), 0, 1)
print(f"  solapamiento con la construccion manual = {abs(np.vdot(Statevector(zz).data, Statevector(ref).data)) ** 2:.12f}")
print(f"  el circuito tiene {len(zz.parameters)} parametros libres tras asignar los datos (referencia fija, no variacional)")

print("\n== 5. Efecto de la referencia sobre la convergencia ==")
H = SparsePauliOp.from_list([("ZZ", 1.0), ("XI", 0.5), ("IX", 0.5), ("YY", -0.3), ("ZI", 0.2)])
M = H.to_matrix()
lam = np.linalg.eigvalsh(M)
print(f"  lambda_min = {lam[0]:.6f}")
base = {k: np.eye(4)[k] for k in range(4)}
print("  energia de cada base computacional (lo que ve una referencia clasica):", {format(k, '02b'): round(float(M[k, k].real), 4) for k in range(4)})
th_ = ParameterVector("t", 4)
va = QuantumCircuit(2)
va.ry(th_[0], 0); va.ry(th_[1], 1); va.cx(0, 1); va.ry(th_[2], 0); va.ry(th_[3], 1)


def circuito(ref_k):
    qc = QuantumCircuit(2)
    for q in range(2):
        if (ref_k >> q) & 1:
            qc.x(q)
    return qc.compose(va)


for k in range(4):
    qc = circuito(k)
    evals, fin, e0 = [], [], []
    for s in range(20):
        r = np.random.default_rng(100 + s)
        x0 = r.normal(scale=0.3, size=4)                      # parametros pequenos: el estado empieza cerca de la referencia
        n = [0]

        def f(t):
            n[0] += 1
            return Statevector(qc.assign_parameters(dict(zip(th_, t)))).expectation_value(H).real

        e0.append(f(x0)); n[0] = 0
        res = minimize(f, x0, method="COBYLA", options={"maxiter": 300, "tol": 1e-6})
        evals.append(n[0]); fin.append(res.fun)
    print(f"  referencia |{format(k, '02b')}>: E inicial media {np.mean(e0):+.4f} | evaluaciones medias {np.mean(evals):5.1f} | E final: media {np.mean(fin):+.6f}, peor {max(fin):+.6f} | alcanza lambda_min (brecha < 1e-4) en {np.mean(np.array(fin) - lam[0] < 1e-4):.0%} de los inicios")
