"""Paso 53: relectura directa de la leccion 2 («Quantum algorithmic foundations») del curso
IBM «Fundamentals of quantum algorithms». Verifica: los numeros de factorizacion y GCD de
la pagina, las codificaciones, el coste de circuitos booleanos (XOR, semisumador, sumador
completo, 21n-11 / 9n-5 / 5n-3), Big-O, potenciacion modular, medicion diferida y la
simulacion de circuitos booleanos con Toffoli/CNOT/NOT con limpieza de basura."""
import math
import random
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

random.seed(53)
rng = np.random.default_rng(53)
ok_all = []


def chk(nombre, cond, extra=""):
    ok_all.append(bool(cond))
    print(("OK   " if cond else "FALLA"), nombre, extra)


print("== 1. Factorizacion y GCD: los numeros de la pagina ==")
RSA1024 = 135066410865995223349603216278805969938881475605667027524485143851526510604859533833940287150571909441798207282164471551373680419703964191743046496589274256239341020864383202110372958725762358509643110564073501508187510676594629205563685529475213500852879416377328533906109750544334999811150056977236890927563
Ngcd = 4636759690183918349682239573236686632636353319755818421393667064929987310592347460711767784882455889983961546491666129915628431549982893638464243493812487979530329460863532041588297885958272943021122033997933550246447236884738870576045537199814804920281890355275625050796526864093092006894744790739778376848205654332434378295899591539239698896074
Mgcd = 5056714874804877864225164843977749374751021379176083540426461360945653967249306494545888621353613218518084414930846655066495767441010526886803458300440345782982127522212209489410315422285463057656809702949608368597012967321172325810519806487247195259818074918082416290513738155834341957254558278151385588990304622183174568167973121179585331770773
RSA250 = 2140324650240744961264423072839333563008614715144755017797754920881418023447140136643345519095804679610992851872470914587687396261921557363047454770520805119056493106687691590019759405693457452230589325976697471681738069364894699871578494975937497937
p250 = 64135289477071580278790190170577389084825014742943447208116859632024532344630238623598752668347708737661925585694639798853367
q250 = 33372027594978156556226010605355114227940760344767554666784520987023841729210037080257448673296881877565718986258036932062711
chk("RSA1024 tiene 309 cifras decimales y 1024 bits", len(str(RSA1024)) == 309 and RSA1024.bit_length() == 1024)
chk("RSA250 tiene 250 cifras decimales y 829 bits", len(str(RSA250)) == 250 and RSA250.bit_length() == 829)
chk("RSA250 == p * q (comprobacion de la pagina)", RSA250 == p250 * q250)


def miller_rabin(n, k=20):
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2; s += 1
    for _ in range(k):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


chk("p y q de RSA250 son primos (Miller-Rabin, 20 rondas)", miller_rabin(p250) and miller_rabin(q250))
N46 = 3402823669209384634633740743176823109843098343
chk("N = 3^2 * 74519450661011221 * 5073729280707932631243580787 (salida de factorint de la pagina)",
    N46 == 9 * 74519450661011221 * 5073729280707932631243580787
    and miller_rabin(74519450661011221) and miller_rabin(5073729280707932631243580787))
chk("12 = 2^2 * 3^1", 12 == 2 ** 2 * 3 ** 1)
chk("gcd(N, M) = RSA1024 (ejemplo de la pagina)", math.gcd(Ngcd, Mgcd) == RSA1024)
chk("RSA1024 divide a N y a M", Ngcd % RSA1024 == 0 and Mgcd % RSA1024 == 0)


def euclid_steps(a, b):
    c = 0
    while b:
        a, b = b, a % b
        c += 1
    return a, c


g, pasos = euclid_steps(Ngcd, Mgcd)
chk("Euclides con los numeros de 1024+ bits termina en pocas iteraciones", g == RSA1024 and pasos < 3000, f"{pasos} pasos")
# Lame: pasos <= 1.4405 lg(b) + 2
ok = True
for _ in range(2000):
    a, b = random.getrandbits(64) + 1, random.getrandbits(64) + 1
    _, c = euclid_steps(max(a, b), min(a, b))
    ok &= c <= 1.4405 * math.log2(min(a, b) + 1) + 3
