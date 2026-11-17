"""Paso 9: codigos CSS y codigo toroidal: parametros [[n, k, d]] y prueba de 'es CSS'.

Contrasta con la Leccion 3 de 'Foundations of Quantum Error Correction' (IBM).
Algebra sobre GF(2) con enteros como mascaras de bits (sin Qiskit): un Pauli sin fase
es un vector (x | z) de 2n bits; dos Pauli conmutan si x1.z2 + z1.x2 = 0 (mod 2).
No se simula ningun decodificador (el curso cita emparejamiento de peso minimo y un
umbral de ~10 %: eso aqui NO se verifica).
"""
import itertools


def etiqueta(s):
    """'XZZXI' -> mascara; el ultimo caracter actua sobre el qubit 0 (convencion de Qiskit)."""
    n = len(s)
    v = 0
    for pos, c in enumerate(s):
        q = n - 1 - pos
        if c in "XY":
            v |= 1 << q
        if c in "ZY":
            v |= 1 << (n + q)
    return v


def desde_soporte(n, tipo, qubits):
    v = 0
    for q in qubits:
        v |= 1 << (q if tipo == "X" else n + q)
    return v


def paridad(v):
    return bin(v).count("1") & 1


def conmutan(a, b, n):
    ax, az = a & ((1 << n) - 1), a >> n
    bx, bz = b & ((1 << n) - 1), b >> n
    return paridad((ax & bz) ^ (az & bx)) == 0


def base_xor(vectores):
    """Base independiente (eliminacion gaussiana sobre GF(2)); devuelve dict pivote -> vector."""
    base = {}
    for v in vectores:
        for p in sorted(base, reverse=True):
            if v >> p & 1:
                v ^= base[p]
        if v:
            base[v.bit_length() - 1] = v
    return base


def en_span(v, base):
    for p in sorted(base, reverse=True):
        if v >> p & 1:
            v ^= base[p]
    return v == 0


def elementos(gens):
    """Todos los elementos del grupo (2^r), ignorando fases."""
    grupo = [0]
    for g in gens:
        grupo += [e ^ g for e in grupo]
    return grupo


def es_css(gens, n):
    """CSS <=> el grupo esta generado por sus elementos puramente X y puramente Z."""
    mask = (1 << n) - 1
    puros = [e for e in elementos(gens) if (e & mask) == 0 or (e >> n) == 0]
    return len(base_xor(puros)) == len(gens)


def distancia(gens, n, wmax):
    base = base_xor(gens)
    for w in range(1, wmax + 1):
        for pos in itertools.combinations(range(n), w):
            for tipos in itertools.product("XYZ", repeat=w):
                v = 0
                for q, t in zip(pos, tipos):
                    if t in "XY":
                        v |= 1 << q
                    if t in "ZY":
                        v |= 1 << (n + q)
                if all(conmutan(v, g, n) for g in gens) and not en_span(v, base):
                    return w
    return None


def informe(nombre, gens, n, wmax):
    base = base_xor(gens)
    r = len(base)
    ok = all(conmutan(a, b, n) for a in gens for b in gens)
    css = es_css(list(base.values()), n) if r <= 18 else "n/d"
    d = distancia(list(base.values()), n, wmax)
    print(f"  {nombre:<26} n={n:>2}  generadores dados={len(gens):>2}  independientes r={r:>2}  "
          f"conmutan={ok}  [[{n},{n - r},{d}]]  CSS={css}")
    return n - r, d


print("== Parametros [[n, k, d]] y prueba de CSS (fuerza bruta sobre GF(2)) ==")

# Shor: seis ZZ dentro de los bloques y dos X de seis qubits
shor = []
for b in (0, 3, 6):
    shor += [desde_soporte(9, "Z", (b, b + 1)), desde_soporte(9, "Z", (b + 1, b + 2))]
shor += [desde_soporte(9, "X", range(0, 6)), desde_soporte(9, "X", range(3, 9))]
informe("Shor", shor, 9, 3)

# Steane: matriz de paridad del codigo de Hamming [7,4,3], usada para generadores X y Z
H = [(0, 2, 4, 6), (1, 2, 5, 6), (3, 4, 5, 6)]
steane = [desde_soporte(7, "X", f) for f in H] + [desde_soporte(7, "Z", f) for f in H]
informe("Steane (Hamming [7,4,3])", steane, 7, 3)

# Codigo de 5 qubits: generadores del curso (Leccion 2)
cinco = [etiqueta(s) for s in ("XZZXI", "IXZZX", "XIXZZ", "ZXIXZ")]
informe("5 qubits (no CSS?)", cinco, 5, 3)

# Repeticion de 3 qubits y su version de fase (ambas CSS)
informe("repeticion bit-flip", [desde_soporte(3, "Z", (0, 1)), desde_soporte(3, "Z", (1, 2))], 3, 2)
informe("repeticion de fase", [desde_soporte(3, "X", (0, 1)), desde_soporte(3, "X", (1, 2))], 3, 2)


def toroidal(L):
    """Qubits en las aristas: h(i,j) = i*L+j (arista hacia la derecha) y v(i,j) = L*L + i*L+j (hacia abajo)."""
    h = lambda i, j: (i % L) * L + (j % L)
    v = lambda i, j: L * L + (i % L) * L + (j % L)
    n = 2 * L * L
    gens = []
    for i in range(L):
        for j in range(L):
            gens.append(desde_soporte(n, "X", (h(i, j), h(i, j - 1), v(i, j), v(i - 1, j))))   # vertice
            gens.append(desde_soporte(n, "Z", (h(i, j), h(i + 1, j), v(i, j), v(i, j + 1))))   # cara
    return gens, n


print("\n== Codigo toroidal (Kitaev): [[2 L^2, 2, L]] segun el curso ==")
for L in (2, 3):
    gens, n = toroidal(L)
    base = base_xor(gens)
    r = len(base)
    ok = all(conmutan(a, b, n) for a in gens for b in gens)
    d = distancia(list(base.values()), n, L)
    print(f"  L={L}: n={n}  generadores dados={len(gens)} (= 2 L^2)  independientes r={r} (curso: 2 L^2 - 2 = {2 * L * L - 2})  "
          f"conmutan={ok}  [[{n},{n - r},{d}]]  (curso: [[{2 * L * L},2,{L}]])")
print("  (CSS por construccion: generadores solo X en vertices y solo Z en caras)")

print("\n(d = peso minimo de un Pauli no detectable y no trivial; los resultados son de fuerza bruta,")
print(" no hay decodificador: el umbral cercano al 10 % que cita el curso no se verifica aqui)")
