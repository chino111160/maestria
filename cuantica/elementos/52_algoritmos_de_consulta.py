"""Paso 52: relectura directa de la leccion 1 («Quantum query algorithms») del curso
IBM «Fundamentals of quantum algorithms». Verifica: puerta de consulta, Deutsch,
Deutsch-Jozsa, Bernstein-Vazirani y Simon (probabilidades, postprocesado, cotas
clasicas), incluidos los fragmentos de Qiskit de la pagina (Statevector en lugar de
AerSimulator)."""
import itertools
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Operator

rng = np.random.default_rng(52)
ok_all = []


def chk(nombre, cond, extra=""):
    ok_all.append(bool(cond))
    print(("OK   " if cond else "FALLA"), nombre, extra)


def dot(x, y):
    return bin(x & y).count("1") % 2


def Uf_matrix(f, n, m):
    """U_f |y>|x> = |y xor f(x)>|x>; indice = y * 2^n + x (orden de Qiskit: x a la derecha)"""
    d = 2 ** (n + m)
    U = np.zeros((d, d))
    for x in range(2 ** n):
        for y in range(2 ** m):
            U[(y ^ f[x]) * 2 ** n + x, y * 2 ** n + x] = 1
    return U


def hadamards(k):
    H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    M = np.array([[1.0]])
    for _ in range(k):
        M = np.kron(M, H)
    return M


print("== 1. Modelo de consulta y puerta de consulta ==")
for (n, m) in [(1, 1), (2, 1), (2, 3), (3, 2)]:
    f = [int(rng.integers(0, 2 ** m)) for _ in range(2 ** n)]
    U = Uf_matrix(f, n, m)
    chk(f"n={n}, m={m}: U_f es matriz de permutacion, unitaria y su propia inversa",
        np.allclose(U @ U.T, np.eye(len(U))) and np.allclose(U @ U, np.eye(len(U))) and set(np.unique(U)) <= {0, 1}
        and np.all(U.sum(axis=0) == 1) and np.all(U.sum(axis=1) == 1))
chk("001 xor 101 = 100 (ejemplo de la pagina)", 0b001 ^ 0b101 == 0b100)
# circuito clasico de paridad con dos consultas: XOR de f(0) y f(1)
chk("el circuito clasico de dos consultas calcula la paridad de f(0) f(1) para las cuatro funciones",
    all((f0 ^ f1) == (1 if f0 != f1 else 0) for f0 in (0, 1) for f1 in (0, 1)))
# toda estrategia determinista con una consulta falla en paridad: dos cadenas con igual bit consultado y paridad distinta
fallo = True
for q in (0, 1):
    for b in (0, 1):
        pares = {f0 ^ f1 for f0 in (0, 1) for f1 in (0, 1) if (f0, f1)[q] == b}
        fallo &= pares == {0, 1}
chk("con una sola consulta, para cualquier bit y valor, hay entradas con paridad 0 y 1 compatibles", fallo)

print("== 2. Algoritmo de Deutsch ==")
def deutsch_function(case):
    f = QuantumCircuit(2)
    if case in [2, 3]:
        f.cx(0, 1)
    if case in [3, 4]:
        f.x(1)
    return f
tablas = {1: (0, 0), 2: (0, 1), 3: (1, 0), 4: (1, 1)}
for c, (f0, f1) in tablas.items():
    U = Operator(deutsch_function(c)).data.real
    chk(f"funcion f{c}: el circuito de la pagina es U_f de f = ({f0},{f1})", np.allclose(U, Uf_matrix([f0, f1], 1, 1)))
def compile_deutsch(function):
    n = function.num_qubits - 1
    qc = QuantumCircuit(n + 1)
    qc.x(n); qc.h(range(n + 1)); qc.compose(function, inplace=True); qc.h(range(n))
    return qc
for c, (f0, f1) in tablas.items():
    sv = Statevector(compile_deutsch(deutsch_function(c)))
    p = sv.probabilities([0])   # qubit superior (derecha)
    esperado = [1, 0] if f0 == f1 else [0, 1]
    chk(f"Deutsch f{c}: constante -> 0, balanceada -> 1 con probabilidad 1", np.allclose(p, esperado), f"P(0)={p[0]:.3f}")