chk("iteraciones de Euclides = O(n) (cota de Lame 1.44 lg) en 2000 pares de 64 bits", ok)

print("== 2. Codificaciones y longitud de entrada ==")
bin_len = [(k, format(k, "b"), len(format(k, "b"))) for k in range(9)]
chk("tabla binaria 0..8: codigos 0,1,10,11,100,101,110,111,1000 y longitudes 1,1,2,2,3,3,3,3,4",
    [b for _, b, _ in bin_len] == ["0", "1", "10", "11", "100", "101", "110", "111", "1000"]
    and [l for _, _, l in bin_len] == [1, 1, 2, 2, 3, 3, 3, 3, 4])
chk("lg(N) = 1 + floor(log2 N) para N >= 1 (y 1 para N = 0)",
    all(len(format(N, "b")) == 1 + int(math.floor(math.log2(N))) for N in range(1, 5000)))
chk("la longitud de N no es N: 1024 bits para N ~ 2^1024", len(format(RSA1024, "b")) == 1024)
lex = lambda k: format(k + 1, "b")[1:]
chk("codificacion lexicografica de la pagina: eps,0,1,00,01,10,11,000,001",
    [lex(k) for k in range(9)] == ["", "0", "1", "00", "01", "10", "11", "000", "001"])
chk("unario: la longitud crece como N (explosion exponencial frente a lg N)",
    [len("0" * k) for k in range(9)] == list(range(9)))

print("== 3. Circuitos booleanos: tamano y profundidad ==")
class Circ:
    def __init__(self, n):
        self.ops = []
        self.nwires = n
        self.inputs = list(range(n))
        self.depth = {i: 0 for i in range(n)}

    def new(self):
        w = self.nwires; self.nwires += 1; return w

    def gate(self, kind, *ins):
        d = 1 + max(self.depth[i] for i in ins)
        if kind == "FANOUT":
            outs = (self.new(), self.new())
        else:
            outs = (self.new(),)
        for o in outs:
            self.depth[o] = d
        self.ops.append((kind, ins, outs))
        return outs if len(outs) > 1 else outs[0]

    def size(self, count=("AND", "OR", "NOT", "FANOUT", "XOR")):
        return sum(1 for k, _, _ in self.ops if k in count)

    def counts(self):
        c = {}
        for k, _, _ in self.ops:
            c[k] = c.get(k, 0) + 1
        return c

    def eval(self, bits):
        v = dict(enumerate(bits))
        for k, ins, outs in self.ops:
            a = [v[i] for i in ins]
            if k == "AND": v[outs[0]] = a[0] & a[1]
            elif k == "OR": v[outs[0]] = a[0] | a[1]
            elif k == "XOR": v[outs[0]] = a[0] ^ a[1]
            elif k == "NOT": v[outs[0]] = 1 - a[0]
            elif k == "FANOUT": v[outs[0]] = v[outs[1]] = a[0]
        return v


def xor_gate(C, a, b, xor_elementary=False):
    if xor_elementary:
        return C.gate("XOR", a, b)
    a1, a2 = C.gate("FANOUT", a)
    b1, b2 = C.gate("FANOUT", b)
    na = C.gate("NOT", a1)
    nb = C.gate("NOT", b1)
    t1 = C.gate("AND", a2, nb)
    t2 = C.gate("AND", na, b2)
    return C.gate("OR", t1, t2)


C = Circ(2)
out = xor_gate(C, 0, 1)
chk("circuito XOR de la pagina: 7 puertas, profundidad 4, calcula a xor b",
    C.size() == 7 and C.depth[out] == 4 and all(C.eval([a, b])[out] == a ^ b for a in (0, 1) for b in (0, 1)),
    str(C.counts()))
chk("XOR: dos FANOUT, dos NOT, dos AND y un OR", C.counts() == {"FANOUT": 2, "NOT": 2, "AND": 2, "OR": 1})


def half_adder(C, a, b, xe=False):
    a1, a2 = C.gate("FANOUT", a)
    b1, b2 = C.gate("FANOUT", b)
    s = xor_gate(C, a1, b1, xe)
    c = C.gate("AND", a2, b2)
    return s, c


