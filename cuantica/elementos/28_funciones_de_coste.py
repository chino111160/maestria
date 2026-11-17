"""Paso 28: funciones de coste (curso IBM 'Variational algorithm design', Leccion 4 'Cost functions').

Pagina leida completa con el navegador integrado. Se verifica:
  1. Sampler frente a Estimator: <+|(2X - Z)|+> = 2; error de muestreo ~ 1/sqrt(N).
  2. Circuitos auxiliares V_k: V^dagger Z V = X (H), Y (S^dagger y luego H), Z (I).
  3. Descomposicion en 4^n Paulis y reconstruccion; cuantos terminos tiene una matriz al azar frente a una cadena de Ising.
  4. Sum_j p_kj lambda_kj = <P_k> con las probabilidades de la base rotada.
  5. Coste de VQE de la pagina (TwoLocal rz, ry, cx lineal, reps=1; observable XX - 3YY): rango y minimo alcanzable.
  6. Max-cut -> observable: C(z) = sum (1 - z_i z_j)/2; offset; y el rango del coste inicial 1.473 de la pagina.
  7. Circuito de la seccion de error suppression (X, H, CP(theta), H; observable ZZ): curva ideal 2 sin^2(theta/2) - 1.
"""
import itertools
import sys
import warnings

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.circuit.library import QAOAAnsatz, TwoLocal
from qiskit.primitives import StatevectorEstimator, StatevectorSampler
from qiskit.quantum_info import Operator, SparsePauliOp, Statevector
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")

print("== 1. Sampler frente a Estimator: <+|(2X - Z)|+> ==")
plus = QuantumCircuit(1); plus.h(0)
H1 = SparsePauliOp.from_list([("X", 2.0), ("Z", -1.0)])
exacto = Statevector(plus).expectation_value(H1).real
est = StatevectorEstimator().run([(plus, H1)]).result()[0].data.evs
print(f"  teorico = {exacto:.5f} | Estimator = {float(est):.5f}")
for N in (100, 1000, 10_000, 100_000):
    errs = []
    for s in range(20):
        # X: medir tras H; Z: medir directo
        cx = plus.copy(); cx.h(0); cx.measure_all()
        cz = plus.copy(); cz.measure_all()
        sam = StatevectorSampler(seed=s)
        r = sam.run([cx, cz], shots=N).result()
        px = r[0].data.meas.get_counts(); pz = r[1].data.meas.get_counts()
        ex = (px.get("0", 0) - px.get("1", 0)) / N
        ez = (pz.get("0", 0) - pz.get("1", 0)) / N
        errs.append(abs(2 * ex - ez - exacto))
    print(f"  N = {N:6d}: error medio {np.mean(errs):.4f} (referencia 1/sqrt(N) = {1/np.sqrt(N):.4f})")

print("\n== 2. Circuitos auxiliares V_k ==")
X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.array([[1, 0], [0, -1]])
for nombre, P, build in (("X", X, lambda q: q.h(0)), ("Y", Y, lambda q: (q.sdg(0), q.h(0))), ("Z", Z, lambda q: None)):
    q = QuantumCircuit(1); build(q)
    V = Operator(q).data
    print(f"  {nombre}: V^dagger Z V == {nombre}: {np.allclose(V.conj().T @ Z @ V, P)}")

print("\n== 3. Descomposicion en Paulis ==")
rng = np.random.default_rng(28)
for n in (1, 2, 3, 4):
    A = rng.normal(size=(2 ** n, 2 ** n)) + 1j * rng.normal(size=(2 ** n, 2 ** n))
    A = (A + A.conj().T) / 2
    op = SparsePauliOp.from_operator(A)
    ising = SparsePauliOp.from_sparse_list(
        [("ZZ", [i, i + 1], 1.0) for i in range(n - 1)] + [("X", [i], 0.5) for i in range(n)], num_qubits=n).simplify()
    print(f"  n = {n}: hermitiana al azar -> {len(op)} de {4 ** n} Paulis, reconstruccion {np.allclose(op.to_matrix(), A)} | cadena de Ising -> {len(ising)} terminos")

