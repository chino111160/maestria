"""Paso 29: bucles de optimizacion (curso IBM 'Variational algorithm design', Leccion 5 'Optimization loops').

Se verifica:
  1. Los tres ejemplos de la pagina (SLSQP, BFGS, COBYLA desde x0 = unos; XX - 3YY; X en el qubit 0 + TwoLocal rz,ry,cx, reps=1).
  2. Optimos locales: tasa de exito desde muchos inicios al azar (local) frente a differential_evolution (global) y coste en evaluaciones.
  3. «Bootstrapping»: global grueso + refinado local frente a local solo.
  4. Barren plateaus: varianza del gradiente (diferencia finita analitica) frente al numero de qubits, con coste local (Z_0) y global (Z...Z),
     ansatz de Pauli aleatorio y efficient_su2 con profundidad ~ n [comparacion PROPIA de la afirmacion de la pagina].
  5. «COBYLA menos afectado por barren plateaus»: se mide cuantos pasos de COBYLA/BFGS hacen falta en una meseta.
"""
import sys
import warnings

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import TwoLocal, efficient_su2
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import differential_evolution, minimize

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")

obs = SparsePauliOp.from_list([("XX", 1), ("YY", -3)])
ref = QuantumCircuit(2); ref.x(0)
ans = ref.compose(TwoLocal(2, rotation_blocks=["rz", "ry"], entanglement_blocks="cx", entanglement="linear", reps=1))
cnt = [0]


def cost(t):
    cnt[0] += 1
    return Statevector(ans.assign_parameters(t)).expectation_value(obs).real


print("== 1. Ejemplos de la pagina (x0 = unos) ==")
for m in ("SLSQP", "BFGS", "COBYLA"):
    cnt[0] = 0
    r = minimize(cost, np.ones(8), method=m)
    print(f"  {m:7s}: fun = {r.fun:+.10f} | nfev (mio) = {cnt[0]:3d} | pagina: SLSQP -3.99999999645 (112), BFGS -3.99999999999970 (144), COBYLA -3.9999999734 (137)")

print("\n== 2. Local frente a global ==")
for m in ("SLSQP", "BFGS", "COBYLA"):
    fs, ev = [], []
    for s in range(60):
        cnt[0] = 0
        x0 = np.random.default_rng(s).uniform(0, 2 * np.pi, 8)
        fs.append(minimize(cost, x0, method=m).fun); ev.append(cnt[0])
    fs = np.array(fs)
    print(f"  {m:7s}: {np.mean(fs < -3.99):.0%} de 60 inicios llegan a -4 | peor {fs.max():+.3f} | evaluaciones medias {np.mean(ev):.0f}")
fs, ev = [], []
for s in range(5):
    cnt[0] = 0
    r = differential_evolution(cost, [(0, 2 * np.pi)] * 8, seed=s, tol=1e-8, maxiter=300, polish=False)
    fs.append(r.fun); ev.append(cnt[0])
print(f"  differential_evolution (global): mejor por semilla {np.round(fs, 4)} | evaluaciones medias {np.mean(ev):.0f}")

print("\n== 3. Bootstrapping: global grueso + refinado local ==")
cnt[0] = 0
g = differential_evolution(cost, [(0, 2 * np.pi)] * 8, seed=0, maxiter=15, tol=1e-2, polish=False)
n_g = cnt[0]
r = minimize(cost, g.x, method="BFGS")
print(f"  global grueso: {g.fun:+.4f} en {n_g} evaluaciones; refinado BFGS: {r.fun:+.10f} en {cnt[0] - n_g} evaluaciones mas")

print("\n== 4. Barren plateaus (comparacion propia) ==")
rng = np.random.default_rng(29)


def var_grad(n, coste, capas, trials=60):
    H = SparsePauliOp("I" * (n - 1) + "Z") if coste == "local" else SparsePauliOp("Z" * n)
    qc = efficient_su2(n, su2_gates=["ry", "rz"], entanglement="linear", reps=capas)
    gs = []
    for _ in range(trials):
        t = rng.uniform(0, 2 * np.pi, qc.num_parameters)
        k = 0  # derivada respecto del primer parametro por la regla del desplazamiento (exacta para rotaciones)
        tp, tm = t.copy(), t.copy(); tp[k] += np.pi / 2; tm[k] -= np.pi / 2
        f = lambda x: Statevector(qc.assign_parameters(x)).expectation_value(H).real
        gs.append((f(tp) - f(tm)) / 2)
    return np.var(gs)


print("  Varianza de dC/dtheta_0 con efficient_su2 (ry, rz) y capas = n:")
print("    n   coste local   coste global")
for n in (2, 4, 6, 8, 10):
    print(f"   {n:2d}   {var_grad(n, 'local', n):.3e}   {var_grad(n, 'global', n):.3e}")

print("\n== 5. Una meseta: ¿ayuda COBYLA? ==")
n = 8
H = SparsePauliOp("Z" * n)
qc = efficient_su2(n, su2_gates=["ry", "rz"], entanglement="linear", reps=n)
f = lambda x: Statevector(qc.assign_parameters(x)).expectation_value(H).real
res = {}
for m in ("BFGS", "COBYLA"):
    fin = []
    for s in range(5):
        x0 = np.random.default_rng(s).uniform(0, 2 * np.pi, qc.num_parameters)
        r = minimize(f, x0, method=m, options={"maxiter": 300} if m == "COBYLA" else {"maxiter": 30})
        fin.append((f(x0), r.fun))
    res[m] = fin
    print(f"  {m:6s}: (coste inicial -> final) " + ", ".join(f"{a:+.3f}->{b:+.3f}" for a, b in fin))
