"""Paso 41: comprueba la leccion 4 (Error mitigation) del curso IBM «Tools for quantum advantage».

Solo simulacion local (NumPy + Qiskit Statevector). No usa hardware: los datos de ibm_fez de la pagina
se usan unicamente como numeros a contrastar aritmeticamente.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

rng = np.random.default_rng(1)
print("=== 1. TREX: ejercicio de comprension (|+>, lectura asimetrica 10 % / 1 %) ===")
p10, p01 = 0.10, 0.01          # P(1->0), P(0->1)
P0_rep = 0.5 * (1 - p01) + 0.5 * p10
print("Z ideal = 0; Z con lectura asimetrica =", round(P0_rep - (1 - P0_rep), 4))
# twirling I/X con 50 %: X antes de medir y se deshace clasicamente
z_tw = 0.5 * (P0_rep - (1 - P0_rep))
P0_x = 0.5 * p01 + 0.5 * (1 - p10)  # tras X, |0> y |1> intercambiados: reporta 0 con prob. (p01 sobre |1>... )
# con X: el estado fisico leido es X|psi>; mismo |+>, pero el error se aplica al reves
P0_rep_x = 0.5 * (1 - p01) + 0.5 * p10  # |+> es invariante bajo X
# El resultado reportado se invierte clasicamente: Z_x = -(P0_rep_x - P1_rep_x)... para |+>, tras el flip clasico:
# probamos con simulacion Monte Carlo en vez de razonar a mano
def lee(bit, rng):
    if bit == 0:
        return 1 if rng.random() < p01 else 0
    return 0 if rng.random() < p10 else 1

def z_mc(theta, twirl, n=400000):
    pz1 = np.sin(theta / 2) ** 2
    bits = (rng.random(n) < pz1).astype(int)
    if twirl:
        x = rng.integers(0, 2, n)
        bits = bits ^ x
    out = np.where(bits == 0, (rng.random(n) < p01).astype(int), 1 - (rng.random(n) < p10).astype(int))
    if twirl:
        out = out ^ x
    return np.mean(1 - 2 * out)

for th, name in [(np.pi / 2, "|+> (ideal 0)"), (7 * np.pi / 8, "RX(7pi/8) (ideal -0.924)")]:
    ideal = np.cos(th)
    print(f"{name}: ideal {ideal:+.4f}; sin twirl {z_mc(th, False):+.4f}; con twirl I/X {z_mc(th, True):+.4f}; "
          f"factor teorico (1-p01-p10)*ideal = {(1 - p01 - p10) * ideal:+.4f}")
lam = 1 - p01 - p10
print("Con twirl queda amortiguado por", lam, "; TREX lo reescala dividiendo por la calibracion:",
      "estimador/lam =", round(z_mc(7 * np.pi / 8, True) / lam, 4), "y la varianza crece ~1/lam^2 =", round(1 / lam ** 2, 3))

print("\n=== 2. TREX en 20 qubits: aritmetica de los numeros de la pagina ===")
no = np.array([-0.90645, -0.89755, -0.89125, -0.9165, -0.87655, -0.91035, -0.8757, -0.87905, -0.66035, -0.8876,
               -0.87125, -0.89975, -0.83745, -0.89755, -0.82645, -0.90325, -0.84385, -0.90195, -0.85865, -0.8884])
tr = np.array([-0.92086303, -0.90253698, -0.91688854, -0.93308327, -0.91273953, -0.9221892, -0.903782, -0.93046052,
               -0.90348934, -0.90284174, -0.89499677, -0.91630959, -0.89508481, -0.92233292, -0.90497141, -0.91867138,
               -0.91421506, -0.91646851, -0.9268364, -0.91669818])
ideal = np.cos(7 * np.pi / 8)
print("ideal cos(7pi/8) =", round(ideal, 4))
print("error medio absoluto sin / con TREX:", round(np.mean(abs(no - ideal)), 4), round(np.mean(abs(tr - ideal)), 4))
print("medias:", round(no.mean(), 4), round(tr.mean(), 4), "-> mejora en puntos:", round((no.mean() - tr.mean()) * -100, 2),
      " error relativo de la media sin/con:", round(abs(no.mean() - ideal) / abs(ideal) * 100, 2), "% /",
      round(abs(tr.mean() - ideal) / abs(ideal) * 100, 2), "%")
print("qubits donde TREX empeora:", [i for i in range(20) if abs(tr[i] - ideal) > abs(no[i] - ideal)])
print("TREX supera el ideal (mas negativo que -0.924) en:", int(np.sum(tr < ideal)), "qubits")
print("ZX: circuito x,h,cx,h ->", end=" ")
qc = QuantumCircuit(2); qc.x(0); qc.h(0); qc.cx(0, 1); qc.h(0)
print(round(float(np.real(Statevector(qc).expectation_value(SparsePauliOp("ZX")))), 4))

print("\n=== 3. Cifras del M3 mayor y de ZNE: aritmetica ===")
print("0.8381/0.6654 -1 =", round((0.8381 / 0.6654 - 1) * 100, 2), "% (relativo);  diferencia", round((0.8381 - 0.6654) * 100, 2), "puntos")
nf = np.array([1, 3, 5]); v = np.array([0.8327970939283861, 0.5612869745718734, 0.3130254281266217])
m, b = np.polyfit(nf, v, 1)
print("ajuste lineal 1,3,5:", round(m, 5), round(b, 4), "(pagina: -0.12994, 0.9589)")
# ajuste exponencial a*exp(-k lam)
k, lna = np.polyfit(nf, np.log(v), 1)
print("ajuste exponencial a lambda=0:", round(float(np.exp(lna)), 4), " (la pagina: ZNE de Estimator 0.9878; lineal sobre sus datos 0.9046)")
v2 = np.array([0.8327970939283861, 0.5612869745718734])
k2, lna2 = np.polyfit(nf[:2], np.log(v2), 1)
print("exponencial solo con los 2 primeros:", round(float(np.exp(lna2)), 4), "; lineal con los 2 primeros:", round(float(np.polyfit(nf[:2], v2, 1)[1]), 4))
print("mejora 'over 15%' = (0.9878-0.8328)*100 =", round((0.98775 - 0.83280) * 100, 2), "puntos")
print("plegado: ruido 2l+1; profundidad x", [2 * l + 1 for l in range(3)], "-> con k=1,3,5 la profundidad de 2 qubits se multiplica por 5")

print("\n=== 4. PEC a mano (depolarizante p = 0.15) ===")
p = 0.15
X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex); I2 = np.eye(2, dtype=complex)
th = np.pi / 3  # cos(pi/6)^2 = 3/4 sobre |0>
psi = np.array([np.cos(np.pi / 6), np.sin(np.pi / 6)], complex)
rho = np.outer(psi, psi.conj())
print("<Z> ideal para cos(pi/6)|0>+sin(pi/6)|1> =", round(float(np.real(np.trace(Z @ rho))), 4),
      "; con el estado cos(pi/3)|0>+sin(pi/3)|1> (el que dice el texto extraido) =",
      round(float(np.cos(np.pi / 3) ** 2 - np.sin(np.pi / 3) ** 2), 4))
E = lambda r: (1 - p) * r + p / 3 * (X @ r @ X + Y @ r @ Y + Z @ r @ Z)
rn = E(rho)
print("0.8 rho + 0.1 I =", np.allclose(rn, 0.8 * rho + 0.1 * I2), "; <Z> ruidoso =", round(float(np.real(np.trace(Z @ rn))), 4), "; rho_ruidoso:\n", np.round(rn.real, 3))
inv = lambda r: (r - 0.1 * I2 * np.trace(r)) / 0.8
print("inversa lineal recupera rho:", np.allclose(inv(rn), rho))
rt = np.diag([0.95, 0.05]).astype(complex)
print("inversa sobre diag(0.95,0.05) ->", np.round(np.real(np.diag(inv(rt))), 4), "(autovalor negativo => no es CPTP)")
lam_d = 1 - 4 * p / 3
al, be = (1 / lam_d + 3 * 1 / 1) / 4 * 0, 0  # placeholder
# resolver alpha + 3 beta = 1 ; alpha - beta = 1/lam_d
be = (1 - 1 / lam_d) / 4; al = 1 - 3 * be
print("alpha, beta (solo con p, sin usar <Z> ideal):", round(al, 4), round(be, 4), "; gamma =", round(al + 3 * abs(be), 4), "; gamma^2 =", round((al + 3 * abs(be)) ** 2, 4))
print("probabilidades I,X,Y,Z:", round(al / (al + 3 * abs(be)), 4), round(abs(be) / (al + 3 * abs(be)), 4))
W = al + 3 * abs(be)
n = 2_000_000
ops = rng.choice(4, size=n, p=[al / W, abs(be) / W, abs(be) / W, abs(be) / W])
signs = np.where(ops == 0, 1, -1)
zexp = np.array([0.4, -0.4, -0.4, 0.4])[ops]  # <Z> en cada rama (resultado esperado)
meas = np.where(rng.random(n) < (1 + zexp) / 2, 1, -1)
est = signs * W * meas
print("PEC Monte Carlo <Z> =", round(est.mean(), 4), "+-", round(est.std() / np.sqrt(n), 4), "(ideal 0.5); desviacion por disparo:", round(est.std(), 3), "frente a", round(meas.std(), 3), "sin PEC")
print("la <Z> ideal NO hace falta para fijar alpha, beta (solo p): el texto la usa como 'calibracion' y es circular.")
for d in (1, 5, 10, 14, 15):
    print(f"   {d:2d} puertas con p=0.15 cada una: gamma_total^2 = {W ** (2 * d):.1f}")
print("max_overhead = 100 se alcanza con", round(np.log(100) / (2 * np.log(W)), 1), "puertas de p = 0.15")

print("\n=== 5. Ideal del Hamiltoniano de la pagina ===")
def ideal_val(n, ry, rz_all=True, rz_q2=False, rz=np.pi / 5):
    qc = QuantumCircuit(n)
    for i in range(n): qc.ry(ry, i)
    for i in range(n - 1): qc.cx(i, i + 1)
    if rz_q2: qc.rz(np.pi / 8, 2)
    if rz_all:
        for i in range(n): qc.rz(rz, i)
    for i in reversed(range(n - 1)): qc.cx(i, i + 1)
    terms = ["I" * i + "XX" + "I" * (n - i - 2) for i in range(n - 1)] + ["I" * i + "Z" + "I" * (n - i - 1) for i in range(n)]
    coeffs = [1 / (n - 1)] * (n - 1) + [0.5 / n] * n
    return float(np.real(Statevector(qc).expectation_value(SparsePauliOp(terms, coeffs))))
print("6 qubits, ry(0.5), RZ(pi/8) en el qubit 2 (pagina 0.66514):", round(ideal_val(6, 0.5, rz_all=False, rz_q2=True), 5))
print("n variable, ry(0.7), rz(pi/5) en todos (pagina 0.71818):", [round(ideal_val(n, 0.7), 5) for n in (4, 6, 8, 10, 12, 14)])
print("RZ(pi/8) no es T (T = RZ(pi/4)); ry(0.5), ry(0.7) y rz(pi/5) no son Clifford (comentarios de la pagina: 'Clifford preparation').")
print("rotaciones Clifford: multiplos de pi/2 =", [round(a, 4) for a in (np.pi / 2,)], "; 0.5, 0.7, pi/5, pi/8 no lo son.")
