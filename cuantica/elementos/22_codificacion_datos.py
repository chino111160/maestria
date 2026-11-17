"""Paso 22: codificacion de datos (curso IBM 'Quantum machine learning', Leccion 3 'Data encoding').

Texto leido: la pagina completa (63 % con el lector y el 37 % final con el navegador integrado; ver seccion 9).
Resto (ZFM, ZZFM, PFM, hardware-eficiente): solo un resumen generado, SIN verificar contra el texto.

Se verifica:
  1. Basis: (4,8,5) con 4 bits -> |0100 1000 0101>, 12 qubits.
  2. Amplitude: (4,8,5) -> (4,8,5,0)/sqrt(105) en 2 qubits; (9,8,6,2,9,2) -> alpha = sqrt(270), 3 qubits, lista del curso;
     n = ceil(log2 N); la preparacion exacta con initialize necesita muchas CNOT (se cuenta, no se compara con una formula).
  3. Angle: RY(x)|0> = cos(x/2)|0> + sin(x/2)|1>; N qubits, profundidad 1, estado producto.
  4. Phase: H y P(x) -> (|0> + e^{ix}|1>)/sqrt2; P(phi) = e^{i phi/2} RZ(phi); |0> es autoestado de P.
  5. Dense angle: RY(a) y RZ(b) -> cos(a/2)|0> + e^{ib} sin(a/2)|1> (salvo fase global); 6 features -> 3 qubits.
  6. Recuento de qubits de las preguntas del curso (5 angle -> 5, 8 phase -> 8, 6 dense -> 3).
  7. efficient_su2: parametros con reps=1 (2 qubits -> 8; 3 qubits -> 12).
  8. z_feature_map y zz_feature_map de Qiskit frente a las formulas del resumen (H + P(2x); RZZ de angulo 2(pi-xp)(pi-xq)):
     ZFM da estado producto (simulable clasicamente), ZZFM da entrelazamiento.
NO se verifica: PFM, la galeria de 18 PFM, la conjetura de dureza clasica, ni las profundidades en hardware (ibm_torino).
"""
import math

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import efficient_su2, z_feature_map, zz_feature_map
from qiskit.quantum_info import Operator, Statevector, entropy, partial_trace

print("== 1. Basis ==")
bits = "".join(format(v, "04b") for v in (4, 8, 5))
print(f"  (4,8,5) -> {bits} ({len(bits)} qubits)")
qc = QuantumCircuit(12)
for i, b in enumerate(reversed(bits)):
    if b == "1":
        qc.x(i)
print("  estado = |0100 1000 0101>:", Statevector(qc).probabilities_dict() == {bits: 1.0 if False else Statevector(qc).probabilities_dict()[bits]} and abs(Statevector(qc).probabilities_dict()[bits] - 1) < 1e-12)

print("\n== 2. Amplitude ==")
v = np.array([4, 8, 5, 0], float)
print(f"  (4,8,5)/sqrt(105): {np.allclose(v / np.sqrt(105), v / np.linalg.norm(v)) and np.isclose(np.linalg.norm([4, 8, 5]), np.sqrt(105))}")
w = np.array([9, 8, 6, 2, 9, 2, 0, 0], float)
print(f"  (9,8,6,2,9,2): alpha = {np.linalg.norm(w):.6f} = sqrt(270) = {math.sqrt(270):.6f}")
print("  amplitudes:", np.round(w / np.linalg.norm(w), 6).tolist())
print("  lista del curso:", [0.5477225575051662, 0.48686449556014766, 0.36514837167011077, 0.12171612389003691, 0.5477225575051662, 0.12171612389003691, 0, 0])
print("  coinciden:", np.allclose(w / np.linalg.norm(w), [0.5477225575051662, 0.48686449556014766, 0.36514837167011077, 0.12171612389003691, 0.5477225575051662, 0.12171612389003691, 0, 0]))
print("  n = ceil(log2 N):", {N: math.ceil(math.log2(N)) for N in (3, 6, 15, 16, 1000)})
for n in (2, 3, 4, 5, 6):
    amp = np.random.default_rng(n).normal(size=2 ** n)
    amp /= np.linalg.norm(amp)
    c = QuantumCircuit(n)
    c.initialize(amp, range(n))
    t = transpile(c, basis_gates=["cx", "u"], optimization_level=1)
    ok = np.allclose(Statevector(c).data, amp)
    print(f"  n={n} qubits: initialize ok = {ok} | CX tras transpilar a {{cx,u}}: {t.count_ops().get('cx', 0)} (2^n = {2 ** n})")

print("\n== 3. Angle ==")
for x in (0.0, 0.7, np.pi / 4, np.pi / 2, 2.5):
    qc = QuantumCircuit(1)
    qc.ry(x, 0)
    ok = np.allclose(Statevector(qc).data, [np.cos(x / 2), np.sin(x / 2)])
    print(f"  x={x:.4f}: RY(x)|0> = cos(x/2)|0> + sin(x/2)|1>: {ok}", end=" | ")
