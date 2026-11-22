"""Paso 39 - Comprueba la leccion 2 (Noise and errors) del curso IBM Quantum Learning "Tools for quantum advantage".

Sin hardware: se usa Qiskit 2.6.2 con Aer y NumPy. Los parametros de ibm_boston (T1, T2, tiempos de puerta) son los
que imprime la pagina.
 A. Numeros: energia/temperatura del qubit, poblacion termica, 10 y 1000 mediciones iguales.
 B. Decaimiento T1 con el modelo de ruido de la pagina (thermal_relaxation_error en 'delay'), en Aer.
 C. Sobrerrotacion coherente de 0.025 rad por puerta X: <Z> tras d ciclos X-X, en Aer; coherente (n^2) frente a estocastico (n).
 D. Matrices de densidad de los ejemplos y canales de Kraus (relajacion, desfase con la p de la pagina, Pauli).
 E. Propagacion de errores: reglas del CNOT y del ECR con Pauli.evolve; el eco frente a ZZ.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import ECRGate
from qiskit.quantum_info import DensityMatrix, Operator, Pauli, SparsePauliOp
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, coherent_unitary_error, thermal_relaxation_error

np.set_printoptions(precision=4, suppress=True, linewidth=110)

print("== A. Numeros de la pagina ==")
h, kB, eV = 6.62607015e-34, 1.380649e-23, 1.602176634e-19
E = 1e-24
print(f"  E = 1e-24 J = {E / eV * 1e6:.2f} micro-eV; T = E/k = {E / kB * 1e3:.1f} mK (la pagina dice ~100 mK)")
for f in (4.5e9, 5e9, 5.5e9):
    Ef = h * f
    print(f"  qubit de {f / 1e9:.1f} GHz: E = {Ef:.2e} J = {Ef / eV * 1e6:.1f} micro-eV; E/k = {Ef / kB * 1e3:.0f} mK; "
          + "; ".join(f"P(excitado) a {T} mK = {1 / (1 + np.exp(Ef / (kB * T * 1e-3))):.2e}" for T in (20, 50, 100)))
print(f"  P(10 mediciones todas |0>) con p0 = 0.64: {0.64**10:.4f}; P(1000 todas |0>) = {0.64**1000:.1e}")

print("\n== B. Decaimiento T1 con el modelo de la pagina (Aer) ==")
t1, t2 = 0.0002737016180018049, 0.00042784777605680494
tq, unit, npts = 68e-9, 80, 50
print(f"  T1 = {t1 * 1e6:.1f} us; T2 = {t2 * 1e6:.1f} us (T2 <= 2 T1: {t2 <= 2 * t1}); puertas de 2 qubits por T1 = {t1 / tq:.0f}")
print(f"  paso de la pagina: {unit} x 68 ns = {unit * tq * 1e6:.2f} us = {unit} puertas; maximo (i = 49) = {49 * unit * tq * 1e6:.1f} us = {49 * unit} puertas = {49 * unit / (t1 / tq):.2f} T1")
nm = NoiseModel()
nm.add_all_qubit_quantum_error(thermal_relaxation_error(t1, t2, unit * tq), ["delay"])
sim = AerSimulator(noise_model=nm)
ys, ts = [], []
for i in range(npts):
    qc = QuantumCircuit(1, 1)
    qc.x(0)
    for _ in range(i):
        qc.delay(unit * tq, 0, "s")
    qc.measure(0, 0)
    c = sim.run(qc, shots=40000, seed_simulator=i).result().get_counts()
    ys.append(c.get("1", 0) / 40000)
    ts.append(i * unit * tq)
ys, ts = np.array(ys), np.array(ts)
print(f"  P(|1>) en i = 49: simulacion {ys[-1]:.4f}; exp(-t/T1) = {np.exp(-ts[-1] / t1):.4f}; la pagina: exp(-0.25 ms/0.267 ms) = {np.exp(-0.25 / 0.267):.3f} ('justo por debajo de 40 %')")
print(f"  desviacion maxima de la curva respecto de exp(-t/T1): {np.abs(ys - np.exp(-ts / t1)).max():.4f}")
print(f"  la pagina dice que T1 'corresponderia a 60 puertas', pero T1 = {t1 / tq:.0f} puertas de 2 qubits (la misma pagina lo calcula antes)")

print("\n== C. Sobrerrotacion coherente por puerta X (0.025 rad) ==")
eps = 0.025
U = np.array([[np.cos(eps / 2), -1j * np.sin(eps / 2)], [-1j * np.sin(eps / 2), np.cos(eps / 2)]])
nm = NoiseModel()
nm.add_all_qubit_quantum_error(coherent_unitary_error(U), ["x"])
simc = AerSimulator(noise_model=nm)
print("  ciclos | <Z> (Aer) | cos(2 eps d) | estocastico (signo aleatorio, <Z> teorico)")
rng = np.random.default_rng(3)
for d in (0, 5, 10, 20, 31, 40, 60):
    qc = QuantumCircuit(1, 1)
    for _ in range(d):
        qc.x(0)
        qc.barrier()
        qc.x(0)
        qc.barrier()
    qc.measure(0, 0)
    c = simc.run(qc, shots=40000, seed_simulator=d).result().get_counts()
    z = (c.get("0", 0) - c.get("1", 0)) / 40000
    # estocastico: cada X sobrerota +-eps con signo aleatorio -> angulo total = suma de 2d terminos +-eps; <Z> = E[cos(angulo)] = cos(eps)^(2d)
    print(f"  {d:6d} | {z:9.4f} | {np.cos(2 * eps * d):12.4f} | {np.cos(eps) ** (2 * d):.4f}")
print("  la pagina dice que <Z> acaba siendo negativo: con 2 eps = 0.05 rad por ciclo, cruza cero en d = pi/(2*0.05) = 31.4 ciclos")

print("\n== D. Matrices de densidad y canales ==")
plus = np.array([1, 1]) / np.sqrt(2)
minus = np.array([1, -1]) / np.sqrt(2)
rho = 0.5 * np.outer(plus, plus) + 0.5 * np.outer(minus, minus)
print("  50 % |+> + 50 % |->:\n", rho)
phi = np.array([1, 0, 0, 1]) / np.sqrt(2)
psi = np.array([0, 1, -1, 0]) / np.sqrt(2)
print("  Bell 25 % Phi+ + 75 % Psi-: diagonal =", np.diag(0.25 * np.outer(phi, phi) + 0.75 * np.outer(psi, psi)),
      "| 50/50: elementos cruzados Phi+ y Psi- =", (0.5 * np.outer(phi, phi) + 0.5 * np.outer(psi, psi))[0, 3], "(coherencia 00-11)", (0.5 * np.outer(phi, phi) + 0.5 * np.outer(psi, psi))[1, 2], "(01-10)")


def aplicar(kraus, r):
    return sum(K @ r @ K.conj().T for K in kraus)


T1v = 100.0
for t in (20.0, 70.0, 150.0):
    p = 1 - np.exp(-t / T1v)
    A0 = np.array([[1, 0], [0, np.sqrt(1 - p)]])
    A1 = np.array([[0, np.sqrt(p)], [0, 0]])
    rho_p = np.outer(plus, plus)
    out = aplicar([A0, A1], rho_p)
    print(f"  relajacion (T1 = {T1v:.0f}, t = {t:.0f}): sum A^dag A = I: {np.allclose(A0.T @ A0 + A1.T @ A1, np.eye(2))}; P1 = {out[1, 1].real:.4f} (1/2 exp(-t/T1) = {0.5 * np.exp(-t / T1v):.4f}); coherencia = {out[0, 1].real:.4f} (1/2 exp(-t/2T1) = {0.5 * np.exp(-t / (2 * T1v)):.4f})")

print("  desfase con la p de la pagina, p = 1 - exp(-t/T2), Kraus sqrt(1-p) I, sqrt(p) Z, estado |+>:")
T2v = 100.0
for t in (20.0, 69.3, 150.0, 500.0):
    p = 1 - np.exp(-t / T2v)
    coh = aplicar([np.sqrt(1 - p) * np.eye(2), np.sqrt(p) * np.diag([1.0, -1.0])], np.outer(plus, plus))[0, 1].real
    # referencia: aer thermal_relaxation_error con T1 muy grande -> coherencia 1/2 exp(-t/T2)
    err = thermal_relaxation_error(1e12, T2v, t)
    ref = DensityMatrix(np.outer(plus, plus)).evolve(err.to_quantumchannel() if hasattr(err, "to_quantumchannel") else err)
    print(f"    t = {t:6.1f}: coherencia con la p de la pagina = {coh:+.4f} ; 1/2 exp(-t/T2) (Aer) = {ref.data[0, 1].real:+.4f} ; teorica 1/2 (2exp(-t/T2) - 1) = {0.5 * (2 * np.exp(-t / T2v) - 1):+.4f}")

print("\n== E. Propagacion de errores ==")
cx = Operator(QuantumCircuit(2))  # placeholder
qc = QuantumCircuit(2)
qc.cx(0, 1)  # control = qubit 0, objetivo = qubit 1
etiq = {"X control": "IX", "Z control": "IZ", "X objetivo": "XI", "Z objetivo": "ZI"}  # etiquetas de Qiskit: qubit 1 a la izquierda
for nombre, lab in etiq.items():
    out = Pauli(lab).evolve(qc, frame="s")  # E' = U E U^dag
    print(f"  CNOT: {nombre} ({lab}) -> {out.to_label()}")
ecr = QuantumCircuit(2)
ecr.ecr(0, 1)
for nombre, lab in etiq.items():
    out = Pauli(lab).evolve(ecr, frame="s")
    print(f"  ECR:  {nombre} ({lab}) -> {out.to_label()}")
print("  la pagina dice del ECR: 'los errores Z no podrian propagarse del objetivo al control, pero X o Y si'; su tabla del CNOT dice lo contrario (Z objetivo -> Z control Z objetivo)")

print("  echo X en el control frente a terminos de Hamiltoniano (conmutan o anticonmutan):")
Xc = Pauli("IX")  # qubit 0 = control
for nombre, lab in (("ZX (deseado)", "XZ"), ("IX", "XI"), ("ZI", "IZ"), ("IZ", "ZI"), ("ZZ", "ZZ")):
    P = Pauli(lab)
    print(f"    X_control con {nombre}: {'conmuta' if Xc.commutes(P) else 'anticonmuta'}")
a, b, t = 0.3, 0.1, 1.0
from scipy.linalg import expm
ZX = SparsePauliOp("XZ").to_matrix()
ZZ = SparsePauliOp("ZZ").to_matrix()
XC = SparsePauliOp("IX").to_matrix()
Hcr = a * ZX + b * ZZ
Hcr2 = -a * ZX + b * ZZ  # segunda mitad: el ZX cambia de signo, el ZZ estatico no
Ueco = XC @ expm(-1j * Hcr2 * t) @ XC @ expm(-1j * Hcr * t)
Usin = expm(-1j * Hcr * 2 * t)
Uideal = expm(-1j * (2 * a * t) * ZX)
print(f"    distancia (norma) a la rotacion ZX ideal: sin eco {np.linalg.norm(Usin - Uideal):.4f}; con eco {np.linalg.norm(Ueco - Uideal):.4f} (a = {a}, ZZ estatico b = {b})")
