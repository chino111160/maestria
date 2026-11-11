"""Paso 30: instancias y extensiones (curso IBM 'Variational algorithm design', Leccion 6 'Instances and extensions').

Pagina leida completa con el navegador integrado (30 387 caracteres con codigo y salidas de texto; sin imagenes).
Se verifica, con simulacion exacta (Statevector):
  1. VQE con O = 2II - 2XX + 3YY - 3ZZ: espectro, minimo con COBYLA desde unos (pagina: -5.99999998, 136 evaluaciones).
  2. SSVQE: C = sum w_j <psi_j|H|psi_j>, w_0 > w_1 > ...; ortogonalidad conservada por U_V; que se obtienen los k primeros autovalores.
  3. VQD con la funcion de coste de la pagina (betas = 33, x0 = ceros, COBYLA maxiter 200; pagina: -6.00, 4.02, 5.61).
  4. VQD: beta pequeno frente a grande (condicion beta > lambda_1 - lambda_0).
  5. QSR: el coste es un polinomio trigonometrico de grado 1 en cada parametro; T = (2S+1)^n muestras; sobre/submuestreo con ruido.
"""
import itertools
import sys
import warnings

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import TwoLocal
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore")

obs = SparsePauliOp.from_list([("II", 2), ("XX", -2), ("YY", 3), ("ZZ", -3)])
Hm = obs.to_matrix()
lam = np.linalg.eigvalsh(Hm)
ref = QuantumCircuit(2); ref.x(0)
vf = TwoLocal(2, rotation_blocks=["rz", "ry"], entanglement_blocks="cx", entanglement="linear", reps=1)
ans = ref.compose(vf)


def energia(t, circ=ans):
    return Statevector(circ.assign_parameters(t)).expectation_value(obs).real


print("== 1. VQE ==")
print(f"  espectro de O = 2II - 2XX + 3YY - 3ZZ: {np.round(lam, 6)}")
n = [0]


def f1(t):
    n[0] += 1
    return energia(t)


r = minimize(f1, np.ones(8), method="COBYLA")
print(f"  COBYLA desde unos: fun = {r.fun:.9f} | evaluaciones = {n[0]} (pagina: -5.999999982, 136)")

print("\n== 2. SSVQE ==")
base = [QuantumCircuit(2), QuantumCircuit(2), QuantumCircuit(2)]
base[1].x(0)       # |01>
base[2].x(1)       # |10>
vf2 = TwoLocal(2, rotation_blocks=["ry", "rz"], entanglement_blocks="cz", reps=1)
circs = [b.compose(vf2) for b in base]
# ortogonalidad conservada
th = np.random.default_rng(1).uniform(0, 2 * np.pi, vf2.num_parameters)
sts = [Statevector(c.assign_parameters(th)).data for c in circs]
G = np.array([[np.vdot(a, b) for b in sts] for a in sts])
print(f"  matriz de solapamientos con parametros al azar == I: {np.allclose(G, np.eye(3))}")
w = np.array([4.0, 2.0, 1.0])


def csv(t):
    return sum(wj * Statevector(c.assign_parameters(t)).expectation_value(obs).real for wj, c in zip(w, circs))


best = None
for s in range(10):
    r = minimize(csv, np.random.default_rng(s).uniform(0, 2 * np.pi, vf2.num_parameters), method="COBYLA", options={"maxiter": 800})
    if best is None or r.fun < best.fun:
        best = r
es = sorted(Statevector(c.assign_parameters(best.x)).expectation_value(obs).real for c in circs)
print(f"  energias de los 3 estados: {np.round(es, 4)} | tres menores exactos: {np.round(lam[:3], 4)} | pesos {w}")

print("\n== 3. VQD de la pagina ==")
ansv = TwoLocal(2, rotation_blocks=["ry", "rz"], entanglement_blocks="cz", reps=1)


def overlap(t, prev):
    a = Statevector(ansv.assign_parameters(t)).data
    return abs(np.vdot(a, Statevector(ansv.assign_parameters(prev)).data)) ** 2


