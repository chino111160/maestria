"""Paso 31: ejemplos y aplicaciones (curso IBM 'Variational algorithm design', Leccion 7 'Examples and applications').

Pagina leida completa (41 934 caracteres, con codigo y salidas de texto; sin imagenes). Se verifica con simulacion exacta:
  1. Espectros y autoestados de O1 = 2II - 2XX + 3YY - 3ZZ y O2 = 2II - 3XX + 2YY - 4ZZ tal como los da la pagina.
  2. VQE a mano: nfev con COBYLA (pagina: 103), con estado de referencia H+CX (127), puntos iniciales (108, 107), BFGS (117);
     y si el punto inicial «cerca del optimo» reduce de verdad las evaluaciones (estadistica con 30 inicios).
  3. VQD sobre O2 (betas 50, 60, 40, x0 = unos): lo que la pagina llama «eigenvalues» son valores del COSTE (con penalizacion),
     no energias; se compara con las energias reales de los estados y con -7, 3, 5, 7. Y con betas = 1.
  4. H2: espectro del hamiltoniano de 2 qubits, VQE y VQD (betas 33) y la advertencia sobre el estado base impreciso.
  5. Max-cut: el hamiltoniano de la pagina tiene coeficientes 1 y el desplazamiento es -2.5; se comprueba si «eigenvalue + offset»
     es el corte maximo, y se mira el bitstring mas probable de QAOA reps=2.
"""
import itertools
import sys
import warnings

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QAOAAnsatz, TwoLocal, efficient_su2
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")


def ev(circ, t, H):
    return Statevector(circ.assign_parameters(t)).expectation_value(H).real


O1 = SparsePauliOp.from_list([("II", 2), ("XX", -2), ("YY", 3), ("ZZ", -3)])
O2 = SparsePauliOp.from_list([("II", 2), ("XX", -3), ("YY", 2), ("ZZ", -4)])
s2 = 1 / np.sqrt(2)
states = {
    "00+11": s2 * np.array([1, 0, 0, 1]), "00-11": s2 * np.array([1, 0, 0, -1]),
    "01-10": s2 * np.array([0, 1, -1, 0]), "01+10": s2 * np.array([0, 1, 1, 0]),
}

print("== 1. Espectros y autoestados de la pagina ==")
for nombre, O in (("O1", O1), ("O2", O2)):
    print(f"  {nombre}: autovalores {np.round(np.linalg.eigvalsh(O.to_matrix()), 6)}")
    M = O.to_matrix()
    # qiskit: el qubit 0 es el de la derecha; la etiqueta "01" es q1=0,q0=1 -> indice 1
    print("    energia de cada estado de la pagina: " + ", ".join(f"{k}: {np.real(np.vdot(v, M @ v)):+.3f}" for k, v in states.items()))

print("\n== 2. VQE a mano ==")
ref = QuantumCircuit(2); ref.x(0)
vf = TwoLocal(2, rotation_blocks=["rz", "ry"], entanglement_blocks="cx", entanglement="linear", reps=1)
raw = ref.compose(vf)
hc = QuantumCircuit(2); hc.h(0); hc.cx(0, 1)
refans = vf.compose(hc, front=True)
lam0 = np.linalg.eigvalsh(O1.to_matrix())[0]


def run(circ, x0, method="COBYLA", **kw):
    c = [0]

    def f(t):
        c[0] += 1
        return ev(circ, t, O1)

    r = minimize(f, np.asarray(x0, float), method=method, **kw)
    return r.fun, c[0]


fun, nf = run(raw, np.ones(8), options={"maxiter": 1000})
print(f"  sin referencia, x0 = unos: fun = {fun:.9f}, nfev = {nf} (pagina 103); error % = {100 * abs((fun - lam0) / lam0):.2e} (pagina 2.74e-08)")
print(f"  energia con la referencia H+CX y todos los parametros 0: {ev(refans, np.zeros(8), O1):+.6f}")
fun, nf = run(refans, np.ones(8))
print(f"  con referencia H+CX, x0 = unos: fun = {fun:.9f}, nfev = {nf} (pagina 127)")
for nombre, x0 in (("(0,0,0,0,6,0,0,0)", [0, 0, 0, 0, 6, 0, 0, 0]), ("seises", 6 * np.ones(8))):
    fun, nf = run(raw, x0)
    print(f"  punto inicial {nombre}: nfev = {nf} (pagina: 108 y 107)")
fun, nf = run(raw, 6 * np.ones(8), method="BFGS")
print(f"  BFGS desde seises: nfev = {nf} (pagina 117)")
cerca, lejos = [], []
th_ref = np.zeros(8)
for s in range(30):
    r = np.random.default_rng(s)
    cerca.append(run(refans, r.normal(0, 0.1, 8))[1])
    lejos.append(run(refans, r.uniform(0, 2 * np.pi, 8))[1])
print(f"  con la referencia H+CX (optimo en 0): nfev medio desde puntos cercanos a 0 = {np.mean(cerca):.0f}; desde puntos al azar = {np.mean(lejos):.0f} (30 inicios)")

print("\n== 3. VQD sobre O2 ==")
ansv = TwoLocal(2, rotation_blocks=["ry", "rz"], entanglement_blocks="cz", reps=1)
lam2 = np.linalg.eigvalsh(O2.to_matrix())


