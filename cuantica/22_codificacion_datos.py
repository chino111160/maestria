"""Paso 22: codificacion de datos (curso IBM 'Quantum machine learning', Leccion 3 'Data encoding').

Texto literal leido: ~63 % de la pagina (basis, amplitude, angle, phase, dense angle, parte de efficient_su2 y de ZFM).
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
