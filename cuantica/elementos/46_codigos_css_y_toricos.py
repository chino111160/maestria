"""Paso 46: comprueba la leccion 3 (Quantum code constructions) del curso IBM «Foundations of quantum error correction».
Codigos lineales clasicos (Hamming [7,4,3]), definicion de CSS y condicion de compatibilidad con los duales, espacio de
codigo como superposicion del dual desplazada, codigo toroidal (parametros, redundancia, distancia, criterio de lazos
por lineas, correccion por emparejamiento de peso minimo y umbral) y codigo de superficie rotado."""
import itertools
import numpy as np
import networkx as nx

# ---------- utilidades GF(2) ----------
def rango(M):
    M = [int(r) for r in M]; r = 0
    base = []
    for v in M:
        for b in base: v = min(v, v ^ b)
        if v: base.append(v); r += 1
    return r
def a_int(bits): return int("".join(map(str, bits)), 2)
def peso(x): return bin(x).count("1")
def span(gens):
    s = {0}
    for g in gens: s |= {x ^ g for x in s}
    return s

print("=== 1. Hamming [7,4,3] y codigos lineales ===")
lista = """0000000 1100001 1010010 0110011 0110100 1010101 1100110 0000111 1111000 0011001 0101010 1001011 1001100 0101101 0011110 1111111""".split()
C = {int(s, 2) for s in lista}
print("16 cadenas distintas:", len(C) == 16, "; cerrado bajo XOR:", all((a ^ b) in C for a in C for b in C))
print("distancia minima:", min(peso(a ^ b) for a in C for b in C if a != b), "(esperado 3)")
gens = [int(s, 2) for s in ("1111000", "0110100", "1010010", "1100001")]
print("los 4 generadores de la pagina generan C:", span(gens) == C, "; son minimos (rango 4):", rango(gens) == 4)
checks = [int(s, 2) for s in ("1111000", "1100110", "1010101")]
dotc = lambda u, v: peso(u & v) % 2
print("C = {u: u.v = 0 para las 3 paridades}:", {u for u in range(128) if all(dotc(u, v) == 0 for v in checks)} == C,
      "; las paridades estan en C:", all(v in C for v in checks))
D = span(checks)
print("dual D generado por las paridades: |D| =", len(D), "(8), D contenido en C:", D <= C)
print("repeticion de 3: generador 111; paridades 110, 011 / 110, 101 / 101, 011 dan lo mismo:",
      all({u for u in range(8) if all(dotc(u, v) == 0 for v in pair)} == {0, 7} for pair in [(6, 3), (6, 5), (5, 3)]))
print("11 . 11 = 0 (el producto binario no es un producto interno):", dotc(3, 3) == 0)

print("\n=== 2. CSS: compatibilidad, espacio de codigo y parametros ===")
def css(zchecks, xchecks, n):
    return zchecks, xchecks
def matriz_comm(zc, xc): return all(dotc(z, x) == 0 for z in zc for x in xc)
steane_z = [int(s, 2) for s in ("1111000", "1100110", "1010101")]
steane_x = steane_z
print("Steane: Z y X conmutan (C_Z^perp en C_X):", matriz_comm(steane_z, steane_x), "; k = n - rZ - rX =", 7 - rango(steane_z) - rango(steane_x))
shor_z = [int("110000000", 2), int("011000000", 2), int("000110000", 2), int("000011000", 2), int("000000110", 2), int("000000011", 2)]
shor_x = [int("111111000", 2), int("000111111", 2)]
print("Shor: 6 Z y 2 X conmutan:", matriz_comm(shor_z, shor_x), "; k =", 9 - rango(shor_z) - rango(shor_x))
print("ejemplo malo (ZZ y XI no conmutan):", matriz_comm([3], [2]))
# espacio de codigo como estados |u+D_X>
def estado(n, u, DX):
    v = np.zeros(2 ** n)
    for d in DX: v[u ^ d] = 1
    return v / np.linalg.norm(v)