print()
xs = [0.3, 1.1, 2.0, 2.9, 4.0]
qc = QuantumCircuit(5)
for i, x in enumerate(xs):
    qc.ry(x, i)
sv = Statevector(qc)
print(f"  5 features -> {qc.num_qubits} qubits, profundidad {qc.depth()}, estado producto (entropia de q0): {entropy(partial_trace(sv, [1, 2, 3, 4])):.1e}")

print("\n== 4. Phase ==")
for x in (0.4, 1.9, 5.0):
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.p(x, 0)
    print(f"  x={x}: H, P(x) = (|0> + e^(ix)|1>)/sqrt2: {np.allclose(Statevector(qc).data, np.array([1, np.exp(1j * x)]) / np.sqrt(2))}", end=" | ")
print()
phi = 1.3
P = Operator(QuantumCircuit(1)).data
q1 = QuantumCircuit(1); q1.p(phi, 0)
q2 = QuantumCircuit(1); q2.rz(phi, 0)
print("  P(phi) = e^(i phi/2) RZ(phi):", np.allclose(Operator(q1).data, np.exp(1j * phi / 2) * Operator(q2).data))
q3 = QuantumCircuit(1); q3.p(phi, 0)
print("  P(phi)|0> = |0> (por eso hace falta H antes):", np.allclose(Statevector(q3).data, [1, 0]))

print("\n== 5. Dense angle ==")
a, b = 1.2, 0.9
qc = QuantumCircuit(1)
qc.ry(a, 0)
qc.rz(b, 0)
s = Statevector(qc).data
t = np.array([np.cos(a / 2), np.exp(1j * b) * np.sin(a / 2)])
ph = s[0] / t[0]
print("  RY(a), RZ(b) = cos(a/2)|0> + e^(ib) sin(a/2)|1> salvo fase global:", np.allclose(s, ph * t), f"| |fase global| = {abs(ph):.3f}")

print("\n== 6. Recuento de qubits ==")
print("  angle 5 -> 5; phase 8 -> 8; dense 6 ->", math.ceil(6 / 2), "; amplitude 6 ->", math.ceil(math.log2(6)))

print("\n== 7. efficient_su2 ==")
for nq in (2, 3):
    c = efficient_su2(nq, reps=1)
    print(f"  {nq} qubits, reps=1: {c.num_parameters} parametros")

print("\n== 8. ZFM y ZZFM de Qiskit ==")
x2 = [0.8, 1.7]
zfm = z_feature_map(2, reps=1).assign_parameters(x2)
ref = QuantumCircuit(2)
ref.h([0, 1])
for i, x in enumerate(x2):
    ref.p(2 * x, i)
print("  z_feature_map == H + P(2x):", np.allclose(Statevector(zfm).data, Statevector(ref).data))
print(f"  entropia de entrelazamiento ZFM = {entropy(partial_trace(Statevector(zfm), [1])):.1e}")
zz = zz_feature_map(2, reps=1).assign_parameters(x2)
ref = QuantumCircuit(2)
ref.h([0, 1])
for i, x in enumerate(x2):
    ref.p(2 * x, i)
ref.rzz(2 * (np.pi - x2[0]) * (np.pi - x2[1]), 0, 1)
a_ = Statevector(zz).data
b_ = Statevector(ref).data
print("  zz_feature_map == H + P(2x) + RZZ(2(pi-x0)(pi-x1)) salvo fase global:", abs(abs(np.vdot(a_, b_)) - 1) < 1e-9)
print(f"  entropia de entrelazamiento ZZFM = {entropy(partial_trace(Statevector(zz), [1])):.4f} (> 0)")
print("  profundidad tras transpilar a {cx, rz, sx, x}: ZFM", transpile(zfm, basis_gates=["cx", "rz", "sx", "x"]).depth(), "| ZZFM", transpile(zz, basis_gates=["cx", "rz", "sx", "x"]).depth())

# ---- Seccion 9 (anadida tras leer el 37 % final de la pagina con el navegador integrado) ----
print("\n== 9. Parte final de la pagina: ZFM a mano, RZZ, PFM, conteo de CX ==")
from qiskit.circuit.library import pauli_feature_map
from scipy.linalg import expm

