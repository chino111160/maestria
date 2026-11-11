"""Paso 33: VQE (curso IBM 'Quantum diagonalization algorithms', Leccion 2 'Variational quantum eigensolver').

Pagina leida completa (43 758 caracteres, con codigo y salidas de texto; sin imagenes). Se verifica:
  1. Hamiltoniano de H2 de 4 qubits (15 terminos): matriz 16x16 y energia fundamental (-1.1459778); grupos que conmutan qubit a qubit.
  2. Ejercicio de la pagina: minimo de grupos de medida simultanea para IIXX, IIXZ, IIZZ, IZXZ, IXXZ, ZZXZ, XZXZ, ZIXZ, ZZZZ, XXXX.
  3. Hamiltoniano de 2 qubits de la seccion 3.1 ('YZ', 'ZI', 'ZZ', 'XX'): la energia fundamental que da la pagina (-0.7029),
     el numero de parametros de efficient_su2(h, rz, y; circular; reps=1), y si el ansatz alcanza el fundamental.
  4. 'Con 4 qubits y 3 repeticiones efficient_su2 da 16 parametros'.
  5. COBYLA con 50 iteraciones y ruido de muestreo de 10 000 disparos (como en el hardware de la pagina, pero solo ruido de disparo).
  6. Error de muestreo ~ 1/sqrt(M): coste en disparos M ~ 1/eps^2 (frente a O(1/eps) de QPE, que no se simula).
  7. Principio variacional con estados al azar.
"""
import sys
import warnings

import numpy as np
from qiskit.circuit.library import efficient_su2
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")

print("== 1. H2 de 4 qubits ==")
labels = ["IIII", "IIIZ", "IZII", "IIZI", "ZIII", "IZIZ", "IIZZ", "ZIIZ", "IZZI", "ZZII", "ZIZI", "YYYY", "XXYY", "YYXX", "XXXX"]
coeffs = [-0.09820182, -0.1740751, -0.1740751, 0.2242933, 0.2242933, 0.16891402, 0.1210099, 0.16631441, 0.16631441, 0.1210099, 0.17504456,
          0.04530451, 0.04530451, 0.04530451, 0.04530451]
H4 = SparsePauliOp(labels, coeffs=np.array(coeffs, dtype=complex))
w = np.linalg.eigvalsh(H4.to_matrix())
print(f"  terminos: {len(labels)}; matriz {H4.to_matrix().shape}; energia fundamental = {w[0]:.10f} (pagina -1.1459778447627311)")
grp = H4.group_commuting(qubit_wise=True)
print(f"  grupos de Paulis que conmutan qubit a qubit: {len(grp)} -> {[len(g) for g in grp]}")
grp2 = H4.group_commuting(qubit_wise=False)
print(f"  grupos si se admite conmutacion general: {len(grp2)}")

print("\n== 2. Ejercicio de agrupacion ==")
ej = SparsePauliOp.from_list([(s, 1) for s in ["IIXX", "IIXZ", "IIZZ", "IZXZ", "IXXZ", "ZZXZ", "XZXZ", "ZIXZ", "ZZZZ", "XXXX"]])
print(f"  grupos qubit a qubit (voraz de Qiskit): {len(ej.group_commuting(qubit_wise=True))}")
import itertools


def qwc(a, b):
    return all(x == "I" or y == "I" or x == y for x, y in zip(a, b))


terms = [str(p) for p in ej.paulis]
best = len(terms)
for k in range(1, len(terms) + 1):
    ok = False
    for assign in itertools.product(range(k), repeat=len(terms)):
        if assign[0] != 0:
            continue
        if all(qwc(terms[i], terms[j]) for i in range(len(terms)) for j in range(i) if assign[i] == assign[j]):
            ok = True
            break
    if ok:
        best = k
        break
print(f"  minimo exacto de grupos QWC (busqueda exhaustiva): {best}")