def proyector_css(n, zc, xc):
    P = np.eye(2 ** n)
    def op(c, tipo):
        M = np.zeros((2 ** n, 2 ** n))
        for i in range(2 ** n):
            M[i ^ c if tipo == "X" else i, i] = (1 if tipo == "X" else (-1) ** dotc(i, c))
        return M
    for c in zc: P = P @ (np.eye(2 ** n) + op(c, "Z")) / 2
    for c in xc: P = P @ (np.eye(2 ** n) + op(c, "X")) / 2
    return P
P = proyector_css(7, steane_z, steane_x)
print("Steane: rango del proyector:", int(round(np.trace(P))), "(2)")
DX = span(steane_x)
s0, s1 = estado(7, 0, DX), estado(7, int("0000111", 2), DX)
print("|0_L| (suma de D) y |1_L| (D + 0000111) estan en el espacio de codigo y son ortogonales:",
      np.allclose(P @ s0, s0), np.allclose(P @ s1, s1), np.isclose(s0 @ s1, 0))
rng = np.random.default_rng(3)
ok = True
for _ in range(30):
    u = int(rng.integers(0, 128)); v = P[:, u]
    if u in C:
        ok &= np.allclose(v, estado(7, u, DX) * np.linalg.norm(v)) and np.isclose(np.linalg.norm(v) ** 2, 1 / len(DX) )
    else:
        ok &= np.allclose(v, 0)
print("Pi|u> = (1/|D|) suma |u+v> si u en C_Z, y 0 si no (30 u al azar):", ok)
print("el espacio de codigo es span de |u+D_X> con u en C_Z (dos vectores distintos):", len({tuple(np.round(estado(7, u, DX), 6)) for u in C}) == 2)

print("\n=== 3. CSS corrige min(j,k): Steane contra todo error de un qubit ===")
n = 7
def Pauli_vec(tipo, q):
    return (1 << q if tipo in "XY" else 0), (1 << q if tipo in "ZY" else 0)
tablaZ = {}  # sindrome de errores X con las paridades Z
for q in range(7):
    ex = 1 << q
    tablaZ[tuple(dotc(ex, z) for z in steane_z)] = q
tablaX = {}
for q in range(7):
    ez = 1 << q
    tablaX[tuple(dotc(ez, x) for x in steane_x)] = q
exito = 0; tot = 0
for q in range(7):
    for t in "XYZ":
        ex, ez = Pauli_vec(t, q)
        sx = tuple(dotc(ex, z) for z in steane_z); sz = tuple(dotc(ez, x) for x in steane_x)
        cx = 1 << tablaZ[sx] if any(sx) else 0; cz = 1 << tablaX[sz] if any(sz) else 0
        tot += 1; exito += ((ex ^ cx) == 0 and (ez ^ cz) == 0)
print(f"X y Z corregidos por separado con Hamming: {exito}/{tot} errores de un qubit corregidos (X, Y, Z)")

print("\n=== 4. Codigo toroidal ===")
def toro(L):
    h = lambda i, j: (i % L) * L + (j % L)                       # arista horizontal que sale del vertice (i,j) hacia (i,j+1)
    v = lambda i, j: L * L + (i % L) * L + (j % L)               # arista vertical que sale de (i,j) hacia (i+1,j)
    zg = []; xg = []
    for i in range(L):
        for j in range(L):
            zg.append((1 << h(i, j)) | (1 << h(i + 1, j)) | (1 << v(i, j)) | (1 << v(i, j + 1)))        # baldosa
            xg.append((1 << h(i, j)) | (1 << h(i, j - 1)) | (1 << v(i, j)) | (1 << v(i - 1, j)))        # vertice
    return zg, xg, h, v