def full_adder(C, a, b, cin, xe=False):
    s1, c1 = half_adder(C, a, b, xe)
    s2, c2 = half_adder(C, s1, cin, xe)
    cout = C.gate("OR", c1, c2)
    return s2, cout


def adder(n, xe=False):
    C = Circ(2 * n)
    A = list(range(n)); B = list(range(n, 2 * n))
    outs = []
    s, c = half_adder(C, A[0], B[0], xe)
    outs.append(s)
    for i in range(1, n):
        s, c = full_adder(C, A[i], B[i], c, xe)
        outs.append(s)
    outs.append(c)
    return C, outs


C = Circ(2); s, c = half_adder(C, 0, 1)
chk("semisumador: 10 puertas (XOR de 7 + AND + 2 FANOUT)", C.size() == 10)
C = Circ(2); s, c = half_adder(C, 0, 1, True)
chk("semisumador con XOR elemental: 1 AND, 1 XOR, 2 FANOUT", C.counts() == {"FANOUT": 2, "XOR": 1, "AND": 1})
C = Circ(3); s, c = full_adder(C, 0, 1, 2)
chk("sumador completo: 21 puertas (2 AND, 2 XOR de 7, 1 OR, 4 FANOUT)", C.size() == 21)
C = Circ(3); s, c = full_adder(C, 0, 1, 2, True)
chk("sumador completo con XOR elemental: 2 AND, 2 XOR, 1 OR, 4 FANOUT", C.counts() == {"AND": 2, "XOR": 2, "OR": 1, "FANOUT": 4})
ok = True; okt = True; ok2 = True; ok3 = True
for n in range(1, 9):
    C, outs = adder(n)
    ok &= C.size() == 21 * n - 11
    Cx, outsx = adder(n, True)
    cx = Cx.counts()
    ok2 &= (cx.get("AND", 0) == 2 * n - 1 and cx.get("XOR", 0) == 2 * n - 1 and cx.get("OR", 0) == n - 1 and cx.get("FANOUT", 0) == 4 * n - 2
            and Cx.size() == 9 * n - 5 and Cx.size(("AND", "OR", "XOR", "NOT")) == 5 * n - 3)
    for _ in range(40):
        a, b = random.getrandbits(n), random.getrandbits(n)
        bits = [(a >> i) & 1 for i in range(n)] + [(b >> i) & 1 for i in range(n)]
        v = C.eval(bits)
        s = sum(v[o] << i for i, o in enumerate(outs))
        okt &= s == a + b
        v2 = Cx.eval(bits)
        ok3 &= sum(v2[o] << i for i, o in enumerate(outsx)) == a + b
chk("sumador de n bits (n = 1..8): tamano 21n - 11", ok)
chk("sumador con XOR elemental: 2n-1 AND, 2n-1 XOR, n-1 OR, 4n-2 FANOUT, total 9n-5, y 5n-3 sin FANOUT", ok2)
chk("los sumadores calculan a + b (n+1 bits de salida) en 320 sumas aleatorias", okt and ok3)
C, outs = adder(4)
chk("ejemplo de 4 bits de la pagina: 21*4 - 11 = 73 puertas", C.size() == 73)

print("== 4. Big-O y coste de la aritmetica ==")
g = lambda n: n ** 3 - 257 * n ** 2 + 65537
c0 = None
for c in (1, 2, 3):
    n0 = next((n for n in range(1, 10 ** 5) if all(g(m) <= c * m ** 3 for m in range(n, n + 2000))), None)
    if n0:
        c0 = (c, n0); break
chk("n^3 - 257 n^2 + 65537 = O(n^3): existe c y n0", c0 is not None and all(g(n) <= c0[0] * n ** 3 for n in range(c0[1], c0[1] + 10 ** 4)), str(c0))
def modexp_count(N, K, M):
    r, base, mult = 1, N % M, 0
    while K:
        if K & 1:
            r = r * base % M; mult += 1
        base = base * base % M; mult += 1
        K >>= 1
    return r, mult
