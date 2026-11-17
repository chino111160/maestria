"""Paso 20: algoritmo de Grover (curso IBM 'Fundamentals of quantum algorithms', Leccion 4).

Se verifica:
  1. G = H^n Z_OR H^n Z_f = (2|u><u| - I) Z_f; Z_OR = 2|0><0| - I; G^t|u> = cos((2t+1)th)|A0> + sin((2t+1)th)|A1>.
  2. Tabla p(N,1) con t = floor(pi/(4 th)): valores del curso; cotas p >= 1-1/N, p >= 1/2.
  3. s = 4 soluciones: usar el t de s = 1 hunde el exito; con el t correcto vuelve a ser alto; cotas p >= 1-s/N y p >= s/N.
  4. Numero desconocido de soluciones: t uniforme en {1..floor(pi sqrt(N)/4)} acierta con prob > 40 %; esquema T <- ceil(5T/4).
  5. Circuito de Qiskit (Operator) para n = 3 contra la matriz directa.
NO se verifica: la cota inferior Omega(sqrt N), ni la 'asintotica' O(sqrt(N/s)) mas alla de los tamanos probados.
"""
import math

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector

rng = np.random.default_rng(20)


def grover_G(N, sols):
    f = np.zeros(N)
    f[list(sols)] = 1
    Zf = np.diag((-1.0) ** f)
    u = np.ones(N) / np.sqrt(N)
    return (2 * np.outer(u, u) - np.eye(N)) @ Zf, u


def p_exito(N, s, t=None):
    th = math.asin(math.sqrt(s / N))
    if t is None:
        t = math.floor(math.pi / (4 * th))
    return math.sin((2 * t + 1) * th) ** 2


print("== 1. Estructura de G ==")
n, N = 3, 8
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
Hn = np.kron(np.kron(H, H), H)
Zor = 2 * np.outer(np.eye(N)[0], np.eye(N)[0]) - np.eye(N)
u = np.ones(N) / np.sqrt(N)
print("  H^n Z_OR H^n == 2|u><u| - I:", np.allclose(Hn @ Zor @ Hn, 2 * np.outer(u, u) - np.eye(N)))
sols = {5, 2}
G, u = grover_G(N, sols)
th = math.asin(math.sqrt(len(sols) / N))
A1 = np.zeros(N); A1[list(sols)] = 1; A1 /= np.linalg.norm(A1)
A0 = np.ones(N) - (A1 * math.sqrt(len(sols)))
A0 /= np.linalg.norm(A0)
print("  |u> = cos th |A0> + sin th |A1>:", np.allclose(u, math.cos(th) * A0 + math.sin(th) * A1))
ok = True
v = u.copy()
for t in range(0, 7):
    ok &= np.allclose(v, math.cos((2 * t + 1) * th) * A0 + math.sin((2 * t + 1) * th) * A1)
    v = G @ v
print("  G^t|u> sigue la formula del curso (t = 0..6):", bool(ok))
# G rota 2 theta en el plano (A0, A1)
B = np.stack([A0, A1])
Gm = B @ G @ B.T
R = np.array([[math.cos(2 * th), -math.sin(2 * th)], [math.sin(2 * th), math.cos(2 * th)]])
print("  G restringida al plano = rotacion de 2 theta:", np.allclose(Gm, R))

print("\n== 2. Una solucion: tabla y cotas ==")
for Nn in (2, 4, 8, 16, 1024, 65536):
    print(f"  p({Nn},1) = {p_exito(Nn, 1):.10f}")
print("  p(N,1) >= 1 - 1/N para N = 2^1..2^20:", all(p_exito(2 ** k, 1) >= 1 - 2 ** -k - 1e-12 for k in range(1, 21)))
print("  p(N,1) >= 1/2:", all(p_exito(2 ** k, 1) >= 0.5 - 1e-12 for k in range(1, 21)))
print("  no monotona (p(4)=1 > p(8)):", p_exito(4, 1) > p_exito(8, 1))
print("  t <= (pi/4) sqrt(N) con N = 2^20:", math.floor(math.pi / (4 * math.asin(2 ** -10))), "<=", math.pi / 4 * 2 ** 10)

print("\n== 3. s = 4 ==")
for Nn in (8, 16, 65536):
    t1 = math.floor(math.pi / (4 * math.asin(math.sqrt(1 / Nn))))
    print(f"  N={Nn}: con el t de s=1 (t={t1}) p = {p_exito(Nn, 4, t1):.7f}")