def distancia_x(L, zg, xg, n):
    """peso minimo de un X logico: conmuta con los Z (sindrome 0) y no esta en el span de los X."""
    Xs = span_basis = None
    base = []
    for g in xg:
        w = g
        for b in base: w = min(w, w ^ b)
        if w: base.append(w)
    def en_span(x):
        for b in sorted(base, reverse=True): x = min(x, x ^ b)
        return x == 0
    for w in range(1, L + 1):
        for pos in itertools.combinations(range(n), w):
            x = 0
            for p in pos: x |= 1 << p
            if all(dotc(x, z) == 0 for z in zg) and not en_span(x): return w
    return None
for L in (2, 3, 4):
    n = 2 * L * L; zg, xg, h, v = toro(L)
    pesos = {peso(g) for g in zg + xg}
    comm = matriz_comm(zg, xg)
    prodZ = 0
    for g in zg: prodZ ^= g
    prodX = 0
    for g in xg: prodX ^= g
    rz, rx = rango(zg), rango(xg)
    k = n - rz - rx
    print(f"L={L}: n={n}, pesos {pesos}, conmutan {comm}, producto de todas las Z = I: {prodZ == 0}, de las X = I: {prodX == 0}, rangos {rz}+{rx} = {rz + rx} (2L^2-2 = {2 * L * L - 2}), k = {k}")
    if L >= 3: print(f"      distancia (peso minimo de un X logico): {distancia_x(L, zg, xg, n)} (esperado L = {L})")
# criterio de lazos: X con sindrome nulo esta en el estabilizador <=> paridad par en todas las lineas horizontales y verticales
print("\ncriterio de la pagina: un X con sindrome nulo esta en el estabilizador <=> numero par de X en cada linea de aristas")
for L in (3, 4, 5):
    n = 2 * L * L; zg, xg, h, v = toro(L)
    lineasH = [sum(1 << h(i, j) for j in range(L)) for i in range(L)]      # fila i de aristas horizontales
    lineasV = [sum(1 << v(i, j) for i in range(L)) for j in range(L)]      # columna j de aristas verticales
    base = []
    for g in xg:
        w = g
        for b in base: w = min(w, w ^ b)
        if w: base.append(w)
    def en_span(x):
        for b in sorted(base, reverse=True): x = min(x, x ^ b)
        return x == 0
    # base del nucleo (conmuta con todos los Z): resolver por eliminacion
    filas = zg[:]
    # nucleo por fuerza bruta aleatoria: combinaciones de vertices-stabilizador + logicos
    rng = np.random.default_rng(L)
    acuerdos = 0; total = 0; nontriv = 0
    # generar elementos del nucleo: (a) estabilizadores X al azar (triviales), (b) estab. * lineas logicas (no triviales)
    logicosX = [sum(1 << v(i, j) for j in range(L)) for i in range(1)] + [sum(1 << h(i, j) for i in range(1)) for j in range(1)]
    # un X logico = lazo en la red DUAL; los generadores de peso 4 por vertice multiplican a lazos pequenos. Para obtener un lazo
    # no trivial cogemos el nucleo real: combinaciones lineales de la base del nucleo.
    # base del nucleo de Hz (Z-sindrome nulo):
    M = [z for z in zg]
    nucleo = []
    # eliminacion gaussiana sobre vectores columna de longitud len(zg) para cada posicion
    cols = [sum(((z >> p) & 1) << r for r, z in enumerate(zg)) for p in range(n)]
    piv = {}
    comb = {}
    for p in range(n):
        vec = cols[p]; c = 1 << p
        while vec:
            hb = vec.bit_length() - 1
            if hb in piv: vec ^= piv[hb][0]; c ^= piv[hb][1]
            else: piv[hb] = (vec, c); break
        if not vec: nucleo.append(c)
    for _ in range(400):
        x = 0
        for g in nucleo:
            if rng.integers(2): x ^= g
        par = all(peso(x & l) % 2 == 0 for l in lineasH + lineasV)
        triv = en_span(x)
        acuerdos += (par == triv); total += 1; nontriv += (not triv)
    print(f"  L={L}: dimension del nucleo {len(nucleo)} (n - rangoZ = {n - rango(zg)}), 400 muestras: criterio y pertenencia al estabilizador coinciden en {acuerdos}/{total} ({nontriv} no triviales)")

