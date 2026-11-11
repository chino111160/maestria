"""Paso 25: teorema variacional y flujo hibrido (curso IBM 'Variational algorithm design', Leccion 1 'Variational algorithms').

Pagina leida completa (6 353 caracteres de texto, via navegador integrado; sin codigo ni imagenes; las formulas se leyeron
parcialmente porque el texto extraido las rompe: el argumento se reconstruye por el enunciado).
Se verifica:
  1. <psi|H|psi> = sum_k |<psi|phi_k>|^2 lambda_k (probabilidades que suman 1) y por tanto >= lambda_min (y <= lambda_max).
  2. Cota inferior para 100 000 estados aleatorios; igualdad solo si |psi> es el estado fundamental.
  3. Estado parametrizado |psi(theta)> = U(theta)|0>: min C(theta) >= lambda_min, con igualdad si existe theta con |psi(theta)> = |phi_0>.
  4. Flujo hibrido (referencia + variational form + coste como combinacion lineal de Paulis + optimizador COBYLA):
     converge al fundamental con un ansatz suficiente, y se queda por encima si el ansatz es insuficiente (nunca por debajo).
  5. Punto inicial: arrancar cerca del optimo reduce las evaluaciones.
NO se verifica: ninguna ejecucion con primitivas de IBM, mitigacion de ruido, ni ventaja cuantica.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.quantum_info import SparsePauliOp, Statevector
from scipy.optimize import minimize

rng = np.random.default_rng(25)

H = SparsePauliOp.from_list([("ZZ", 1.0), ("XI", 0.5), ("IX", 0.5), ("YY", -0.3), ("ZI", 0.2)])
M = H.to_matrix()
lam, V = np.linalg.eigh(M)
print("== 1. Descomposicion espectral ==")
print(f"  autovalores de H (4x4): {np.round(lam, 6)}")
ok = True
for _ in range(2000):
    psi = rng.normal(size=4) + 1j * rng.normal(size=4)
    psi /= np.linalg.norm(psi)
    p = np.abs(V.conj().T @ psi) ** 2
    E = np.vdot(psi, M @ psi).real
    ok &= np.isclose(p.sum(), 1) and np.isclose(E, (p * lam).sum()) and lam[0] - 1e-12 <= E <= lam[-1] + 1e-12
print(f"  E = sum p_k lambda_k, sum p_k = 1 y lambda_min <= E <= lambda_max en 2000 estados: {ok}")

print("\n== 2. Cota inferior con muchos estados ==")
Es = []
for _ in range(100000):
    psi = rng.normal(size=4) + 1j * rng.normal(size=4)
    psi /= np.linalg.norm(psi)
    Es.append(np.vdot(psi, M @ psi).real)
print(f"  menor energia observada = {min(Es):.6f} >= lambda_min = {lam[0]:.6f}: {min(Es) >= lam[0] - 1e-12}")
print(f"  mayor energia observada = {max(Es):.6f} <= lambda_max = {lam[-1]:.6f}: {max(Es) <= lam[-1] + 1e-12}")
print(f"  E(estado fundamental) = {np.vdot(V[:, 0], M @ V[:, 0]).real:.10f} (igualdad)")

print("\n== 3 y 4. Flujo hibrido ==")


def ansatz(reps, ent=True):
    th = ParameterVector("t", 2 * (reps + 1))
    qc = QuantumCircuit(2)
    k = 0
    for r in range(reps + 1):
        qc.ry(th[k], 0); qc.ry(th[k + 1], 1); k += 2
        if r < reps and ent:
            qc.cx(0, 1)
    return qc, th


def coste(qc, th, t):
    return Statevector(qc.assign_parameters(dict(zip(th, t)))).expectation_value(H).real


for nombre, reps, ent in (("producto sin CX (RY por qubit)", 1, False), ("RY, CX, RY (reps=1)", 1, True), ("reps=3", 3, True)):
    qc, th = ansatz(reps, ent)
    mejor = 9.0
    for s in range(10):
        r = np.random.default_rng(s)
        res = minimize(lambda t: coste(qc, th, t), r.uniform(0, 2 * np.pi, len(th)), method="COBYLA", options={"maxiter": 400})
        mejor = min(mejor, res.fun)
    print(f"  ansatz {nombre}: {len(th)} parametros, mejor energia (10 inicios) = {mejor:.6f} | lambda_min = {lam[0]:.6f} | por debajo: {mejor < lam[0] - 1e-9} | brecha {mejor - lam[0]:.2e}")

print("\n== 5. Punto inicial ==")
qc, th = ansatz(3, True)
res0 = minimize(lambda t: coste(qc, th, t), np.random.default_rng(0).uniform(0, 2 * np.pi, len(th)), method="COBYLA", options={"maxiter": 2000, "rhobeg": 0.5, "tol": 1e-8})
for nombre, x0 in (("aleatorio", np.random.default_rng(3).uniform(0, 2 * np.pi, len(th))), ("cerca del optimo (+-0.1)", res0.x + np.random.default_rng(3).normal(scale=0.1, size=len(th)))):
    n = [0]

    def f(t):
        n[0] += 1
        return coste(qc, th, t)

    r = minimize(f, x0, method="COBYLA", options={"maxiter": 2000, "tol": 1e-6})
    print(f"  inicio {nombre}: {n[0]} evaluaciones, energia final {r.fun:.6f}")
