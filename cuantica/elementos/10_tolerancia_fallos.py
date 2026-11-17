"""Paso 10: ingredientes de la tolerancia a fallos (Leccion 4 del curso de IBM sobre QEC).

Se verifica con vector de estado exacto:
  1. Propagacion de errores de Pauli a traves de un CNOT.
  2. Puertas transversales del codigo de Steane [[7,1,3]]: H, S (que es S-dagger transversal),
     CNOT entre dos bloques; y que T^(x7) NO es una T logica.
  3. Teleportacion de la puerta T con un estado magico T|+> (S de correccion si el resultado es 1).
  4. Concatenacion en el modelo 'de capacidad de codigo' (puertas perfectas): iterar la
     probabilidad de fallo del codigo de Shor, de la parte 4 del script 08.
NO se simula: destilacion de estados magicos, extraccion tolerante de sindrome (Shor/Steane/Knill)
ni el teorema del umbral a nivel de circuito (puertas con ruido).
"""
import itertools
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Pauli, partial_trace, state_fidelity

# ---------------------------------------------------------------- 1. Propagacion en un CNOT
print("== 1. Propagacion de errores de Pauli a traves de CNOT(control=q0, objetivo=q1) ==")
cx = QuantumCircuit(2)
cx.cx(0, 1)
# etiquetas de Qiskit: el ultimo caracter actua sobre el qubit 0
casos = {"X en control (q0)": "IX", "X en objetivo (q1)": "XI", "Z en control (q0)": "IZ", "Z en objetivo (q1)": "ZI"}
for nombre, lab in casos.items():
    despues = Pauli(lab).evolve(cx)
    print(f"  {nombre:<20} {lab} -> {despues.to_label()}")
print("(X se propaga del control al objetivo; Z, del objetivo al control: un fallo se vuelve de 2 qubits)")

# ---------------------------------------------------------------- 2. Steane transversal
print("\n== 2. Puertas transversales del codigo de Steane [[7,1,3]] ==")
FILAS = [(0, 2, 4, 6), (1, 2, 5, 6), (3, 4, 5, 6)]      # matriz de paridad de Hamming [7,4,3]


def pauli(spec, n):
    lab = ["I"] * n
    for q, p in spec.items():
        lab[n - 1 - q] = p
    return Pauli("".join(lab))


D = {0}
for f in FILAS:
    m = sum(1 << q for q in f)
    D |= {x ^ m for x in D}
ket0 = np.zeros(128, dtype=complex)
for x in D:
    ket0[x] = 1 / np.sqrt(8)
ket1 = np.zeros(128, dtype=complex)
for x in D:
    ket1[x ^ 127] = 1 / np.sqrt(8)
L0, L1 = Statevector(ket0), Statevector(ket1)
estab = [pauli({q: t for q in f}, 7) for f in FILAS for t in ("X", "Z")]
print("palabras de D (8):", len(D), "| los 6 estabilizadores valen +1 en |0_L> y |1_L>:",
      all(abs(L.expectation_value(s) - 1) < 1e-9 for L in (L0, L1) for s in estab))

alfa, beta = np.cos(0.6), np.sin(0.6) * np.exp(0.9j)       # entrada logica arbitraria


def logico(a, b):
    return Statevector(a * L0.data + b * L1.data)


psi = logico(alfa, beta)


def fid(sv, esperado):
    return abs(sv.inner(esperado)) ** 2


def transversal(gate, dag=False):
    qc = QuantumCircuit(7)
    for q in range(7):
        getattr(qc, gate)(q)
    return qc


# H logica = H^(x7); S logica = Sdg^(x7); T^(x7) no es T logica
H7 = transversal("h")
S7 = transversal("s")
Sd7 = transversal("sdg")
T7 = transversal("t")
print(f"  H^x7  sobre psi vs H logica         : fidelidad = {fid(psi.evolve(H7), logico((alfa + beta) / np.sqrt(2), (alfa - beta) / np.sqrt(2))):.4f}")
print(f"  S^x7  sobre psi vs S logica         : fidelidad = {fid(psi.evolve(S7), logico(alfa, 1j * beta)):.4f}")
print(f"  Sdg^x7 sobre psi vs S logica        : fidelidad = {fid(psi.evolve(Sd7), logico(alfa, 1j * beta)):.4f}   (el curso: S logica = S-dagger transversal)")
print(f"  T^x7  sobre psi vs T logica         : fidelidad = {fid(psi.evolve(T7), logico(alfa, np.exp(1j * np.pi / 4) * beta)):.4f}   (no es transversal)")
print(f"  T^x7  sobre psi vs T-dagger logica  : fidelidad = {fid(psi.evolve(T7), logico(alfa, np.exp(-1j * np.pi / 4) * beta)):.4f}")
print(f"  T^x7  sale del espacio del codigo   : peso en el codigo = "
      f"{sum(abs(psi.evolve(T7).inner(v)) ** 2 for v in (L0, L1)):.4f} (si fuera una puerta logica valdria 1)")

