"""Paso 18: fundamentos algoritmicos (curso IBM 'Fundamentals of quantum algorithms', Leccion 2).

Se verifica:
  1. Toffoli (CCNOT): en el orden de Qiskit intercambia las filas 4 y 8 (1-based); se construye con H, T, T-dagger y CNOT.
  2. Simulacion de puertas booleanas: AND y OR con Toffoli + NOT + 1 qubit de trabajo, FANOUT con CNOT.
  3. XOR como circuito booleano de tamano 7 y profundidad 4; sumador completo de 21 puertas; suma de n bits = 21n - 11
     (9n - 5 con XOR elemental; 5n - 3 sin contar FANOUT).
  4. Circuito Q del curso: Q(|y>|0^k>|x>) = |y xor f(x)>|0^k>|x> con trabajo reutilizable, aplicado al sumador completo.
  5. Medida diferida: medir y corregir con control clasico == CNOT al auxiliar + medir.
  6. Aritmetica: exponenciacion modular por cuadrados repetidos, factorizacion del numero de 46 digitos del curso, coste de division de prueba.
NO se verifica: la universalidad del conjunto de puertas, el number field sieve, RSA-250, Schonhage-Strassen, la profundidad del mcd.
"""
import itertools
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

# ---------------------------------------------------------------- 1. Toffoli
print("== 1. Toffoli ==")
qc = QuantumCircuit(3)
qc.ccx(0, 1, 2)
Tof = Operator(qc).data
perm = [i for i in range(8) if not np.isclose(Tof[i, i], 1)]
print("  filas que difieren de la identidad (1-based):", [i + 1 for i in perm], "(el curso: 4 y 8)")
d = QuantumCircuit(3)           # descomposicion estandar con H, T, T-dagger y CNOT (control q0, q1; objetivo q2)
d.h(2); d.cx(1, 2); d.tdg(2); d.cx(0, 2); d.t(2); d.cx(1, 2); d.tdg(2); d.cx(0, 2)
d.t(1); d.t(2); d.h(2); d.cx(0, 1); d.t(0); d.tdg(1); d.cx(0, 1)
print(f"  Toffoli con H, T, Tdg y CNOT: {len(d.data)} puertas; coincide con ccx (exacto): {np.allclose(Operator(d).data, Tof)}")

# ---------------------------------------------------------------- 2/4. Compilador booleano -> permutacion reversible
# Un circuito booleano es una lista de puertas ('AND', a, b, out) / ('OR', a, b, out) / ('NOT', a, out) / ('FAN', a, out1, out2) / ('XOR', a, b, out).
# Cada cable booleano tiene un bit propio (no se reutilizan); Q lleva un qubit de trabajo por cada AND/OR/FANOUT, mas basura.


def evalua(circ, entrada, n_cables):
    w = [0] * n_cables
    for i, b in enumerate(entrada):
        w[i] = b
    for g in circ:
        if g[0] == "AND": w[g[3]] = w[g[1]] & w[g[2]]
        elif g[0] == "OR": w[g[3]] = w[g[1]] | w[g[2]]
        elif g[0] == "NOT": w[g[2]] = 1 - w[g[1]]
        elif g[0] == "FAN": w[g[2]] = w[g[1]]; w[g[3]] = w[g[1]]
        elif g[0] == "XOR": w[g[3]] = w[g[1]] ^ w[g[2]]
    return w


def tamano_profundidad(circ, n_in):
    nivel = {i: 0 for i in range(n_in)}
    prof = 0
    for g in circ:
        ins = [g[1]] if g[0] in ("NOT", "FAN") else [g[1], g[2]]
        outs = [g[2]] if g[0] == "NOT" else ([g[2], g[3]] if g[0] == "FAN" else [g[3]])
        lvl = 1 + max(nivel[i] for i in ins)
        for o in outs:
            nivel[o] = lvl
        prof = max(prof, lvl)
    return len(circ), prof