def vqd(betas, x0_fn, seeds=1, k=3, maxiter=200):
    prev, out, nfs = [], [], []
    for step in range(1, k + 1):
        best = None
        for s in range(seeds):
            c = [0]

            def cost(t):
                c[0] += 1
                e = Statevector(ansv.assign_parameters(t)).expectation_value(obs).real
                return e + sum(betas[i] * overlap(t, p) for i, p in enumerate(prev))

            r = minimize(cost, x0_fn(s), method="COBYLA", options={"maxiter": maxiter})
            if best is None or r.fun < best[0].fun:
                best = (r, c[0])
        prev.append(best[0].x)
        e = Statevector(ansv.assign_parameters(best[0].x)).expectation_value(obs).real
        out.append(e); nfs.append(best[1])
    return out, nfs


out, nfs = vqd([33, 33, 33], lambda s: np.zeros(8))
print(f"  x0 = ceros, beta = 33: energias {np.round(out, 4)} | evaluaciones {nfs} (pagina: -6.00, 4.02, 5.61; 131, 110, 90)")
print(f"  espectro exacto: {np.round(lam, 4)} (el 4 esta doblemente degenerado)")
out, nfs = vqd([33, 33, 33], lambda s: np.random.default_rng(s).uniform(0, 2 * np.pi, 8), seeds=10)
print(f"  10 inicios al azar por paso: energias {np.round(out, 4)}")

print("\n== 4. Efecto de beta ==")
for b in (1.0, 5.0, 10.5, 33.0):
    out, _ = vqd([b, b, b], lambda s: np.random.default_rng(s).uniform(0, 2 * np.pi, 8), seeds=10)
    print(f"  beta = {b:5.1f}: energias {np.round(out, 4)}")
print(f"  lambda_1 - lambda_0 = {lam[1] - lam[0]:.1f}")

print("\n== 5. QSR ==")
# coste como funcion de 4 parametros libres (los otros 4 fijos)
rng = np.random.default_rng(30)
fijos = rng.uniform(0, 2 * np.pi, 8)
libres = [0, 1, 2, 3]


def C(p):
    t = fijos.copy(); t[libres] = p
    return energia(t)


def basis(p):  # [1, cos, sin] por parametro, producto tensorial
    out = np.ones(1)
    for x in p:
        out = np.kron(out, np.array([1.0, np.cos(x), np.sin(x)]))
    return out


# a) malla de 3^4 puntos equiespaciados: el ajuste es exacto?
grid = np.array(list(itertools.product(*[np.arange(3) * 2 * np.pi / 3] * 4)))
F = np.array([basis(p) for p in grid])
a = np.linalg.solve(F, np.array([C(p) for p in grid]))
test = rng.uniform(0, 2 * np.pi, (200, 4))
err = max(abs(basis(p) @ a - C(p)) for p in test)
print(f"  grado 1 por parametro: T = 3^4 = {len(grid)} muestras; error maximo del ajuste en 200 puntos nuevos = {err:.2e}")
print(f"  para los 8 parametros: T = 3^8 = {3 ** 8} muestras")
# b) con ruido y distintos factores de muestreo (puntos al azar, minimos cuadrados)
true_min = min(minimize(C, rng.uniform(0, 2 * np.pi, 4), method="BFGS").fun for _ in range(20))
sigma = 0.05
print(f"  minimo verdadero de C (4 parametros libres) = {true_min:.4f}; ruido por muestra sigma = {sigma}")
for factor in (0.5, 1.0, 2.0, 10.0):
    T = int(81 * factor)
    errs = []
    for rep in range(10):
        P = rng.uniform(0, 2 * np.pi, (T, 4))
        Fm = np.array([basis(p) for p in P])
        y = np.array([C(p) for p in P]) + rng.normal(0, sigma, T)
        coef = np.linalg.lstsq(Fm.T @ Fm, Fm.T @ y, rcond=None)[0]
        sur = lambda p: basis(p) @ coef
        m = min(minimize(sur, rng.uniform(0, 2 * np.pi, 4), method="BFGS").fun for _ in range(10))
        # valor real en el minimizador del subrogado
        errs.append(abs(m - true_min))
    print(f"  T = {T:4d} ({factor:>4}x de 81): |min subrogado - min verdadero| medio = {np.mean(errs):.4f}")