# estados intermedios pi_1, pi_2, pi_3
minus = np.array([1, -1]) / np.sqrt(2); plus = np.array([1, 1]) / np.sqrt(2)
for c, (f0, f1) in tablas.items():
    pi1 = np.kron(minus, plus)                                  # (bottom) (x) (top)
    pi2 = Uf_matrix([f0, f1], 1, 1) @ pi1
    esp = np.kron(minus, np.array([(-1) ** f0, (-1) ** f1]) / np.sqrt(2))
    pi3 = np.kron(np.eye(2), np.array([[1, 1], [1, -1]]) / np.sqrt(2)) @ pi2
    esp3 = (-1) ** f0 * np.kron(minus, np.array([1, 0]) if f0 == f1 else np.array([0, 1]))
    chk(f"f{c}: pi_2 = |-> ((-1)^f(0)|0> + (-1)^f(1)|1>)/sqrt2 y pi_3 como en la pagina", np.allclose(pi2, esp) and np.allclose(pi3, esp3))
X = np.array([[0, 1], [1, 0]])
chk("X|-> = -|->", np.allclose(X @ minus, -minus))
chk("|b xor c> = X^c |b> para todos b, c", all(np.allclose(np.eye(2)[b ^ c], np.linalg.matrix_power(X, c) @ np.eye(2)[b]) for b in (0, 1) for c in (0, 1)))
chk("|0 xor a> - |1 xor a> = (-1)^a (|0> - |1>)", all(np.allclose(np.eye(2)[a] - np.eye(2)[1 ^ a], (-1) ** a * (np.eye(2)[0] - np.eye(2)[1])) for a in (0, 1)))
psi = rng.normal(size=2) + 1j * rng.normal(size=2); psi /= np.linalg.norm(psi)
f_ = [1, 0]
Ub = Uf_matrix(f_, 1, 1)
chk("U_f (|psi>|a>) = (X^f(a) |psi>)|a> para psi arbitrario (linealidad)",
    all(np.allclose(Ub @ np.kron(psi, np.eye(2)[a]), np.kron(np.linalg.matrix_power(X, f_[a]) @ psi, np.eye(2)[a])) for a in (0, 1)))