# CNOT transversal entre dos bloques (14 qubits)
a, b = np.cos(0.4), np.sin(0.4) * np.exp(0.3j)
c, d = np.cos(1.0), np.sin(1.0) * np.exp(-0.5j)
bloqueA, bloqueB = logico(a, b), logico(c, d)
ambos = bloqueB.tensor(bloqueA)                           # A en los qubits 0-6, B en 7-13
qc = QuantumCircuit(14)
for q in range(7):
    qc.cx(q, 7 + q)
res = ambos.evolve(qc)
esperado = np.zeros(2 ** 14, dtype=complex)
base = {(0, 0): a * c, (0, 1): a * d, (1, 1): b * c, (1, 0): b * d}   # CNOT logico: j -> j xor i  (i = bit de A)
for (i, j), amp in base.items():
    ketA = (L0, L1)[i].data
    ketB = (L0, L1)[j].data
    esperado += amp * np.kron(ketB, ketA)
print(f"  CNOT transversal entre dos bloques vs CNOT logica: fidelidad = {fid(res, Statevector(esperado)):.4f}")
print("  un fallo de un solo CNOT afecta a un qubit por bloque (cada bloque ve a lo sumo un error corregible)")

# ---------------------------------------------------------------- 3. T por teleportacion de puerta
print("\n== 3. Puerta T por teleportacion con estado magico T|+> ==")
th, ph = 1.1, 0.7
datos = QuantumCircuit(1)
datos.ry(th, 0)
datos.rz(ph, 0)
tq = QuantumCircuit(1)
tq.t(0)
objetivo = Statevector(datos).evolve(tq)

# q0 = dato, q1 = estado magico T|+>; CNOT(q0 -> q1); se mide q1; si da 1, S sobre q0
for m in (0, 1):
    qc = QuantumCircuit(2)
    qc.ry(th, 0)
    qc.rz(ph, 0)
    qc.h(1)
    qc.t(1)                                               # estado magico
    qc.cx(0, 1)
    sv = Statevector(qc)
    # proyectar q1 sobre m
    p_m = float(sv.probabilities([1])[m])
    amp = sv.data.reshape(2, 2)                           # [q1, q0]
    cond = Statevector(amp[m] / np.sqrt(p_m))
    if m == 1:
        s = QuantumCircuit(1)
        s.s(0)
        cond = cond.evolve(s)
    print(f"  resultado m={m}: P(m) = {p_m:.3f}  fidelidad con T|psi> tras la correccion = {fid(cond, objetivo):.4f}")
print("(el estado magico se prepara aparte: sus errores no se propagan al calculo; hace falta destilarlo)")

# ---------------------------------------------------------------- 4. Concatenacion
print("\n== 4. Concatenacion (modelo de capacidad de codigo, puertas perfectas) ==")
f = lambda p: 1 - (1 - p) ** 9 - 9 * p * (1 - p) ** 8       # fallo del codigo de Shor (>= 2 errores)
print("p_{k+1} = f(p_k), con f la probabilidad de fallo del codigo de Shor; umbral ~ 0.0323")
for p0 in (0.02, 0.0323, 0.04):
    traza, p = [p0], p0
    for _ in range(5):
        p = f(p)
        traza.append(p)
    print(f"  p0={p0:<6}: " + "  ".join(f"{x:.3e}" for x in traza))
C = 36                                                    # f(p) ~ C(9,2) p^2 para p pequeno
p0 = 0.01
print(f"cota del curso (C p)^(2^k - 1) p con C = C(9,2) = {C}:  p_th = 1/C = {1 / C:.4f} (la exacta es ~0.0323)")
for k in range(1, 5):
    p = p0
    for _ in range(k):
        p = f(p)
    print(f"  k={k}: simulado {p:.3e}   cota {(C * p0) ** (2 ** k - 1) * p0:.3e}")
print("(por debajo del umbral el error baja doblemente exponencial en k; por encima crece hacia 1)")
print("Aviso: esto NO es el teorema del umbral: aqui las puertas y el sindrome son perfectos.")
