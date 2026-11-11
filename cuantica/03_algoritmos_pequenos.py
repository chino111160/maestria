"""Paso 3: Deutsch-Jozsa, teleportacion y Grover (con vector de estado exacto).

Ver wiki/conceptos/mecanica-cuantica-basica.md y programacion-cuantica-circuitos.md.
Nota: Qiskit usa little-endian (el indice entero i = q_n ... q_1 q_0).
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, state_fidelity

# ------------------------------------------------------------------ Deutsch-Jozsa
print("== Deutsch-Jozsa (n=3 + 1 ancilla): constante vs. balanceada con UNA consulta ==")
N = 3


def dj(oraculo) -> float:
    """Devuelve P(medir 000 en los qubits de entrada). 1 -> constante, 0 -> balanceada."""
    qc = QuantumCircuit(N + 1)
    qc.x(N)
    qc.h(range(N + 1))
    oraculo(qc)
    qc.h(range(N))
    return float(Statevector(qc).probabilities(list(range(N)))[0])


def const0(qc): pass
def const1(qc): qc.x(N)
def paridad(qc):
    for i in range(N): qc.cx(i, N)          # f(x) = x0 xor x1 xor x2 (balanceada)
def un_bit(qc): qc.cx(0, N)                  # f(x) = x0 (balanceada)


for nombre, o in (("f=0", const0), ("f=1", const1), ("paridad", paridad), ("f=x0", un_bit)):
    p = dj(o)
    print(f"{nombre:<8} P(000) = {p:.3f} -> {'CONSTANTE' if p > 0.5 else 'BALANCEADA'}")
print("(clasico: hasta 2^(n-1)+1 = 5 consultas en el peor caso; cuantico: 1)")

# ------------------------------------------------------------------ Teleportacion
print("\n== Teleportacion de un qubit (medicion diferida: correcciones controladas) ==")
mensaje = QuantumCircuit(1)
mensaje.ry(1.1, 0); mensaje.rz(0.7, 0)
objetivo = Statevector(mensaje)


def teleporta(corregir: bool) -> float:
    qc = QuantumCircuit(3)
    qc.ry(1.1, 0); qc.rz(0.7, 0)            # q0 = estado a enviar (Alice)
    qc.h(1); qc.cx(1, 2)                    # q1,q2 = par de Bell (Alice, Bob)
    qc.cx(0, 1); qc.h(0)                    # base de Bell en Alice
    if corregir:
        qc.cx(1, 2); qc.cz(0, 2)            # equivale a medir q0,q1 y corregir segun bits
    rho_bob = partial_trace(Statevector(qc), [0, 1])
    return float(state_fidelity(rho_bob, objetivo))


print(f"fidelidad de Bob sin correccion = {teleporta(False):.3f}")
print(f"fidelidad de Bob con correccion = {teleporta(True):.3f}")

# ------------------------------------------------------------------ Grover
print("\n== Grover (n=3, 8 elementos, marcado |101> = 5) ==")
MARCADO = 0b101


def ccz(qc, a, b, c):
    qc.h(c); qc.ccx(a, b, c); qc.h(c)


def oraculo(qc):
    for q in range(3):                       # X donde el bit marcado es 0
        if not (MARCADO >> q) & 1: qc.x(q)
    ccz(qc, 0, 1, 2)
    for q in range(3):
        if not (MARCADO >> q) & 1: qc.x(q)


def difusor(qc):
    qc.h(range(3)); qc.x(range(3))
    ccz(qc, 0, 1, 2)
    qc.x(range(3)); qc.h(range(3))


optimo = int(np.floor(np.pi / 4 * np.sqrt(8)))
print(f"iteraciones optimas ~ floor(pi/4*sqrt(8)) = {optimo}")
for k in range(0, 5):
    qc = QuantumCircuit(3)
    qc.h(range(3))
    for _ in range(k):
        oraculo(qc); difusor(qc)
    p = Statevector(qc).probabilities()[MARCADO]
    teorica = np.sin((2 * k + 1) * np.arcsin(1 / np.sqrt(8))) ** 2
    print(f"k={k}: P(marcado) = {p:.3f}   (teoria sin^2((2k+1)theta) = {teorica:.3f})")
print("(clasico: ~4 consultas esperadas; Grover: ~sqrt(N). Pasarse de k lo empeora.)")