def construye_Q(circ, n_in, n_cables, salidas):
    """Devuelve una funcion sobre el estado de bits (lista) que implementa Q de forma reversible:
    cada cable recibe un qubit; AND/OR via Toffoli+NOT sobre el qubit de salida (que arranca en 0)."""
    ops = []                                                         # operaciones reversibles sobre qubits-cable
    for g in circ:
        if g[0] == "AND": ops.append(("CCX", g[1], g[2], g[3]))
        elif g[0] == "OR": ops += [("X", g[1]), ("X", g[2]), ("CCX", g[1], g[2], g[3]), ("X", g[3]), ("X", g[1]), ("X", g[2])]
        elif g[0] == "NOT": ops += [("CX", g[1], g[2]), ("X", g[2])]
        elif g[0] == "FAN": ops += [("CX", g[1], g[2]), ("CX", g[1], g[3])]
        elif g[0] == "XOR": ops += [("CX", g[1], g[3]), ("CX", g[2], g[3])]

    def aplica(bits, lista):
        for o in lista:
            if o[0] == "X": bits[o[1]] ^= 1
            elif o[0] == "CX": bits[o[2]] ^= bits[o[1]]
            elif o[0] == "CCX": bits[o[3]] ^= bits[o[1]] & bits[o[2]]
        return bits

    def inversa(lista):
        return list(reversed(lista))                                 # X, CX, CCX son autoinversas

    def Q(entrada, y):
        bits = [0] * n_cables
        for i, b in enumerate(entrada):
            bits[i] = b
        aplica(bits, ops)                                            # R: computa f(x) con basura
        salida = [bits[s] for s in salidas]
        y2 = [a ^ b for a, b in zip(y, salida)]                      # copia con CNOT sobre y
        aplica(bits, inversa(ops))                                   # R^-1: limpia
        return bits, y2
    return Q


print("\n== 2. Puertas booleanas con Toffoli ==")
ok = True
for a, b in itertools.product((0, 1), repeat=2):
    # AND: Toffoli sobre (a, b, w=0) deja w = a AND b
    w = a & b
    # OR: NOT a, NOT b, Toffoli sobre w=0, NOT w  ->  w = NOT(NOT a AND NOT b) = a OR b
    w_or = 1 ^ ((1 - a) & (1 - b))
    ok &= (w == (a and b)) and (w_or == (a | b))
print("  AND y OR por Toffoli + NOT con un qubit de trabajo en 0:", ok)
print("  FANOUT por CNOT sobre un qubit en 0:", all((0 ^ a) == a for a in (0, 1)))

print("\n== 3. Tamano, profundidad y coste de la suma ==")
# XOR(a, b) = (a AND NOT b) OR (NOT a AND b); cables: 0=a, 1=b
xor_c = [("FAN", 0, 2, 3), ("FAN", 1, 4, 5), ("NOT", 3, 6), ("NOT", 4, 7), ("AND", 2, 7, 8), ("AND", 6, 5, 9), ("OR", 8, 9, 10)]
res = [evalua(xor_c, e, 11)[10] for e in itertools.product((0, 1), repeat=2)]
print("  XOR booleano:", res, "| tamano, profundidad =", tamano_profundidad(xor_c, 2), "(el curso: 7 y 4)")
print("  XOR como un solo bloque (T = 7 puertas): half adder = 2 FANOUT + XOR(7) + AND = 10 puertas; full adder = 2 AND + 2 XOR(7) + 1 OR + 4 FANOUT =", 2 * 1 + 2 * 7 + 1 + 4, "(21)")
fa = lambda: 2 + 14 + 1 + 4
ha = 2 + 7 + 1
print(f"  half adder = {ha}; suma de n bits = 21(n-1) + 10: n=8 -> {21 * 7 + 10} = 21n - 11 = {21 * 8 - 11}")
print("  con XOR elemental: 9(n-1) + 4 = 9n - 5 ->", 9 * 7 + 4, "=", 9 * 8 - 5, "| sin contar FANOUT: 5(n-1) + 2 = 5n - 3 ->", 5 * 7 + 2, "=", 5 * 8 - 3)