ok = True; okc = True
for _ in range(300):
    n_ = random.getrandbits(40) + 2; K = random.getrandbits(40); M = random.getrandbits(40) + 1
    r, mult = modexp_count(n_, K, M)
    ok &= r == pow(n_, K, M)
    okc &= mult <= 2 * max(K.bit_length(), 1)
chk("potenciacion modular por cuadrados repetidos = pow(N, K, M) con a lo sumo 2k multiplicaciones modulares (300 casos)", ok and okc)
chk("calcular N^K antes del resto necesitaria ~K*lg(N) bits: para K = 2^40, N ~ 2^40 son ~ 4.4e13 bits", 2 ** 40 * 40 > 4e13)
ok = True
for n_ in (8, 12, 16, 20):
    for _ in range(200):
        N_ = random.getrandbits(n_) | (1 << (n_ - 1))
        # busqueda de division por prueba hasta sqrt(N)
        cnt = 0
        d = 2
        while d * d <= N_:
            cnt += 1
            if N_ % d == 0:
                break
            d += 1
        ok &= cnt <= 2 ** (n_ // 2) + 1
chk("division por prueba: a lo sumo ~2^(n/2) iteraciones para N de n bits (n = 8..20)", ok)
# NFS: exponente 2^((1/3)... ) crece mas lento que 2^(n/2) pero sigue siendo superpolinomico
nfs = lambda n: (n ** (1 / 3)) * (math.log2(n) ** (2 / 3))
chk("NFS: n^(1/3) (lg n)^(2/3) = o(n) pero crece sin cota (n = 1024: %.1f frente a 1024)" % nfs(1024), nfs(1024) < 1024 / 5 and nfs(2 ** 20) > nfs(1024))

print("== 5. Medicion diferida ==")
def kronN(*ms):
    out = np.array([[1.0 + 0j]])
    for m in ms:
        out = np.kron(out, m)
    return out
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]], complex)
P0 = np.diag([1, 0]).astype(complex); P1 = np.diag([0, 1]).astype(complex)
for trial in range(3):
    v = rng.normal(size=2) + 1j * rng.normal(size=2); v /= np.linalg.norm(v)
    w = rng.normal(size=2) + 1j * rng.normal(size=2); w /= np.linalg.norm(w)
    rho_q = np.outer(v, v.conj()); rho_t = np.outer(w, w.conj())
    # izquierda: medir q -> c ; si c = 1 aplicar X a t ; salida: distribucion de (c, t)
    dist_izq = np.zeros((2, 2))
    for c, P in enumerate((P0, P1)):
        pc = np.trace(P @ rho_q).real
        tstate = rho_t if c == 0 else X @ rho_t @ X
        for t in range(2):
            dist_izq[c, t] = pc * tstate[t, t].real
    # derecha: ancilla a |0>, CNOT q->a, X controlada por a sobre t, medicion final de a y t
    # orden de qubits (q, a, t)
    CNOT_qa = kronN(P0, I2, I2) + kronN(P1, X, I2)
    CX_at = kronN(I2, P0, I2) + kronN(I2, P1, X)
    psi = np.kron(np.kron(v, np.array([1, 0])), w)
    psi = CX_at @ (CNOT_qa @ psi)
    pr = (abs(psi) ** 2).reshape(2, 2, 2)
    dist_der = pr.sum(axis=0)           # (a, t)
    chk(f"prueba {trial}: la distribucion conjunta (bit, t) coincide con y sin medicion diferida", np.allclose(dist_izq, dist_der))

print("== 6. Toffoli y puertas booleanas con Toffoli/CNOT/NOT ==")
qc = QuantumCircuit(3); qc.ccx(0, 1, 2)
Ut = Operator(qc).data.real
def Uf(f, n, m):
    d = 2 ** (n + m); U = np.zeros((d, d))
    for x in range(2 ** n):
        for y in range(2 ** m):
            U[(y ^ f(x)) * 2 ** n + x, y * 2 ** n + x] = 1
    return U