print("\n== 4. Sum_j p_kj lambda_kj = <P_k> ==")
psi = rng.normal(size=4) + 1j * rng.normal(size=4); psi /= np.linalg.norm(psi)
sv = Statevector(psi)
for P in ("XX", "YZ", "ZY", "XY"):
    ev = sv.expectation_value(SparsePauliOp(P)).real
    qc = QuantumCircuit(2)
    for i, ch in enumerate(reversed(P)):
        if ch == "X": qc.h(i)
        elif ch == "Y": qc.sdg(i); qc.h(i)
    probs = sv.evolve(qc).probabilities()
    lam = np.array([np.prod([(-1) ** ((k >> i) & 1) for i in range(2)]) for k in range(4)])
    print(f"  {P}: <P> = {ev:+.6f} | sum p lambda = {probs @ lam:+.6f}")

print("\n== 5. Coste de VQE de la pagina: XX - 3YY, TwoLocal(rz, ry, cx lineal, reps=1) ==")
obs = SparsePauliOp.from_list([("XX", 1.0), ("YY", -3.0)])
print(f"  espectro de XX - 3YY: {np.round(np.linalg.eigvalsh(obs.to_matrix()), 4)}")
ans = TwoLocal(2, ["rz", "ry"], "cx", entanglement="linear", reps=1)
print(f"  parametros del ansatz: {ans.num_parameters}")
f = lambda t: Statevector(ans.assign_parameters(t)).expectation_value(obs).real
vals = [f(np.random.default_rng(s).uniform(0, 2 * np.pi, ans.num_parameters)) for s in range(2000)]
print(f"  coste con 2000 parametros al azar: min {min(vals):+.3f}, max {max(vals):+.3f}, medio {np.mean(vals):+.3f} (la pagina muestra -0.587 con un conjunto aleatorio)")
mejor = min(minimize(f, np.random.default_rng(s).uniform(0, 2 * np.pi, 8), method="COBYLA", options={"maxiter": 400}).fun for s in range(10))
print(f"  minimo con COBYLA (10 inicios) = {mejor:+.5f}")

print("\n== 6. Max-cut -> observable ==")
edges = [(0, 1), (0, 2), (0, 3), (1, 2), (2, 3)]
cortes = {z: sum(z[a] != z[b] for a, b in edges) for z in itertools.product([0, 1], repeat=4)}
print(f"  corte maximo del grafo = {max(cortes.values())}")
zz = {"ZZII": (3, 2), "IZZI": (2, 1), "ZIIZ": (3, 0), "IZIZ": (2, 0), "IIZZ": (1, 0)}
for coef in (1.0, 0.5):
    Hc = SparsePauliOp.from_list([(k, coef) for k in zz])
    lam = np.linalg.eigvalsh(Hc.to_matrix())
    # C = sum (1 - z_i z_j)/2 = 2.5 - 0.5 sum ZZ  => con coef 0.5 el offset -2.5 da C = -(H + offset)
    print(f"  coef = {coef}: espectro [{lam[0]:.2f}, {lam[-1]:.2f}]; -(min H + offset(-2.5)) = {-(lam[0] - 2.5):.2f}; corte maximo con coef 0.5 = {2.5 - 0.5 * (-3):.1f}")
Hc = SparsePauliOp.from_list([(k, 1.0) for k in zz])
qa = QAOAAnsatz(Hc, reps=2)
vals = [Statevector(qa.assign_parameters(np.random.default_rng(s).uniform(0, np.pi, qa.num_parameters))).expectation_value(Hc).real for s in range(500)]
print(f"  QAOA reps=2 con parametros al azar: min {min(vals):+.3f}, max {max(vals):+.3f}, medio {np.mean(vals):+.3f} (la pagina muestra 1.473)")

print("\n== 7. Circuito X, H, CP(theta), H con observable ZZ ==")
th = Parameter("theta")
qc = QuantumCircuit(2); qc.x(1); qc.h(0); qc.cp(th, 0, 1); qc.h(0)
ZZ = SparsePauliOp("ZZ")
fases = np.linspace(0, 2 * np.pi, 50)
ev = np.array([Statevector(qc.assign_parameters([p])).expectation_value(ZZ).real for p in fases])
print(f"  max |<ZZ> - (2 sin^2(theta/2) - 1)| = {np.max(np.abs(ev - (2 * np.sin(fases / 2) ** 2 - 1))):.2e}")
print(f"  si en cambio se compara con -cos(theta): {np.max(np.abs(ev + np.cos(fases))):.2e}")