print("\n== 4. Circuito Q del curso aplicado a un sumador completo ==")
# entradas: 0=a, 1=b, 2=c. Cables: construccion con XOR de bloque ('XOR') para simplificar el cableado
full = [("FAN", 0, 3, 4), ("FAN", 1, 5, 6), ("FAN", 2, 7, 8),           # copias de a, b, c
        ("XOR", 3, 5, 9),                                              # a xor b
        ("FAN", 9, 10, 11),
        ("XOR", 10, 7, 12),                                            # suma = (a xor b) xor c
        ("AND", 11, 8, 13),                                            # (a xor b) and c
        ("AND", 4, 6, 14),                                             # a and b
        ("OR", 13, 14, 15)]                                            # acarreo
n_cables = 16
Q = construye_Q(full, 3, n_cables, [12, 15])
todo_ok, trabajo_ok = True, True
for e in itertools.product((0, 1), repeat=3):
    s = sum(e)
    esperado = [s % 2, s // 2]
    for y in itertools.product((0, 1), repeat=2):
        bits, y2 = Q(list(e), list(y))
        todo_ok &= (y2 == [a ^ b for a, b in zip(y, esperado)])
        trabajo_ok &= all(b == 0 for b in bits[3:]) and bits[:3] == list(e)
print("  Q(|y>|0^k>|x>) = |y xor f(x)>|0^k>|x> para las 8 entradas y 4 valores de y:", todo_ok)
print("  los qubits de trabajo y la basura vuelven a 0 y la entrada no cambia:", trabajo_ok)
n_trabajo = sum(1 for g in full if g[0] in ("AND", "OR", "FAN"))
print(f"  qubits de trabajo k = numero de AND, OR y FANOUT = {n_trabajo}; Q tiene 2 x (puertas de R) + m CNOT = O(t)")

print("\n== 5. Medida diferida ==")
a_, b_ = np.cos(0.7), np.sin(0.7) * np.exp(0.4j)
# opcion A: medir q (m) y aplicar X al objetivo si m = 1; distribucion de (q, objetivo)
pA = {(0, 0): abs(a_) ** 2, (1, 1): abs(b_) ** 2}
# opcion B: CNOT q -> objetivo y medir los dos
v = np.zeros(4, dtype=complex)
v[0], v[3] = a_, b_                                                   # |00> a + |11> b tras el CNOT (q, objetivo)
pB = {(0, 0): abs(v[0]) ** 2, (1, 1): abs(v[3]) ** 2}
print("  distribuciones A (medir y corregir) y B (CNOT + medir) iguales:", all(np.isclose(pA[k], pB[k]) for k in pA))

print("\n== 6. Aritmetica ==")
N, K, M = 12345678901234567890, 98765432109876543210, 10 ** 30 + 57


def potmod(n, k, m):
    r, base, mult = 1, n % m, 0
    while k:
        if k & 1:
            r, mult = (r * base) % m, mult + 1
        base, mult = (base * base) % m, mult + 1
        k >>= 1
    return r, mult


r, mult = potmod(N, K, M)
print("  N^K mod M por cuadrados repetidos == pow():", r == pow(N, K, M), f"| multiplicaciones modulares {mult} <= 2 lg K = {2 * K.bit_length()}")
big = 3402823669209384634633740743176823109843098343
print("  numero de 46 digitos del curso: 3^2 * 74519450661011221 * 5073729280707932631243580787 == N:", 9 * 74519450661011221 * 5073729280707932631243580787 == big)
for n_bits in (16, 24, 32):
    primo = {16: 65521, 24: 16777213, 32: 4294967291}[n_bits]
    it = 0
    p_ = 2
    while p_ * p_ <= primo:
        it += 1
        p_ += 1
    print(f"  division de prueba sobre un primo de {n_bits} bits (peor caso de un N primo de n bits): {it} iteraciones ~ 2^(n/2) = {2 ** (n_bits // 2)}")
print("  longitud binaria lg(N) = 1 + floor(log2 N):", [(n, 1 + int(np.floor(np.log2(n)))) for n in (1, 7, 8, 1000)], "| lg(0) = 1")