chk("Toffoli = puerta de consulta de la funcion AND (|y xor (x0 AND x1)>|x>), orden de Qiskit", np.allclose(Ut, Uf(lambda x: (x & 1) & (x >> 1), 2, 1)))
chk("la Toffoli intercambia |011> y |111> y deja fijas las demas (matriz de permutacion de 8x8)",
    all(Ut[(7 if i == 3 else 3 if i == 7 else i), i] == 1 for i in range(8)))
qc = QuantumCircuit(3)
qc.h(2); qc.cx(1, 2); qc.tdg(2); qc.cx(0, 2); qc.t(2); qc.cx(1, 2); qc.tdg(2); qc.cx(0, 2)
qc.t(1); qc.t(2); qc.h(2); qc.cx(0, 1); qc.t(0); qc.tdg(1); qc.cx(0, 1)
chk("Toffoli construida solo con H, T, T^dagger y CNOT (15 puertas, descomposicion estandar)", np.allclose(Operator(qc).data, Ut))

def apply_gate(state, g):
    kind, ws = g
    s = state
    if kind == "X": s ^= 1 << ws[0]
    elif kind == "CX":
        if (s >> ws[0]) & 1: s ^= 1 << ws[1]
    elif kind == "CCX":
        if (s >> ws[0]) & 1 and (s >> ws[1]) & 1: s ^= 1 << ws[2]
    return s

def run(gates, s):
    for g in gates:
        s = apply_gate(s, g)
    return s
# AND: Toffoli (a, b, w); OR: X a, X b, Toffoli, X a, X b, X w ; FANOUT: CX(a, w)
and_g = [("CCX", (0, 1, 2))]
or_g = [("X", (0,)), ("X", (1,)), ("CCX", (0, 1, 2)), ("X", (0,)), ("X", (1,)), ("X", (2,))]
fan_g = [("CX", (0, 1))]
ok_and = all(((run(and_g, a | b << 1) >> 2) & 1) == (a & b) and (run(and_g, a | b << 1) & 3) == (a | b << 1) for a in (0, 1) for b in (0, 1))
ok_or = all(((run(or_g, a | b << 1) >> 2) & 1) == (a | b) and (run(or_g, a | b << 1) & 3) == (a | b << 1) for a in (0, 1) for b in (0, 1))
ok_fan = all(((run(fan_g, a) >> 1) & 1) == a and (run(fan_g, a) & 1) == a for a in (0, 1))
chk("AND con una Toffoli y un qubit de trabajo (a, b quedan intactos)", ok_and)
chk("OR con una Toffoli, cuatro X de entrada/salida y un qubit de trabajo (a, b quedan intactos)", ok_or)
chk("FANOUT con una CNOT y un qubit de trabajo", ok_fan)
# SWAP con tres CNOT
ok = True
for a in (0, 1):
    for b in (0, 1):
        s = a | b << 1
        s = run([("CX", (0, 1)), ("CX", (1, 0)), ("CX", (0, 1))], s)
        ok &= (s & 1) == b and ((s >> 1) & 1) == a
chk("SWAP = tres CNOT", ok)

print("== 7. Simulacion gate a gate, basura g(x) y limpieza (circuito Q) ==")
class Builder:
    """circuito booleano con control de usos: cada cable se usa una vez; use(w) inserta FANOUT"""
    def __init__(self, n):
        self.n = n
        self.R = []                # puertas cuanticas del circuito R
        self.nq = n                # numero de qubits en uso
        self.cur = {i: i for i in range(n)}   # cable logico -> qubit con la copia disponible
        self.nlog = n
        self.size_boolean = 0
        self.kinds = []

    def _ws(self):
        q = self.nq; self.nq += 1; return q

    def use(self, w):
        """devuelve un qubit con el valor del cable logico w y deja otra copia disponible"""
        q = self.cur[w]
        wq = self._ws()
        self.R.append(("CX", (q, wq)))
        self.size_boolean += 1; self.kinds.append("FANOUT")
        self.cur[w] = wq
        return q

    def new_logical(self, q):
        w = self.nlog; self.nlog += 1; self.cur[w] = q; return w

    def AND(self, a, b):
        qa, qb = self.use(a), self.use(b)
        w = self._ws()
        self.R.append(("CCX", (qa, qb, w))); self.size_boolean += 1; self.kinds.append("AND")
        return self.new_logical(w)

    def OR(self, a, b):
        qa, qb = self.use(a), self.use(b)
        w = self._ws()
        for g in [("X", (qa,)), ("X", (qb,)), ("CCX", (qa, qb, w)), ("X", (qa,)), ("X", (qb,)), ("X", (w,))]:
            self.R.append(g)
        self.size_boolean += 1; self.kinds.append("OR")
        return self.new_logical(w)

    def NOT(self, a):
        qa = self.use(a)
        # NOT sobre una copia (la ultima copia disponible se invierte en sitio)
        wq = self._ws()
        self.R.append(("CX", (qa, wq))); self.R.append(("X", (wq,)))   # copia negada en un qubit nuevo (NOT con coste fanout ya contado)
        self.size_boolean += 1; self.kinds.append("NOT")
        return self.new_logical(wq)

