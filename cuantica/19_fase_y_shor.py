"""Paso 19: estimacion de fase y algoritmo de Shor (curso IBM 'Fundamentals of quantum algorithms', Leccion 3).

Se verifica:
  1. QFT_N = (1/sqrt N) sum omega^(xy)|x><y| es unitaria, QFT_2 = H; el circuito H + controlled-phase + SWAP la implementa;
     conteo de puertas <= m^2 (el curso: s_m = m^2, recursion s_m = s_(m-1) + 2m - 1).
  2. Retroceso de fase con un qubit de control: p0 = cos^2(pi theta), p1 = sin^2(pi theta).
  3. QPE con m qubits de control: p_y = |2^-m sum_x e^(2 pi i x (theta - y/2^m))|^2 coincide con aplicar QFT^-1;
     cotas del curso: p_y >= 4/pi^2 si |theta - y/2^m| <= 2^-(m+1); p_y <= 1/4 si |theta - y/2^m| >= 2^-m.
  4. M_a: Z_21*, permutacion unitaria con identidad para x >= N, autovectores psi_j con autovalor omega_r^j, |1> = (1/sqrt r) sum psi_k.
  5. Ejemplo r = 6: m = 5 da 5/32 con prob ~68 % y recupera r = 6; m = 4 da 3/16 y falla.
  6. Fracciones continuas: |y/2^m - k/r| < 1/(2N^2) => a lo sumo una fraccion u/v con v < N; con varias muestras, lcm de denominadores = r.
  7. Algoritmo clasico completo de Shor sobre el orden: para N impar compuesto no potencia de primo, P(no fallar) >= 1/2 con a al azar;
     N = 9 (potencia de primo) lo incumple (la hipotesis es necesaria).
NO se verifica: el coste O(n^3) ni la implementacion de M_a en O(n^2) con circuitos.
"""
import math
from fractions import Fraction
from itertools import product

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

rng = np.random.default_rng(19)


def qft_mat(N):
    w = np.exp(2j * np.pi / N)
    return np.array([[w ** (x * y) for x in range(N)] for y in range(N)]) / np.sqrt(N)


print("== 1. QFT ==")
print("  QFT_2 == H:", np.allclose(qft_mat(2), np.array([[1, 1], [1, -1]]) / np.sqrt(2)))
for N in (3, 4, 8, 16):
    Q = qft_mat(N)
    print(f"  QFT_{N} unitaria: {np.allclose(Q.conj().T @ Q, np.eye(N))}", end=" | ")
print()