print("\n=== 5. Emparejamiento de peso minimo para errores X en el toroidal (solo bit-flip) ===")
def simula(L, p, ensayos, rng):
    zg, xg, h, v = toro(L); n = 2 * L * L
    # baldosa (i,j) como nodo; una arista (qubit) conecta las dos baldosas que toca
    baldosas = {}
    for r, g in enumerate(zg):
        for q in range(n):
            if (g >> q) & 1: baldosas.setdefault(q, []).append(r)
    G = nx.Graph()
    for q, (a, b) in baldosas.items(): G.add_edge(a, b, qubit=q)
    dist = dict(nx.all_pairs_shortest_path_length(G)); camino = dict(nx.all_pairs_shortest_path(G))
    lineasH = [sum(1 << h(i, j) for j in range(L)) for i in range(L)]
    lineasV = [sum(1 << v(i, j) for i in range(L)) for j in range(L)]
    fallos = 0
    for _ in range(ensayos):
        err = 0
        for q in range(n):
            if rng.random() < p: err |= 1 << q
        defectos = [r for r, g in enumerate(zg) if peso(err & g) % 2]
        if defectos:
            K = nx.Graph()
            for a, b in itertools.combinations(defectos, 2): K.add_edge(a, b, weight=dist[a][b])
            M = nx.min_weight_matching(K)
            corr = 0
            for a, b in M:
                ruta = camino[a][b]
                for s, t in zip(ruta, ruta[1:]): corr ^= 1 << G[s][t]["qubit"]
            resto = err ^ corr
        else: resto = err
        assert all(peso(resto & g) % 2 == 0 for g in zg)
        fallos += any(peso(resto & l) % 2 for l in lineasH + lineasV)
    return fallos / ensayos
rng = np.random.default_rng(11)
print("tasa de fallo logico (X) por emparejamiento, error de bit-flip p (cada qubit con X):")
for p in (0.05, 0.08, 0.10, 0.12, 0.15):
    print(f"  p = {p:.2f}: ", {L: round(simula(L, p, 1200, rng), 3) for L in (4, 6, 8)})

print("\n=== 6. Codigo de superficie rotado ===")
def rotado(d):
    gens = []
    for i in range(-1, d):
        for j in range(-1, d):
            qs = [(a, b) for a, b in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)) if 0 <= a < d and 0 <= b < d]
            tipo = "X" if (i + j) % 2 == 0 else "Z"
            if len(qs) == 4: gens.append((tipo, qs))
            elif len(qs) == 2:
                if (i in (-1, d - 1) and tipo == "X") or (j in (-1, d - 1) and tipo == "Z"): gens.append((tipo, qs))
    return gens
for d in (3, 5):
    gens = rotado(d); n = d * d
    idx = lambda q: q[0] * d + q[1]
    zg = [sum(1 << idx(q) for q in qs) for t, qs in gens if t == "Z"]
    xg = [sum(1 << idx(q) for q in qs) for t, qs in gens if t == "X"]
    k = n - rango(zg) - rango(xg)
    print(f"d={d}: qubits {n}, generadores {len(zg) + len(xg)} (n-1 = {n - 1}) minimos: {rango(zg) + rango(xg) == len(zg) + len(xg)}, conmutan {matriz_comm(zg, xg)}, k = {k}, pesos {sorted({peso(g) for g in zg + xg})}")
    print(f"     distancia (X logico): {distancia_x(d, zg, xg, n)} (esperado {d}); un toroidal de distancia {d} usa {2 * d * d} qubits y codifica 2; el rotado usa {n} y codifica 1")