def inv(gates):
    return list(reversed(gates))   # X, CX y CCX son autoinversas

def build_xor(b, x0, x1):
    a1, a2 = x0, x1
    t1 = b.AND(x0, b.NOT(x1))
    t2 = b.AND(b.NOT(x0), x1)
    return b.OR(t1, t2)

# f(x0,x1) = x0 xor x1 (balanceada) y f = x0 AND NOT x0 (constante 0)
for nombre, fn in [("xor", lambda b: build_xor(b, 0, 1)), ("constante 0", lambda b: b.AND(0, b.NOT(0)))]:
    b = Builder(2)
    out = fn(b)
    k_total = b.nq - 2
    outq = b.cur[out]
    R = b.R
    # Q: [x (2 qubits)] [workspace k] [y (1 qubit)] -> reordenar: y es el ultimo qubit
    yq = b.nq
    Q = R + [("CX", (outq, yq))] + inv(R)
    ok = True; basura_nula = True; garbage_nonzero = False
    for x in range(4):
        for y in (0, 1):
            s0 = x | (y << yq)
            s1 = run(Q, s0)
            fx = (x & 1) ^ (x >> 1) if nombre == "xor" else 0
            esperado = x | ((y ^ fx) << yq)
            ok &= s1 == esperado
            # basura sin limpiar
            sR = run(R, x)
            garbage_nonzero |= (sR >> 2) != ((fx) << (outq - 2))
    chk(f"Q para f = {nombre}: |y>|0^k>|x> -> |y xor f(x)>|0^k>|x> (trabajo limpio) para todo x, y", ok)
    chk(f"f = {nombre}: sin limpieza R deja basura g(x) != 0 en los qubits de trabajo", garbage_nonzero)
    tam_R = len(R)
    chk(f"f = {nombre}: tamano de Q = 2|R| + m = {2 * tam_R + 1} = O(t) con t = {b.size_boolean} puertas booleanas",
        len(Q) == 2 * tam_R + 1 and len(Q) <= 2 * 6 * b.size_boolean + 1)
    # Deutsch-Jozsa con Q como puerta de consulta (superposicion): n = 2, y en |->
    N_ = yq + 1
    dim = 2 ** N_
    perm = np.array([run(Q, s) for s in range(dim)])
    vec = np.zeros(dim, complex)
    # estado inicial tras la primera capa de Hadamard: |+>^2 en x, |0>^k, |-> en y
    for x in range(4):
        for y in (0, 1):
            vec[x | (y << yq)] = (1 / 2) * (1 / np.sqrt(2)) * (-1) ** y
    new = np.zeros(dim, complex); new[perm] = vec; vec = new
    # segunda capa H sobre x y probabilidad de medir 00
    amp = vec.reshape([2] * N_)       # eje 0 = qubit mas significativo
    H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    for q in (0, 1):
        axis = N_ - 1 - q
        amp = np.moveaxis(np.tensordot(H, amp, axes=(1, axis)), 0, axis)
    p00 = sum(abs(amp.reshape(-1)[s]) ** 2 for s in range(dim) if (s & 3) == 0)
    esp = 0.0 if nombre == "xor" else 1.0
    chk(f"Deutsch-Jozsa con Q en lugar de la puerta de consulta (f = {nombre}): P(00) = {esp:.0f}", np.isclose(p00, esp), f"P={p00:.4f}")

