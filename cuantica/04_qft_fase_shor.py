"""Paso 4: QFT, estimacion de fase y la idea de Shor (vector de estado exacto).

Ver wiki/conceptos/mecanica-cuantica-basica.md. QFT implementada a mano para
no depender de la API de plantillas de Qiskit (que cambia entre versiones).
"""
from fractions import Fraction
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector


def qft(n: int) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    for j in range(n - 1, -1, -1):
        qc.h(j)
        for k in range(j - 1, -1, -1):
            qc.cp(np.pi / 2 ** (j - k), k, j)
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    return qc


# ------------------------------------------------------------------ QFT = DFT
print("== QFT frente a la DFT (matriz F[x,y] = exp(2*pi*i*x*y/N)/sqrt(N)) ==")
for n in (1, 2, 3, 4):
    N = 2 ** n
    F = np.exp(2j * np.pi * np.outer(range(N), range(N)) / N) / np.sqrt(N)
    err = np.max(np.abs(Operator(qft(n)).data - F))
    print(f"n={n} (N={N}): max|QFT - DFT| = {err:.2e}   puertas={qft(n).size()}")
print("(DFT clasica con FFT: O(N log N) = O(n 2^n); QFT: O(n^2) puertas)")

U = Operator(qft(3)).data
print("QFT^-1 QFT = I ->", np.allclose(U.conj().T @ U, np.eye(8)))

# ------------------------------------------------------------------ Estimacion de fase
print("\n== Estimacion de fase de U = P(2*pi*phi) con autoestado |1> ==")


def qpe(phi: float, t: int) -> np.ndarray:
    """Distribucion de probabilidad del registro de conteo (t qubits)."""
    qc = QuantumCircuit(t + 1)
    qc.x(t)                                   # autoestado |1> de P(.)
    qc.h(range(t))
    for j in range(t):
        qc.cp(2 * np.pi * phi * 2 ** j, j, t)  # U^(2^j) controlada por el qubit j
    qc.compose(qft(t).inverse(), qubits=range(t), inplace=True)
    return Statevector(qc).probabilities(list(range(t)))


p = qpe(0.25, 3)
k = int(np.argmax(p))
print(f"phi=1/4, t=3: k={k}, P={p[k]:.3f} -> phi~{k}/8 = {k/8}  (exacto: 0.25 = 2/8)")

for t in (3, 5, 8):
    p = qpe(1 / 3, t)
    k = int(np.argmax(p))
    print(f"phi=1/3, t={t}: k={k}, P(k)={p[k]:.3f} -> phi~{k/2**t:.5f}  error={abs(k/2**t-1/3):.5f}")
print("(fase no diadica: pico en el vecino mas cercano; precision ~ 2^-t con t qubits)")

# ------------------------------------------------------------------ Idea de Shor
print("\n== Idea de Shor: el orden r de a mod N es la fase de U|y> = |a*y mod N> ==")
a, N = 7, 15
n = 4
dim = 2 ** n
Umod = np.zeros((dim, dim))
for y in range(dim):
    Umod[(a * y) % N if y < N else y, y] = 1.0       # permutacion (unitaria)
assert np.allclose(Umod @ Umod.T, np.eye(dim))

fases = np.sort(np.mod(np.angle(np.linalg.eigvals(Umod)) / (2 * np.pi), 1))
print("fases propias (redondeadas):", sorted({float(x) for x in np.round(fases, 4)}))

orden = next(r for r in range(1, N) if pow(a, r, N) == 1)
print(f"orden clasico r de {a} mod {N} = {orden}")
print("recuperar r desde fases s/r con fracciones continuas:")
for s_r in sorted(set(np.round(fases, 6))):
    if s_r == 0: continue
    f = Fraction(float(s_r)).limit_denominator(N)
    print(f"  fase {s_r:.4f} -> {f}  (denominador {f.denominator})")
r = orden
if r % 2 == 0 and pow(a, r // 2, N) != N - 1:
    from math import gcd
    print(f"factores: gcd({a}^{r//2}-1, {N}) = {gcd(pow(a, r//2) - 1, N)},"
          f" gcd({a}^{r//2}+1, {N}) = {gcd(pow(a, r//2) + 1, N)}  -> {N} = 3 x 5")
print("(Shor real: QPE sobre U^(2^j) con aritmetica modular reversible; aqui solo se muestra la estructura)")
