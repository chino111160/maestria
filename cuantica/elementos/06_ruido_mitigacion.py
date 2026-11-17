"""Paso 6: ruido (canales) y mitigacion basica con Qiskit Aer.

Ver wiki/conceptos/mecanica-cuantica-basica.md (seccion 6: decoherencia, NISQ).
Cuatro experimentos:
  1. Canales de un qubit sobre la esfera de Bloch (depolarizante, T1, T2).
  2. Decaimiento T1: P(|1>) = exp(-t/T1).
  3. Degradacion de un Bell con la profundidad (ruido depolarizante en CX).
  4. Mitigacion: extrapolacion a ruido cero (ZNE) y correccion de lectura.
"""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import DensityMatrix, Pauli, state_fidelity, Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (NoiseModel, depolarizing_error, amplitude_damping_error,
                              phase_damping_error, ReadoutError)


def bloch(rho: DensityMatrix):
    return tuple(round(float(np.real(rho.expectation_value(Pauli(p)))), 3) for p in "XYZ")


# ------------------------------------------------------------------ 1. Canales
print("== 1. Canales de un qubit: la esfera de Bloch se encoge ==")
plus = DensityMatrix(Statevector.from_label("+"))
uno = DensityMatrix(Statevector.from_label("1"))
for nombre, err in (("depolarizante lam=0.3", depolarizing_error(0.3, 1)),
                    ("amortiguamiento amplitud g=0.3", amplitude_damping_error(0.3)),
                    ("amortiguamiento fase lam=0.3", phase_damping_error(0.3))):
    ch = err.to_quantumchannel()
    print(f"{nombre:<32} |+> -> {bloch(plus.evolve(ch))}   |1> -> {bloch(uno.evolve(ch))}")
print("(depolarizante encoge todo hacia el centro; T1 lleva |1> hacia |0> (z->+1);")
print(" T2 puro mata x,y pero deja z intacto: perdida de fase sin perdida de energia)")

# ------------------------------------------------------------------ 2. T1
print("\n== 2. Decaimiento T1 (T1 = 50 us): P(|1>) = exp(-t/T1) ==")
T1 = 50.0
for t in (0, 25, 50, 100, 150):
    g = 1 - np.exp(-t / T1)
    rho = uno.evolve(amplitude_damping_error(g).to_quantumchannel())
    p1 = float(np.real(rho.probabilities()[1]))
    print(f"t={t:>3} us: P(1) = {p1:.4f}   teoria = {np.exp(-t/T1):.4f}")

# ------------------------------------------------------------------ 3. Profundidad
print("\n== 3. Bell + k pares CX-CX (ideal: identidad) con ruido depolarizante en CX ==")
ideal = Statevector(QuantumCircuit(2))
qc0 = QuantumCircuit(2); qc0.h(0); qc0.cx(0, 1)
bell = Statevector(qc0)
sim = AerSimulator(method="density_matrix")


def rho_ruidoso(circ: QuantumCircuit, p_cx: float) -> DensityMatrix:
    nm = NoiseModel()
    nm.add_all_qubit_quantum_error(depolarizing_error(p_cx, 2), ["cx"])
    c = circ.copy(); c.save_density_matrix()
    tc = transpile(c, sim, basis_gates=["h", "cx", "x", "id", "save_density_matrix"], optimization_level=0)
    return DensityMatrix(sim.run(tc, noise_model=nm).result().data()["density_matrix"])


p_cx = 0.02
print(f"error por CX = {p_cx}")
for k in (0, 1, 3, 6, 10):
    c = QuantumCircuit(2); c.h(0); c.cx(0, 1)
    for _ in range(2 * k):
        c.cx(0, 1)
        c.barrier()
    f = state_fidelity(rho_ruidoso(c, p_cx), bell)
    print(f"{1 + 2*k:>2} CX: fidelidad con Bell = {f:.4f}")
print("(cada CX resta ~ el mismo factor: la fidelidad cae casi exponencialmente con la profundidad)")

# ------------------------------------------------------------------ 4a. ZNE
print("\n== 4a. ZNE: <Z0Z1> de Bell (ideal +1) con 'folding' de CX: cx -> cx cx cx ==")
vals = {}
for escala, n_cx in ((1, 1), (3, 3), (5, 5)):
    c = QuantumCircuit(2); c.h(0)
    for _ in range(n_cx):
        c.cx(0, 1); c.barrier()
    vals[escala] = float(np.real(rho_ruidoso(c, 0.05).expectation_value(Pauli("ZZ"))))
    print(f"escala {escala}: <ZZ> = {vals[escala]:.4f}")
x = np.array(list(vals)); y = np.array(list(vals.values()))
lineal = np.polyval(np.polyfit(x, y, 1), 0)
cuad = np.polyval(np.polyfit(x, y, 2), 0)
expo_p = np.polyfit(x, np.log(y), 1); expo = float(np.exp(expo_p[1]))
print(f"extrapolacion a escala 0: lineal = {lineal:.4f}   Richardson(2o orden) = {cuad:.4f}   exponencial = {expo:.4f}   (ideal 1)")
print(f"sin mitigar (escala 1) = {vals[1]:.4f}")
print("(el ruido depolarizante es exponencial -> el ajuste exponencial acierta; el lineal subestima)")

# ------------------------------------------------------------------ 4b. Lectura
print("\n== 4b. Mitigacion de errores de lectura (matriz de calibracion) ==")
nm = NoiseModel()
nm.add_all_qubit_readout_error(ReadoutError([[0.97, 0.03], [0.08, 0.92]]))  # P(medido|real)
sim_s = AerSimulator(noise_model=nm, seed_simulator=11)
SHOTS = 20000


def probs(circ):
    c = circ.copy(); c.measure_all()
    counts = sim_s.run(transpile(c, sim_s), shots=SHOTS).result().get_counts()
    v = np.zeros(4)
    for k, val in counts.items():
        v[int(k, 2)] = val / SHOTS
    return v


A = np.zeros((4, 4))
for prep in range(4):                 # calibracion: preparar cada base y medir
    c = QuantumCircuit(2)
    for q in range(2):
        if (prep >> q) & 1: c.x(q)
    A[:, prep] = probs(c)
cb = QuantumCircuit(2); cb.h(0); cb.cx(0, 1)
crudo = probs(cb)
mitigado = np.clip(np.linalg.solve(A, crudo), 0, None); mitigado /= mitigado.sum()
etq = ["00", "01", "10", "11"]
print("estado  ideal  crudo  mitigado")
for i in range(4):
    print(f"  {etq[i]}    {0.5 if i in (0, 3) else 0.0:.3f}  {crudo[i]:.3f}  {mitigado[i]:.3f}")
print(f"fuga a 01+10: crudo = {crudo[1] + crudo[2]:.3f}  mitigado = {mitigado[1] + mitigado[2]:.3f}")
print("(inversion de A: corrige solo lectura, no ruido de puertas; con muchos qubits A crece 2^n)")