print("== 8. Funciones invertibles: U|x> = |f(x)> con Q_f, SWAP y Q_{f^-1} ==")
def build_dnf(b, table, n, m):
    """cada bit de salida es el OR de los minterminos de la tabla donde vale 1"""
    outs = []
    for j in range(m):
        acum = None
        for x in range(2 ** n):
            if (table[x] >> j) & 1:
                lit = None
                for i in range(n):
                    li = i if (x >> i) & 1 else None
                    w = i if li is not None else b.NOT(i)
                    lit = w if lit is None else b.AND(lit, w)
                acum = lit if acum is None else b.OR(acum, lit)
        if acum is None:
            acum = b.AND(0, b.NOT(0))
        outs.append(acum)
    return outs

def make_Q(table, n, m):
    b = Builder(n)
    outs = build_dnf(b, table, n, m)
    return b, outs

for n in (2, 3):
    perm_f = list(range(2 ** n)); random.shuffle(perm_f)
    inv_f = [0] * (2 ** n)
    for x, fx in enumerate(perm_f): inv_f[fx] = x
    # circuito para f (entrada x en qubits 0..n-1, salida y en n..2n-1 despues de los de trabajo)
    ok = True
    bf, of = make_Q(perm_f, n, n)
    Rf = bf.R
    kf = bf.nq - n
    # registros: x = [0..n), trabajo_f = [n..bf.nq), y = [bf.nq .. bf.nq+n)
    ybase = bf.nq
    Qf = Rf + [("CX", (bf.cur[of[j]], ybase + j)) for j in range(n)] + inv(Rf)
    bg, og = make_Q(inv_f, n, n)
    off_work = ybase + n
    total_q = off_work + (bg.nq - n)
    # secuencia completa: Qf, SWAP(x, y), Qg
    swaps = []
    for j in range(n):
        swaps += [("CX", (j, ybase + j)), ("CX", (ybase + j, j)), ("CX", (j, ybase + j))]
    # Orden correcto segun la pagina: Qf escribe f(x) en el registro y; SWAP; luego Qg usa f(x) (ahora en x-registro) como entrada
    # y XOR f^-1 sobre el registro que contiene x: |f(x)>|x> -> |f(x)>|x xor f^-1(f(x))> = |f(x)>|0>
    # Por eso Qg debe tomar como entrada el registro x (tras SWAP) y como destino el registro y.
    def mapq2(q):
        if q < n: return q                      # entrada = registro x (que tras el SWAP contiene f(x))
        return off_work + (q - n)               # trabajo de g
    Rg2 = [(k, tuple(mapq2(q) for q in ws)) for k, ws in bg.R]
    Qg2 = Rg2 + [("CX", (mapq2(bg.cur[og[j]]), ybase + j)) for j in range(n)] + inv(Rg2)
    U2 = Qf + swaps + Qg2
    ok = True
    for x in range(2 ** n):
        s = run(U2, x)
        xr = s & (2 ** n - 1)
        yr = (s >> ybase) & (2 ** n - 1)
        trabajo_f = (s >> n) & (2 ** (bf.nq - n) - 1)
        trabajo_g = (s >> off_work) & (2 ** (bg.nq - n) - 1)
        ok &= (xr == perm_f[x] and yr == 0 and trabajo_f == 0 and trabajo_g == 0)
    chk(f"n={n}: U|x> = |f(x)> para una permutacion aleatoria usando Q_f, {n} SWAP y Q_(f^-1) (trabajo y registro auxiliar limpios)", ok,
        f"qubits totales {total_q}, puertas {len(U2)}")
    # no invertible: no es unitaria
    tabla_no = [0] * (2 ** n)
    chk(f"n={n}: si f no es invertible (constante), x -> f(x) no es inyectiva y no puede ser unitaria", len(set(tabla_no)) < 2 ** n)

print("\nResultado:", "todo OK" if all(ok_all) else f"{ok_all.count(False)} FALLOS", f"({sum(ok_all)}/{len(ok_all)})")