for Nn in (32, 65536):
    print(f"  N={Nn}: con el t correcto p(N,4) = {p_exito(Nn, 4):.10f}")
bien = True
for k in range(3, 21):
    for s in (1, 2, 3, 4, 7, 2 ** (k - 1) - 1, 2 ** (k - 1)):
        if 1 <= s < 2 ** k:
            p = p_exito(2 ** k, s)
            bien &= p >= max(1 - s / 2 ** k, s / 2 ** k) - 1e-12 or p >= s / 2 ** k - 1e-12
b1 = all(p_exito(2 ** k, s) >= 1 - s / 2 ** k - 1e-12 for k in range(3, 21) for s in (1, 2, 4, 7) if s < 2 ** k)
b2 = all(p_exito(2 ** k, s) >= s / 2 ** k - 1e-12 for k in range(2, 21) for s in (1, 2, 4, 7, 2 ** (k - 1)) if s <= 2 ** k)
print("  p >= 1 - s/N (s in 1,2,4,7):", b1, "| p >= s/N:", b2)
print("  t <= (pi/4) sqrt(N/s) (N=2^16):", all(math.floor(math.pi / (4 * math.asin(math.sqrt(s / 2 ** 16)))) <= math.pi / 4 * math.sqrt(2 ** 16 / s) for s in (1, 4, 16, 100)))

print("\n== 4. Numero desconocido de soluciones ==")
peor = 1.0
for k in range(4, 21, 2):
    Nn = 2 ** k
    Tm = math.floor(math.pi * math.sqrt(Nn) / 4)
    for s in (1, 2, 5, 17, Nn // 4):
        if s >= Nn:
            continue
        th_ = math.asin(math.sqrt(s / Nn))
        prom = np.mean([math.sin((2 * t + 1) * th_) ** 2 for t in range(1, Tm + 1)])
        peor = min(peor, prom)
print(f"  t uniforme en 1..floor(pi sqrt(N)/4): minimo exito medio observado = {peor:.4f} (curso: > 40 %)")


def consultas(N, s, T_next, rng):
    """Esquema con T creciente; devuelve (consultas, encontro)."""
    th_ = math.asin(math.sqrt(s / N)) if s else 0.0
    cota = math.ceil(math.pi * math.sqrt(N) / 4)
    T, total = 1.0, 0
    while True:
        t = int(rng.integers(1, math.ceil(T) + 1))
        total += t + 1                     # t aplicaciones de G + 1 comprobacion de f
        if rng.random() < math.sin((2 * t + 1) * th_) ** 2:
            return total, True
        if math.ceil(T) >= cota and total > 40 * cota:
            return total, False
        T = min(T_next(T), cota)


for nombre, nxt in (("T <- ceil(5T/4)", lambda T: math.ceil(5 * T / 4)), ("T <- 2T", lambda T: 2 * T)):
    N = 2 ** 14
    fila = []
    for s in (1, 4, 64):
        q = [consultas(N, s, nxt, rng)[0] for _ in range(400)]
        fila.append(f"s={s}: media {np.mean(q):.0f} (sqrt(N/s)={math.sqrt(N / s):.0f})")
    print(f"  {nombre}, N={N}: " + " | ".join(fila))

print("\n== 5. Circuito de Qiskit, n = 3, solucion {5} ==")
qc = QuantumCircuit(3)
qc.h([0, 1, 2])
t = 2


def oraculo(qc, x):
    bits = format(x, "03b")[::-1]
    for i, b in enumerate(bits):
        if b == "0":
            qc.x(i)
    qc.h(2); qc.ccx(0, 1, 2); qc.h(2)
    for i, b in enumerate(bits):
        if b == "0":
            qc.x(i)


for _ in range(t):
    oraculo(qc, 5)
    qc.h([0, 1, 2]); qc.x([0, 1, 2]); qc.h(2); qc.ccx(0, 1, 2); qc.h(2); qc.x([0, 1, 2]); qc.h([0, 1, 2])
sv = Statevector(qc)
pr = sv.probabilities()
G1, u1 = grover_G(8, {5})
v = u1.copy()
for _ in range(t):
    v = G1 @ v
# el circuito difiere de G por una fase global (-1) por iteracion en Z_OR; se compara por probabilidades
print(f"  P(5) circuito = {pr[5]:.6f} | matriz = {v[5] ** 2:.6f} | p(8,1) del curso = {p_exito(8, 1):.6f}")
print("  distribuciones iguales:", np.allclose(pr, v ** 2))