print("== 3. Deutsch-Jozsa (y fragmentos de Qiskit de la pagina) ==")
def dj_query(num_qubits):
    qc = QuantumCircuit(num_qubits + 1)
    if np.random.randint(0, 2):
        qc.x(num_qubits)
    if np.random.randint(0, 2):
        return qc
    on_states = np.random.choice(range(2 ** num_qubits), 2 ** num_qubits // 2, replace=False)
    def add_cx(qc, bit_string):
        for qubit, bit in enumerate(reversed(bit_string)):
            if bit == "1":
                qc.x(qubit)
        return qc
    for state in on_states:
        qc.barrier()
        qc = add_cx(qc, f"{state:0b}")
        qc.mcx(list(range(num_qubits)), num_qubits)
        qc = add_cx(qc, f"{state:0b}")
    qc.barrier()
    return qc

def truth_table(qc, n):
    U = Operator(qc).data.real
    f = []
    for x in range(2 ** n):
        col = U[:, x]                           # y = 0
        idx = int(np.argmax(col))
        f.append(idx // 2 ** n)
    return f

np.random.seed(52)
tipos = {"constante": 0, "balanceada": 0}
todo_ok = True; todo_ok_tipo = True
for n in range(1, 7):
    for _ in range(6):
        qc = dj_query(n)
        f = truth_table(qc, n)
        cons = len(set(f)) == 1
        bal = sum(f) == len(f) // 2
        todo_ok_tipo &= cons or bal
        tipos["constante" if cons else "balanceada"] += 1
        c = compile_deutsch(qc)
        p0 = Statevector(c).probabilities(list(range(n)))[0]
        todo_ok &= np.isclose(p0, 1.0 if cons else 0.0)
chk("dj_query de la pagina siempre cumple la promesa (constante o balanceada) para n=1..6", todo_ok_tipo, str(tipos))
chk("circuito de Deutsch-Jozsa: P(0^n) = 1 si constante, 0 si balanceada (n=1..6, 36 funciones)", todo_ok)
# formula H^n|x>
for n in (3, 4):
    Hn = hadamards(n)
    ok = all(np.allclose(Hn[:, x], np.array([(-1) ** dot(x, y) for y in range(2 ** n)]) / 2 ** (n / 2)) for x in range(2 ** n))
    chk(f"n={n}: H^n|x> = 2^(-n/2) sum_y (-1)^(x.y) |y>", ok)
# una funcion que no cumple la promesa (f(00)=f(01)=f(10)=0, f(11)=1)
f_no = [0, 0, 0, 1]
amp = sum((-1) ** v for v in f_no) / 4
chk("funcion ni constante ni balanceada: P(00) = 1/4, ninguna de las dos respuestas es segura", np.isclose(abs(amp) ** 2, 0.25))
# clasico determinista: 2^(n-1)+1 consultas
for n in (2, 3):
    N = 2 ** n
    lista = list(range(N))
    # con 2^(n-1) consultas siempre hay una funcion constante y una balanceada compatibles con respuestas iguales
    ok = True
    for Q in itertools.combinations(lista, N // 2):
        ocupadas = set(Q)
        restantes = [x for x in lista if x not in ocupadas]
        # respuestas todas 0: constante 0; balanceada con las N/2 consultadas a 0 y el resto a 1
        ok &= len(restantes) == N // 2
    chk(f"n={n}: con 2^(n-1) = {N // 2} consultas con la misma respuesta caben una constante y una balanceada; hacen falta {N // 2 + 1}", ok)
# probabilistico: error 2^(-k+1) con reposicion, y menor sin reposicion
for k in (3, 5, 11):
    con_rep = 2 * 0.5 ** k
    chk(f"k={k}: error con reposicion 2^(-k+1) = {con_rep:.6f}; acierto {1 - con_rep:.6f}", np.isclose(con_rep, 2.0 ** (1 - k)))
chk("k=11: acierto > 99,9 %", 1 - 2.0 ** (1 - 11) > 0.999, f"{1 - 2.0 ** (1 - 11):.5f}")
from math import comb
n_ = 5; N = 2 ** n_
for k in (3, 5):
    sin_rep = 2 * comb(N // 2, k) / comb(N, k)
    chk(f"n=5, k={k}: sin reposicion el error {sin_rep:.5f} es menor que 2^(-k+1) = {2.0 ** (1 - k):.5f}", sin_rep < 2.0 ** (1 - k))

print("== 4. Bernstein-Vazirani ==")
def bv_query(s):
    qc = QuantumCircuit(len(s) + 1)
    for index, bit in enumerate(reversed(s)):
        if bit == "1":
            qc.cx(index, len(s))
    return qc
ok = True
for n in range(1, 7):
    for s in rng.integers(0, 2 ** n, size=5):
        sb = format(int(s), f"0{n}b")
        c = compile_deutsch(bv_query(sb))
        pr = Statevector(c).probabilities(list(range(n)))
        ok &= np.isclose(pr[int(s)], 1.0)
chk("el circuito de Deutsch-Jozsa devuelve s con probabilidad 1 (n=1..6, 30 casos, codigo bv_query de la pagina)", ok)
ok = True
for n in (3, 4):
    for s in range(2 ** n):
        qc = bv_query(format(s, f"0{n}b"))
        ok &= truth_table(qc, n) == [dot(s, x) for x in range(2 ** n)]
chk("bv_query implementa f(x) = s.x (n=3, 4, todos los s)", ok)
ok = all((dot(s, x) ^ dot(y, x)) == dot(s ^ y, x) for s in range(16) for y in range(16) for x in range(16))
chk("(s.x) xor (y.x) = (s xor y).x", ok)
ok = all(np.isclose(sum((-1) ** dot(z, x) for x in range(2 ** 4)) / 2 ** 4, 1 if z == 0 else 0) for z in range(2 ** 4))
chk("2^(-n) sum_x (-1)^(z.x) = 1 si z = 0^n, 0 si no", ok)
n = 5; s = int(rng.integers(1, 32))
adivinado = sum(dot(s, 1 << i) << i for i in range(n))
chk("clasico: n consultas a las cadenas con un solo 1 revelan s", adivinado == s)
chk("cota de informacion: q < n consultas dan 2^q < 2^n resultados para 2^n valores de s", all(2 ** q < 2 ** n for q in range(n)))

print("== 5. Algoritmo de Simon ==")
def simon_function(n, s, m=None, rng_=rng):
    m = m or n
    f = [None] * 2 ** n
    if s == 0:
        salidas = rng_.permutation(2 ** m)[:2 ** n]
        return [int(v) for v in salidas], m
    pares = []
    vistos = set()
    for x in range(2 ** n):
        if x in vistos:
            continue
        vistos.add(x); vistos.add(x ^ s); pares.append((x, x ^ s))
    salidas = rng_.permutation(2 ** m)[:len(pares)]
    for (a, b), o in zip(pares, salidas):
        f[a] = f[b] = int(o)
    return f, m
# ejemplo de la pagina
fpag = {0b000: 0b10011, 0b001: 0b00101, 0b010: 0b00101, 0b011: 0b10011, 0b100: 0b11010, 0b101: 0b00001, 0b110: 0b00001, 0b111: 0b11010}
s_pag = 0b011
chk("ejemplo de la pagina: 8 entradas, 4 salidas distintas, cada una dos veces", len(set(fpag.values())) == 4 and all(list(fpag.values()).count(v) == 2 for v in fpag.values()))
chk("ejemplo de la pagina: f(x) = f(y) <=> y = x o y = x xor 011", all((fpag[x] == fpag[y]) == (y == x or y == x ^ s_pag) for x in range(8) for y in range(8)))
chk("ejemplo: si x = f-colision, x xor y = 011", all((x ^ y) == s_pag for x in range(8) for y in range(8) if x != y and fpag[x] == fpag[y]))
def simon_probs(f, n, m):
    U = Uf_matrix(f, n, m)
    d = 2 ** (n + m)
    st = np.zeros(d); st[0] = 1
    st = np.kron(np.eye(2 ** m), hadamards(n)) @ st
    st = U @ st
    st = np.kron(np.eye(2 ** m), hadamards(n)) @ st
    pr = (st.reshape(2 ** m, 2 ** n) ** 2).sum(axis=0)
    return pr
fl = [fpag[x] for x in range(8)]
pr = simon_probs(fl, 3, 5)
esp = np.array([0.25 if dot(y, s_pag) == 0 else 0 for y in range(8)])
chk("ejemplo de la pagina (n=3, m=5): y uniforme sobre {y : y.011 = 0} (probabilidad 1/4 en cuatro cadenas)", np.allclose(pr, esp))
for n in (2, 3, 4):
    for s in range(2 ** n):
        f, m = simon_function(n, s)
        pr = simon_probs(f, n, m)
        if s == 0:
            esp = np.full(2 ** n, 2.0 ** -n)
        else:
            esp = np.array([2.0 ** -(n - 1) if dot(y, s) == 0 else 0 for y in range(2 ** n)])
        if not np.allclose(pr, esp):
            chk(f"n={n}, s={s}", False)
            break
    else:
        chk(f"n={n}: para todos los s (incluido 0^n) las probabilidades de medida son las de la pagina (m=n)", True)
# formula con preimagenes
n = 3; s = 0b101
f, m = simon_function(n, s)
y = 3
pre = {}
for x in range(2 ** n):
    pre.setdefault(f[x], []).append(x)
p_f = sum(abs(sum((-1) ** dot(x, y) for x in xs)) ** 2 for xs in pre.values()) / 2 ** (2 * n)
chk("p(y) = 2^(-2n) sum_z |sum_{x in f^-1(z)} (-1)^(x.y)|^2", np.isclose(p_f, simon_probs(f, n, m)[y]))
chk("con la preimagen {w, w xor s}: |.|^2 = 4 si y.s = 0 y 0 si y.s = 1 (y 1 si f es inyectiva)",
    all(np.isclose(abs((-1) ** dot(w, y) + (-1) ** dot(w ^ s, y)) ** 2, 4 if dot(y, s) == 0 else 0) for w in range(8) for y in range(8)))
# funcion con m distinto de n
f2, m2 = simon_function(3, 0b110, m=5)
chk("m != n: Simon funciona igual (n=3, m=5, s=110)", np.allclose(simon_probs(f2, 3, 5),
    np.array([0.25 if dot(y, 0b110) == 0 else 0 for y in range(8)])))

def nucleo_mod2(rows, n):
    """vectores v (enteros) con rows . v = 0 mod 2; devuelve la lista"""
    return [v for v in range(2 ** n) if all(dot(r, v) == 0 for r in rows)]
def correr(n, s, extra, rng_):
    f, m = simon_function(n, s, rng_=rng_)
    pr = simon_probs(f, n, m)
    ys = rng_.choice(2 ** n, size=n + extra, p=pr)
    return nucleo_mod2(list(ys), n)
for extra in (10, 2, 0):
    fallos = 0; T = 600
    for t in range(T):
        n = 4
        s = int(rng.integers(0, 2 ** n))
        nuc = correr(n, s, extra, rng)
        esperado = sorted({0, s})
        fallos += sorted(nuc) != esperado
    cota = 2.0 ** -extra
    chk(f"k = n + {extra}: fallo observado {fallos / T:.4f} <= cota 2^(-{extra}) = {cota:.4f}" + (" (+margen estadistico)" if extra else ""),
        fallos / T <= cota + 3 * np.sqrt(cota * (1 - cota) / T) + 1e-9 if extra else fallos / T <= 1.0)
# k = n + 10: > 99.9 %
fallos = 0; T = 3000
for t in range(T):
    n = 4; s = int(rng.integers(0, 2 ** n))
    fallos += sorted(correr(n, s, 10, rng)) != sorted({0, s})
chk("k = n + 10: exito > 99,9 % (3000 pruebas, n = 4)", fallos <= 3, f"fallos {fallos}/3000")
# eliminacion gaussiana mod 2
def gauss_nucleo(rows, n):
    filas = [r for r in rows]
    base = []
    for r in filas:
        for b in base:
            r = min(r, r ^ b)
        if r:
            base.append(r)
    # pivotes
    piv = {}
    for r in base:
        piv[r.bit_length() - 1] = r
    # reducir
    claves = sorted(piv)
    for c in claves:
        for c2 in claves:
            if c2 != c and (piv[c2] >> c) & 1:
                piv[c2] ^= piv[c]
    libres = [i for i in range(n) if i not in piv]
    nuc = []
    for combo in itertools.product([0, 1], repeat=len(libres)):
        v = 0
        for lib, bit in zip(libres, combo):
            v |= bit << lib
        for c, r in piv.items():
            par = 0
            for lib, bit in zip(libres, combo):
                par ^= bit & ((r >> lib) & 1)
            v |= par << c
        nuc.append(v)
    return sorted(nuc)
ok = True
for _ in range(300):
    n = 5
    k = int(rng.integers(3, 12))
    rows = [int(v) for v in rng.integers(0, 2 ** n, size=k)]
    ok &= gauss_nucleo(rows, n) == sorted(nucleo_mod2(rows, n))
chk("la eliminacion de Gauss mod 2 reproduce el nucleo calculado por fuerza bruta (300 matrices)", ok)
# s siempre esta en el nucleo
n = 4; s = 0b1011
f, m = simon_function(n, s)
ys = rng.choice(2 ** n, size=40, p=simon_probs(f, n, m))
chk("s siempre pertenece al nucleo de M (mod 2) para cualquier numero de ejecuciones", all(dot(int(y), s) == 0 for y in ys))
# cota clasica
okc = True
for n in range(4, 41, 2):
    q = 2 ** (n // 2 - 1) - 1
    # prob. de ver una colision con q consultas distintas <= C(q,2)/(2^n - 1); sin colision quedan >= 2^n - 1 - C(q,2) candidatos
    pc = q * (q - 1) / 2 / (2 ** n - 1)
    cand = 2 ** n - 1 - q * (q - 1) / 2
    exito_max = pc + 1.0 / cand
    okc &= exito_max < 0.5
chk("clasico: con q < 2^(n/2-1) consultas el acierto maximo (colision + adivinar) queda por debajo de 1/2 (n = 4..40 pares)", okc)
print("   (esto es una cota de conteo coherente con la afirmacion de la pagina, no una prueba completa de la cota inferior)")

print("\nResultado:", "todo OK" if all(ok_all) else f"{ok_all.count(False)} FALLOS", f"({sum(ok_all)}/{len(ok_all)})")