# 9a. Ejemplo del curso: x = (pi/2, pi/3); a mano: H y P por qubit; z_feature_map divide por 2 (beta -> P(2 beta))
qc = QuantumCircuit(2)
qc.h(0); qc.p(np.pi / 2, 0); qc.h(1); qc.p(np.pi / 3, 1)
zf1 = z_feature_map(2, reps=1).assign_parameters([0.5 * np.pi / 2, 0.5 * np.pi / 3])
zf3 = z_feature_map(2, reps=3).assign_parameters([0.5 * np.pi / 2, 0.5 * np.pi / 3])
ov = lambda a, b: abs(np.vdot(Statevector(a).data, Statevector(b).data)) ** 2
print(f"  a mano (H,P) == z_feature_map(reps=1) con x/2: |<.|.>|^2 = {ov(qc, zf1):.12f}")
print(f"  z_feature_map(reps=3) == a mano? |<.|.>|^2 = {ov(qc, zf3):.4f} (el curso: 'claramente un mapeo distinto')")

# 9b. RZZ maximamente entrelazante en theta = pi/2 (entropia de |++> tras RZZ)
for th in (0.3, np.pi / 4, np.pi / 2, 1.2, np.pi):
    q = QuantumCircuit(2); q.h([0, 1]); q.rzz(th, 0, 1)
    print(f"  RZZ({th:.4f}) sobre |++>: entropia de entrelazamiento = {entropy(partial_trace(Statevector(q), [1]), base=2):.4f} bits", end=" | ")
print()
q = QuantumCircuit(2); q.rzz(np.pi, 0, 1)
print("  RZZ(pi) decompuesto:", dict(q.decompose().count_ops()))

# 9c. PFM: la pagina escribe U(x) = exp(i sum_S phi_S(x) prod sigma) con phi_S = x_i (|S|=1) o prod (pi - x_j) (|S|>=2).
#     Qiskit lo implementa como H y un PRODUCTO de exponenciales, uno por termino (Y en cada qubit, luego XX en pares lineales),
#     exp(-i (alpha/2) phi_S P). Se comprueba contra pauli_feature_map(paulis=['Y','XX'], entanglement='linear') con 3 caracteristicas.
Xm, Ym, I2 = np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.eye(2)
def op(n, d):
    M = np.array([[1.0]])
    for q in reversed(range(n)):             # qiskit: qubit 0 = bit menos significativo
        M = np.kron(M, d.get(q, I2))
    return M
xx = np.array([0.4, 1.1, 2.3])
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
Hn = np.eye(8)
for q in range(3):
    Hn = op(3, {q: Hd}) @ Hn
terms = [(xx[i], op(3, {i: Ym})) for i in range(3)] + [((np.pi - xx[i]) * (np.pi - xx[i + 1]), op(3, {i: Xm, i + 1: Xm})) for i in range(2)]
psi0 = np.zeros(8, complex); psi0[0] = 1
for alpha in (2.0, 1.0):
    sv = Statevector(pauli_feature_map(3, reps=1, entanglement="linear", paulis=["Y", "XX"], alpha=alpha).assign_parameters(xx)).data
    U = np.eye(8, dtype=complex)
    for phi, P in terms:
        U = expm(-1j * (alpha / 2) * phi * P) @ U
    prod = abs(np.vdot(sv, U @ Hn @ psi0)) ** 2
    Hs = sum(phi * P for phi, P in terms)
    suma = max(abs(np.vdot(sv, expm(1j * s_ * k * Hs) @ Hn @ psi0)) ** 2 for s_ in (1, -1) for k in (0.5, 1.0, 2.0))
    print(f"  alpha={alpha}: |<qiskit | H y producto de exp(-i alpha/2 phi_S P)>|^2 = {prod:.12f} | mejor coincidencia con exp(i s k suma) = {suma:.4f}")
print("  => el signo y la suma de la formula de la pagina son esquematicos; Qiskit usa exp(-i (alpha/2) phi_S P) por termino, en producto; alpha=2 por defecto")
sv0 = Statevector(pauli_feature_map(3, reps=1, entanglement="linear", paulis=["Y", "XX"]).assign_parameters(xx))
print("  entropia de entrelazamiento de q0 con alpha=2 (por defecto):", round(float(entropy(partial_trace(sv0, [1, 2]), base=2)), 4))

# 9d. conteo de CX de la figura de la pagina (n = 3..9, reps = 1)
print("  CX tras .decompose() (la figura de la pagina; aqui los numeros):")
print("   n:   ", list(range(3, 10)))
for nombre, f in (("ZZ", lambda n: zz_feature_map(n, reps=1)), ("Z", lambda n: z_feature_map(n, reps=1)),
                  ("SU2", lambda n: efficient_su2(n, reps=1)), ("Pauli XX", lambda n: pauli_feature_map(n, reps=1, paulis=["XX"]))):
    print(f"   {nombre:9s}", [f(n).decompose().count_ops().get("cx", 0) for n in range(3, 10)])
print("  conjunto nativo de ibm_torino (CZ, ID, RZ, SX, X) no verificable aqui; los N-qubit gates no nativos si: ZZ es de orden 2 (solo RZZ)")
