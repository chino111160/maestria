"""Paso 14: entropia de entrelazamiento (Plenio y Virmani 2007, ec. 10 y 12, axiomas 1 y 2).

Se verifica con vector de estado exacto:
  1. S(rho) = -tr[rho log2 rho] calculada a mano (autovalores) coincide con qiskit.quantum_info.entropy.
  2. E(psi) = S(tr_B psi) = S(tr_A psi) para estados puros aleatorios bipartitos (sistemas de distinta dimension).
  3. Forma de Schmidt: los autovalores de rho_A son los alpha_i = (valores singulares de la matriz de amplitudes)^2,
     y E = -sum alpha_i log2 alpha_i  (esta formula la deduje yo; el articulo leido no la escribe).
  4. Axioma 1: el maximamente entrelazado de dos qudits da log2 d (d=2: 1 ebit).  Axioma 2: producto -> 0.
  5. Familia cos(t)|00> + sin(t)|11>: E = h(cos^2 t), entropia binaria.
  6. S(rho_A) NO es medida de entrelazamiento para estados mixtos: la mezcla clasica (|00><00|+|11><11|)/2 es
     separable (E=0) pero S(rho_A) = 1 bit.
NO se verifica: monotonia bajo LOCC, destilacion/coste, unicidad asintotica, medidas para mixtos (E_F, negatividad).
"""
import numpy as np
from qiskit.quantum_info import Statevector, DensityMatrix, partial_trace, entropy

rng = np.random.default_rng(11)


def S_mano(rho):
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-12]
    return float(-(w * np.log2(w)).sum())


def estado(dA, dB):
    v = rng.normal(size=dA * dB) + 1j * rng.normal(size=dA * dB)
    return v / np.linalg.norm(v)


def reducidos(v, dA, dB):
    M = v.reshape(dB, dA)                    # indice del sistema A = el menos significativo (convencion de Qiskit)
    rhoA = M.T @ M.conj()
    rhoB = M @ M.conj().T
    return rhoA, rhoB, M


print("== 1. S a mano vs qiskit.quantum_info.entropy ==")
dif = 0.0
for _ in range(5):
    r = DensityMatrix(Statevector(estado(2, 4)))
    rho = partial_trace(r, [1, 2]).data
    dif = max(dif, abs(S_mano(rho) - float(entropy(DensityMatrix(rho), base=2))))
print(f"  diferencia maxima en 5 casos: {dif:.2e}")

print("\n== 2. S(rho_A) = S(rho_B) en estados puros bipartitos ==")
for dA, dB in ((2, 2), (2, 4), (3, 5), (4, 4)):
    v = estado(dA, dB)
    rA, rB, _ = reducidos(v, dA, dB)
    print(f"  dA={dA}, dB={dB}: S(A) = {S_mano(rA):.6f}  S(B) = {S_mano(rB):.6f}  |tr rho_A - 1| = {abs(np.trace(rA) - 1):.1e}")

print("\n== 3. Forma de Schmidt (SVD de la matriz de amplitudes) ==")
v = estado(3, 5)
rA, rB, M = reducidos(v, 3, 5)
sv = np.linalg.svd(M, compute_uv=False)
alfa = sv ** 2
print("  alpha_i = valores singulares^2:", np.round(alfa, 5), "| suma =", round(alfa.sum(), 6))
print("  autovalores no nulos de rho_A :", np.round(np.sort(np.linalg.eigvalsh(rA))[::-1][:3], 5))
print("  autovalores no nulos de rho_B :", np.round(np.sort(np.linalg.eigvalsh(rB))[::-1][:3], 5))
print(f"  -sum alpha log2 alpha = {float(-(alfa[alfa > 1e-12] * np.log2(alfa[alfa > 1e-12])).sum()):.6f}  vs S(rho_A) = {S_mano(rA):.6f}")

print("\n== 4. Valores limite ==")
for d in (2, 3, 4):
    v = np.zeros(d * d, dtype=complex)
    for i in range(d):
        v[i * d + i] = 1 / np.sqrt(d)
    rA, _, _ = reducidos(v, d, d)
    print(f"  maximamente entrelazado d={d}: E = {S_mano(rA):.6f}   log2 d = {np.log2(d):.6f}")
prod = np.kron(np.array([1, 1j]) / np.sqrt(2), np.array([0.6, 0.8]))
rA, _, _ = reducidos(prod, 2, 2)
print(f"  producto: E = {S_mano(rA):.6f}")

print("\n== 5. Familia cos(t)|00> + sin(t)|11> ==")
h = lambda p: 0.0 if p in (0.0, 1.0) else float(-p * np.log2(p) - (1 - p) * np.log2(1 - p))
for t in (0.0, 0.3, np.pi / 8, np.pi / 4):
    v = np.zeros(4, dtype=complex)
    v[0], v[3] = np.cos(t), np.sin(t)
    rA, _, _ = reducidos(v, 2, 2)
    print(f"  t={t:.3f}: E = {S_mano(rA):.6f}   h(cos^2 t) = {h(np.cos(t) ** 2):.6f}")

print("\n== 6. Estado mixto: S(rho_A) no mide entrelazamiento ==")
rho = np.diag([0.5, 0, 0, 0.5]).astype(complex)          # (|00><00| + |11><11|)/2, separable
rhoA = partial_trace(DensityMatrix(rho), [1]).data
print(f"  mezcla clasica: separable (E=0), pero S(rho_A) = {S_mano(rhoA):.3f} bit")
print("(por eso la entropia de entrelazamiento se define para estados PUROS; para mixtos hay otras medidas)")
