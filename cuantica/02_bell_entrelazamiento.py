"""Paso 2: dos qubits, CNOT, estados de Bell y entrelazamiento.

Verifica con vector de estado exacto y con muestreo:
  - los 4 estados de Bell y su correlacion perfecta,
  - que un estado producto se factoriza y uno de Bell no (entropia de
    entrelazamiento = 0 vs. 1 bit),
  - la correlacion de Bell en bases distintas (Z y X),
  - la no-senalizacion: la marginal de un qubit sigue siendo 50/50.
Ver wiki/conceptos/mecanica-cuantica-basica.md (seccion 5).
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, entropy, Pauli


def bell(nombre: str) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    # preparar la base: Psi usa X en q1, "-" usa Z/X en q0 antes de H
    if nombre.startswith("Psi"):
        qc.x(1)
    if nombre.endswith("-"):
        qc.x(0)
    qc.h(0)
    qc.cx(0, 1)
    return qc


def entropia_entrelazamiento(sv: Statevector) -> float:
    """Entropia de von Neumann (bits) del qubit 0 tras trazar el qubit 1."""
    rho0 = partial_trace(sv, [1])
    return float(entropy(rho0, base=2))


def etiqueta(sv: Statevector) -> str:
    """Estado en base |q1 q0> de Qiskit (little-endian) -> texto |q0 q1>."""
    partes = []
    for i, a in enumerate(sv.data):
        if abs(a) > 1e-9:
            q0, q1 = i & 1, (i >> 1) & 1
            partes.append(f"{a.real:+.3f}|{q0}{q1}>")
    return " ".join(partes)


print("-- Los cuatro estados de Bell (etiquetas |q0 q1>) --")
for n in ("Phi+", "Phi-", "Psi+", "Psi-"):
    sv = Statevector(bell(n))
    print(f"{n}: {etiqueta(sv):<28} S(q0) = {entropia_entrelazamiento(sv):.3f} bit")

print("\n-- Estado producto vs. entrelazado --")
prod = QuantumCircuit(2); prod.h(0); prod.h(1)
sv_p = Statevector(prod)
print(f"|+>|+>  : {etiqueta(sv_p)}  S(q0) = {entropia_entrelazamiento(sv_p):.3f} bit (factorizable)")
sv_b = Statevector(bell("Phi+"))
print(f"Phi+    : S(q0) = {entropia_entrelazamiento(sv_b):.3f} bit (NO factorizable)")

print("\n-- Correlacion <A (x) B> para Phi+ en distintas bases --")
for a, b in (("ZZ", "ZZ"), ("XX", "XX"), ("YY", "YY"), ("ZX", "ZX")):
    val = float(np.real(sv_b.expectation_value(Pauli(a))))
    print(f"<{a}> = {val:+.2f}")
print("(Phi+ : ZZ=+1, XX=+1, YY=-1; ZX~0 -> correlacion solo en bases iguales)")

print("\n-- No-senalizacion: la marginal de cada qubit es 50/50 --")
print("P(q0) =", np.round(sv_b.probabilities([0]), 3),
      " P(q1) =", np.round(sv_b.probabilities([1]), 3))

print("\n-- Muestreo de Phi+ (2000 shots): solo 00 y 11 --")
qc = bell("Phi+"); qc.measure_all()
from qiskit.primitives import StatevectorSampler
counts = StatevectorSampler(seed=7).run([qc], shots=2000).result()[0].data.meas.get_counts()
print(dict(sorted(counts.items())))

print("\n-- Medir solo q0 en base X sigue dando 50/50, pero q1 queda correlacionado --")
qx = bell("Phi+"); qx.h(0); qx.h(1); qx.measure_all()
cx = StatevectorSampler(seed=7).run([qx], shots=2000).result()[0].data.meas.get_counts()
print("tras H en ambos:", dict(sorted(cx.items())), "-> otra vez solo 00 y 11")