def circuito_qft(m):
    qc = QuantumCircuit(m)
    for j in reversed(range(m)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp(np.pi / 2 ** (j - k), k, j)
    for i in range(m // 2):
        qc.swap(i, m - 1 - i)
    return qc


for m in (1, 2, 3, 4, 5):
    qc = circuito_qft(m)
    s_rec = 1
    for k in range(2, m + 1):
        s_rec += 2 * k - 1
    print(f"  m={m}: circuito (H + CP + SWAP) == DFT: {np.allclose(Operator(qc).data, qft_mat(2 ** m))} | puertas {len(qc.data)} <= m^2 = {m * m} | recursion del curso s_m = {s_rec}")

print("\n== 2. Retroceso de fase con un qubit ==")
for th in (0.0, 0.25, 0.5, 0.8):
    amp0, amp1 = (1 + np.exp(2j * np.pi * th)) / 2, (1 - np.exp(2j * np.pi * th)) / 2
    print(f"  theta={th}: p0={abs(amp0) ** 2:.4f} cos^2(pi th)={np.cos(np.pi * th) ** 2:.4f} | p1={abs(amp1) ** 2:.4f} sin^2={np.sin(np.pi * th) ** 2:.4f}")

print("\n== 3. QPE ==")


def p_qpe(theta, m):
    N = 2 ** m
    v = np.exp(2j * np.pi * np.arange(N) * theta) / np.sqrt(N)
    return np.abs(qft_mat(N).conj().T @ v) ** 2


def p_formula(theta, m):
    N = 2 ** m
    return np.array([abs(np.mean(np.exp(2j * np.pi * np.arange(N) * (theta - y / N)))) ** 2 for y in range(N)])


mx = 0.0
for _ in range(100):
    m = int(rng.integers(2, 8))
    th = rng.uniform()
    mx = max(mx, np.abs(p_qpe(th, m) - p_formula(th, m)).max())
print(f"  max |QFT^-1 - formula del curso| en 100 casos: {mx:.1e}")
print("  theta = y/2^m: la medida da y con certeza:", all(np.isclose(p_qpe(y / 16, 4)[y], 1) for y in range(16)))
peor_buena, mayor_mala = 1.0, 0.0
for _ in range(2000):
    m = int(rng.integers(2, 9))
    N = 2 ** m
    th = rng.uniform()
    p = p_qpe(th, m)
    for y in range(N + 1):
        d = th - y / N
        d = (d + 0.5) % 1 - 0.5                                         # distancia circular
        py = p[y % N]
        if abs(d) <= 2 ** -(m + 1):
            peor_buena = min(peor_buena, py)
        if abs(d) >= 2 ** -m:
            mayor_mala = max(mayor_mala, py)
print(f"  menor p_y con |theta - y/2^m| <= 2^-(m+1): {peor_buena:.4f}  (cota 4/pi^2 = {4 / np.pi ** 2:.4f})")
print(f"  mayor p_y con |theta - y/2^m| >= 2^-m    : {mayor_mala:.4f}  (cota 1/4)")
th2 = max((p_qpe(t, 2).max(), t) for t in np.linspace(0, 1, 2001))
mn2 = min(p_qpe(t, 2).max() for t in np.linspace(0, 1, 2001))
print(f"  m=2: probabilidad del resultado mas probable, minimo sobre theta = {mn2:.4f} (el curso: algo mayor que 40 %)")

print("\n== 4. M_a para N = 21 ==")
N, n = 21, 5
print("  Z_21* =", [x for x in range(1, N) if math.gcd(x, N) == 1], "(12 elementos)")


def M(a, N, n):
    U = np.zeros((2 ** n, 2 ** n))
    for x in range(2 ** n):
        U[(a * x) % N if x < N else x, x] = 1
    return U


U = M(2, N, n)
print("  M_2 unitaria (permutacion):", np.allclose(U @ U.T, np.eye(2 ** n)))
a = 2
r = next(k for k in range(1, N) if pow(a, k, N) == 1)
print(f"  orden de 2 mod 21 = {r}")
w = np.exp(2j * np.pi / r)
ok = True
psi = []
for j in range(r):
    v = np.zeros(2 ** n, dtype=complex)
    for k in range(r):
        v[pow(a, k, N)] += w ** (-j * k) / np.sqrt(r)
    psi.append(v)
    ok &= np.allclose(U @ v, w ** j * v)
print("  M_a psi_j = omega_r^j psi_j para j = 0..r-1:", bool(ok))
uno = np.zeros(2 ** n)
uno[1] = 1
print("  |1> = (1/sqrt r) sum_k psi_k:", np.allclose(sum(psi) / np.sqrt(r), uno))

print("\n== 5. Ejemplo r = 6 ==")
for m in (5, 4):
    p = p_qpe(1 / 6, m)
    y = int(p.argmax())
    print(f"  m={m}: mejor aproximante {y}/{2 ** m}, prob {p[y]:.4f}; round(2^m / y) = {int(np.floor(2 ** m / y + 0.5))}")
Nn = 21
print(f"  condicion |y/2^m - 1/r| < 1/(2 r (r+1)) = {1 / (2 * 6 * 7):.4f}: m=5 -> {abs(5 / 32 - 1 / 6):.4f}; m=4 -> {abs(3 / 16 - 1 / 6):.4f}")

print("\n== 6. Fracciones continuas ==")
N = 21
fracs = sorted({Fraction(u, v) for v in range(1, N) for u in range(0, v + 1)})
dmin = min(float(b - a) for a, b in zip(fracs, fracs[1:]))
print(f"  distancia minima entre fracciones distintas con denominador < N={N}: {dmin:.6f} > 1/N^2 = {1 / N ** 2:.6f}")
m = 2 * 5 + 1                                                              # m = 2 lg(N) + 1 = 11
r = 6
dist = np.zeros(2 ** m)
for k in range(r):
    dist += p_qpe(k / r, m) / r
exito, T = 0, 4000
for _ in range(T):
    ys = rng.choice(2 ** m, 3, p=dist)
    dens = [Fraction(int(y), 2 ** m).limit_denominator(N - 1).denominator for y in ys]
    L = 1
    for d in dens:
        L = L * d // math.gcd(L, d)
    exito += (L == r)
print(f"  N=21, a=2, r=6, m={m}: el lcm de los denominadores de 3 muestras da r en {exito / T:.4f} de los casos")
exito1 = sum(Fraction(int(y), 2 ** m).limit_denominator(N - 1).denominator == r for y in rng.choice(2 ** m, T, p=dist)) / T
print(f"  con 1 sola muestra el denominador es r en {exito1:.4f} (solo si gcd(k, r) = 1)")

print("\n== 7. Algoritmo clasico de Shor: probabilidad de no fallar ==")


def orden(a, N):
    return next(k for k in range(1, N + 1) if pow(a, k, N) == 1)


def exito_a(a, N):
    d = math.gcd(a, N)
    if d > 1:
        return True
    r = orden(a, N)
    if r % 2:
        return False
    x = (pow(a, r // 2, N) - 1) % N
    return math.gcd(x, N) > 1


def potencia_de_primo(N):
    for p in range(2, N + 1):
        if N % p == 0:
            while N % p == 0:
                N //= p
            return N == 1
    return False


peor, N_peor = 1.0, None
for N in range(15, 400, 2):
    if potencia_de_primo(N) or all(N % p for p in range(2, int(N ** 0.5) + 1)):
        continue
    f = sum(exito_a(a, N) for a in range(2, N)) / (N - 2)
    if f < peor:
        peor, N_peor = f, N
print(f"  N impar compuesto, no potencia de primo, 15 <= N < 400: fraccion minima de a que no fallan = {peor:.3f} (N = {N_peor}); el curso: >= 1/2")
print(f"  N = 9 (potencia de primo): {sum(exito_a(a, 9) for a in range(2, 9))}/7 valores de a no fallan = {sum(exito_a(a, 9) for a in range(2, 9)) / 7:.3f} < 1/2")
N = 21
print("  N=21: a y orden:", {a: orden(a, N) for a in range(2, N) if math.gcd(a, N) == 1}, "| a=2 (r=6): gcd(2^3 - 1, 21) =", math.gcd(2 ** 3 - 1, 21))
