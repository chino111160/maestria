"""Paso 1: qubit, puertas de un qubit y esfera de Bloch.

Verifica con vector de estado exacto (sin shots) que cada puerta rota el
estado como se espera y calcula las coordenadas de Bloch (x, y, z).
Ver wiki/conceptos/mecanica-cuantica-basica.md.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Pauli


def bloch(sv: Statevector) -> tuple[float, float, float]:
    """Coordenadas de Bloch = valores esperados de X, Y, Z."""
    return tuple(float(np.real(sv.expectation_value(Pauli(p)))) for p in "XYZ")


def estado(nombre: str, qc: QuantumCircuit) -> None:
    sv = Statevector(qc)
    x, y, z = bloch(sv)
    amp = np.round(sv.data, 4)
    print(f"{nombre:<14} amplitudes={amp}  Bloch=({x:+.2f}, {y:+.2f}, {z:+.2f})")
    return sv


def circ(*ops) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for op in ops:
        name, *args = op
        getattr(qc, name)(*args, 0)
    return qc


print("-- Estados de la base y puertas basicas --")
estado("|0>", circ())
estado("X|0> = |1>", circ(("x",)))
estado("H|0> = |+>", circ(("h",)))
estado("HX|0> = |->", circ(("x",), ("h",)))
estado("SH|0> = |+i>", circ(("h",), ("s",)))

print("\n-- Rotaciones Ry(theta): el polo norte baja hacia el ecuador --")
for t in (0, np.pi / 2, np.pi):
    estado(f"Ry({t:.2f})", circ(("ry", t)))

print("\n-- Fase relativa: |+> y |-> dan 50/50 en Z pero se distinguen con H --")
for nombre, ops in (("|+>", [("h",)]), ("|->", [("x",), ("h",)])):
    sv_z = Statevector(circ(*ops))
    sv_x = Statevector(circ(*ops, ("h",)))
    print(f"{nombre}: P(0,1) en Z = {np.round(sv_z.probabilities(), 2)}"
          f"   tras H = {np.round(sv_x.probabilities(), 2)}")

print("\n-- Unitariedad: H*H = I y norma conservada --")
sv = Statevector(circ(("h",), ("h",)))
print("HH|0> =", np.round(sv.data, 4), " norma =", round(float(np.linalg.norm(sv.data)), 6))

print("\n-- Rz es solo fase global sobre |0> (no cambia el estado fisico) --")
a, b = Statevector(circ()), Statevector(circ(("rz", 1.234)))
print("fidelidad |<0|Rz|0>|^2 =", round(abs(a.inner(b)) ** 2, 6))