def vqd(H, betas, x0, k, maxiter=200, tol=None, shots=None, seed=0):
    rng = np.random.default_rng(seed)
    prev, costs, ens = [], [], []
    for step in range(1, k + 1):
        def cost(t):
            a = Statevector(ansv.assign_parameters(t))
            e = a.expectation_value(H).real
            tot = 0.0
            for i, p in enumerate(prev):
                ov = abs(np.vdot(a.data, Statevector(ansv.assign_parameters(p)).data)) ** 2
                if shots:
                    ov = rng.binomial(shots, min(max(ov, 0), 1)) / shots
                tot += betas[i] * ov
            return e + tot

        opts = {"maxiter": maxiter}
        if tol:
            opts["tol"] = tol
        r = minimize(cost, np.array(x0, float), method="COBYLA", options=opts)
        prev.append(r.x)
        costs.append(r.fun)
        ens.append(ev(ansv, r.x, H))
    return np.array(costs), np.array(ens)


c, e = vqd(O2, [50, 60, 40], np.ones(8), 4, tol=1e-6, shots=4092)
print(f"  betas = (50, 60, 40), x0 = unos, 4092 disparos en el solapamiento (como la pagina):")
print(f"    valores de coste (lo que la pagina llama eigenvalues): {np.round(c, 4)} (pagina: -7.0, 3.699, 4.731, 7.008)")
print(f"    energias reales de esos estados:                       {np.round(e, 4)}   exacto: {lam2}")
c, e = vqd(O2, [50, 60, 40], np.ones(8), 4, tol=1e-6)
print(f"  mismo, con solapamiento exacto:   coste {np.round(c, 4)} | energias {np.round(e, 4)}")
c, e = vqd(O2, np.ones(3), np.zeros(8), 4, tol=0.01)
print(f"  betas = 1, x0 = ceros, tol 0.01: coste {np.round(c, 4)} (pagina: -7.00, -1.515, -0.510, 0.491) | energias {np.round(e, 4)}")

print("\n== 4. H2 ==")
H2 = SparsePauliOp.from_list([("II", -1.052373245772859), ("IZ", 0.39793742484318045), ("ZI", -0.39793742484318045),
                              ("ZZ", -0.01128010425623538), ("XX", 0.18093119978423156)])
lh = np.linalg.eigvalsh(H2.to_matrix())
print(f"  espectro exacto: {np.round(lh, 6)} (pagina: VQE -1.857275; VQD -1.857267 y -1.032287)")
chem = efficient_su2(2)
print(f"  efficient_su2(2): {chem.num_parameters} parametros")
c = [0]


def fh(t):
    c[0] += 1
    return ev(chem, t, H2)


r = minimize(fh, np.ones(chem.num_parameters), method="COBYLA")
print(f"  VQE con efficient_su2 desde unos: {r.fun:.6f}, nfev = {c[0]} (pagina 242)")
x0h = [1.164, -0.2438, 9.358e-4, 0.06745, 1.990, 0.0981, 0.6154, 0.5454]
c1, e1 = vqd(H2, [33, 33], x0h, 2, maxiter=2000, tol=1e-3)
print(f"  VQD (betas 33, x0 de la pagina): coste {np.round(c1, 6)}")
print("  Estado base impreciso -> excitado mal ortogonalizado (la advertencia de la pagina):")
for mi in (5, 15, 40, 2000):
    cc, ee = vqd(H2, [33, 33], np.random.default_rng(3).uniform(0, 2 * np.pi, 8), 2, maxiter=mi, tol=1e-3)
    print(f"    maxiter = {mi:4d}: energias {np.round(ee, 4)}")

print("\n== 5. Max-cut ==")
edges = [(0, 1), (0, 2), (0, 3), (1, 2), (2, 3)]
hamil = SparsePauliOp.from_list([("IIZZ", 1), ("IZIZ", 1), ("IZZI", 1), ("ZIIZ", 1), ("ZZII", 1)])
offset = -sum(1.0 for _ in edges) / 2
lh_ = np.linalg.eigvalsh(hamil.to_matrix())
cortes = {z: sum(z[a] != z[b] for a, b in edges) for z in itertools.product([0, 1], repeat=4)}
print(f"  corte maximo = {max(cortes.values())}; offset = {offset}")
print(f"  H de la pagina (coef 1): minimo {lh_[0]:+.1f}; minimo + offset = {lh_[0] + offset:+.1f} (no es -corte maximo = {-max(cortes.values())})")
Hh = SparsePauliOp.from_list([(k, 0.5) for k in ("IIZZ", "IZIZ", "IZZI", "ZIIZ", "ZZII")])
print(f"  con coef w/2 = 0.5: minimo {np.linalg.eigvalsh(Hh.to_matrix())[0]:+.1f}; + offset = {np.linalg.eigvalsh(Hh.to_matrix())[0] + offset:+.1f} = -corte maximo")
qa = QAOAAnsatz(hamil, reps=2)
best = None
for s in range(10):
    r = minimize(lambda t: ev(qa, t, hamil), 2 * np.pi * np.random.default_rng(s).random(4), method="COBYLA")
    if best is None or r.fun < best.fun:
        best = r
print(f"  QAOA reps=2 con H coef 1: mejor {best.fun:.4f} (pagina -2.585287); 'eigenvalue + offset' = {best.fun + offset:.4f} (pagina -5.0853)")
probs = Statevector(qa.assign_parameters(best.x)).probabilities_dict()
top = sorted(probs.items(), key=lambda kv: -kv[1])[:4]
print("  bitstrings mas probables (qubit 0 a la derecha) -> corte de cada uno:")
for b, p in top:
    x = tuple(int(y) for y in reversed(b))
    print(f"    {b}: p = {p:.3f}, corte = {cortes[x]}")
p_opt = sum(p for b, p in probs.items() if cortes[tuple(int(y) for y in reversed(b))] == 4)
print(f"  probabilidad total de bitstrings con corte 4: {p_opt:.3f} (azar: {sum(1 for v in cortes.values() if v == 4) / 16:.3f})")