print("\n== 3. Hamiltoniano de la seccion 3.1 ==")
for nombre, lista in (("tal como esta en la pagina (YZ)", [("YZ", 0.3980), ("ZI", -0.3980), ("ZZ", -0.0113), ("XX", 0.1810)]),
                      ("con IZ en lugar de YZ", [("IZ", 0.3980), ("ZI", -0.3980), ("ZZ", -0.0113), ("XX", 0.1810)])):
    Hh = SparsePauliOp.from_list(lista)
    print(f"  {nombre}: energia fundamental = {np.linalg.eigvalsh(Hh.to_matrix())[0]:.6f} (pagina -0.702930394459531)")
Hh = SparsePauliOp.from_list([("YZ", 0.3980), ("ZI", -0.3980), ("ZZ", -0.0113), ("XX", 0.1810)])
lam0 = np.linalg.eigvalsh(Hh.to_matrix())[0]
ans = efficient_su2(2, su2_gates=["h", "rz", "y"], entanglement="circular", reps=1)
print(f"  efficient_su2(2, [h, rz, y], circular, reps=1): {ans.num_parameters} parametros (pagina 4)")
est = StatevectorEstimator()
f = lambda t: float(est.run([(ans, Hh, t)]).result()[0].data.evs)
best = min(minimize(f, np.random.default_rng(s).uniform(0, 2 * np.pi, ans.num_parameters), method="COBYLA", options={"maxiter": 500}).fun for s in range(30))
print(f"  mejor energia alcanzable por el ansatz (30 inicios, exacto) = {best:.6f}; fundamental = {lam0:.6f}; brecha = {best - lam0:.2e}")
vals = [f(np.random.default_rng(s).uniform(0, 2 * np.pi, 4)) for s in range(2000)]
print(f"  coste con 2000 parametros al azar: min {min(vals):+.4f}, max {max(vals):+.4f}")

print("\n== 4. Parametros de efficient_su2 en 2 y 4 qubits (reps por defecto) ==")
print(f"  2 qubits: {efficient_su2(2).num_parameters}; 4 qubits: {efficient_su2(4).num_parameters} (la pagina dice 16 para 4 qubits con 3 reps)")

print("\n== 5. COBYLA con ruido de disparo (10 000 disparos), maxiter 50 ==")
estn = StatevectorEstimator(default_precision=1 / np.sqrt(10000), seed=33)
fn = lambda t: float(estn.run([(ans, Hh, t)]).result()[0].data.evs)
res = []
for s in range(20):
    x0 = 2 * np.pi * np.random.default_rng(s).random(4)
    r = minimize(fn, x0, method="COBYLA", options={"maxiter": 50})
    res.append((r.nfev, f(r.x)))
print(f"  energia exacta al final: media {np.mean([e for _, e in res]):+.4f}, mejor {min(e for _, e in res):+.4f}, peor {max(e for _, e in res):+.4f} | nfev medio {np.mean([n for n, _ in res]):.0f}")
print(f"  (la pagina, en hardware: -0.533 con 39 evaluaciones; fundamental {lam0:.4f})")

print("\n== 6. Error de muestreo y coste en disparos ==")
psi_c = efficient_su2(2, su2_gates=["h", "rz", "y"], entanglement="circular", reps=1).assign_parameters([0.7, 1.1, 2.0, 0.3])
ex = Statevector(psi_c).expectation_value(Hh).real
for M in (100, 1000, 10000, 100000):
    errs = []
    for s in range(40):
        e = StatevectorEstimator(default_precision=1 / np.sqrt(M), seed=s)
        errs.append(abs(float(e.run([(psi_c, Hh)]).result()[0].data.evs) - ex))
    print(f"  M = {M:6d}: error medio {np.mean(errs):.4f}; error * sqrt(M) = {np.mean(errs) * np.sqrt(M):.3f}")

print("\n== 7. Principio variacional ==")
rng = np.random.default_rng(7)
Hm = H4.to_matrix()
E = []
for _ in range(100000):
    v = rng.normal(size=16) + 1j * rng.normal(size=16)
    v /= np.linalg.norm(v)
    E.append(np.real(np.vdot(v, Hm @ v)))
print(f"  100 000 estados al azar de 4 qubits: min <H> = {min(E):.4f} >= E0 = {w[0]:.4f}: {min(E) >= w[0]}")
