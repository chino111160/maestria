"""Paso 17: algoritmos de consulta (curso IBM 'Fundamentals of quantum algorithms', Leccion 1).

Vector de estado exacto con numpy; la consulta es U_f: |x>|y> -> |x>|y xor f(x)>.
Se verifica:
  1. Deutsch: las 4 funciones de la pagina (f1 const 0, f2 identidad, f3 negacion, f4 const 1): P(medir 0) = 1 si constante, 0 si balanceada.
  2. Deutsch-Jozsa (n = 1..6): P(0^n) = 1 / 0; el estado final coincide con la formula del curso; conteos de consultas:
     determinista 2^(n-1) + 1 y error probabilista 2^(-k+1) (k = 11 -> > 99,9 %).
  3. Bernstein-Vazirani: un solo circuito recupera s.
  4. Simon con la tabla del curso (n = 3, m = 5, s = 011): la tabla cumple la promesa; p(y) uniforme sobre y.s = 0.
  5. Post-procesado de Simon: con k = n + r ejecuciones, P(espacio nulo = {0, s}) >= 1 - 2^(-r); y con k = n + 10 recupera s.
NO se verifica: la cota inferior clasica 2^(n/2 - 1) - 1 de Simon, ni 'recursive Fourier sampling'.
"""
import numpy as np
from itertools import product

rng = np.random.default_rng(17)


def hadamard_all(state, axes_bits, n_total):
    """Aplica H a los qubits indicados de un estado con forma (2,)*n_total."""
    H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    for ax in axes_bits:
        state = np.moveaxis(np.tensordot(H, state, axes=([1], [ax])), 0, ax)
    return state


def aplicar_Uf(state, f, n, m):
    """state con forma (2,)*n + (2,)*m (primero x, luego y); f: tupla de n bits -> entero de m bits."""
    out = np.zeros_like(state)
    for x in product((0, 1), repeat=n):
        fx = f(x)
        for y in product((0, 1), repeat=m):
            yv = int("".join(map(str, y)), 2) if m else 0
            yn = yv ^ fx
            ybits = tuple(int(b) for b in format(yn, f"0{m}b")) if m else ()
            out[x + ybits] += state[x + y]
    return out


def dj_final(f, n):
    """Circuito de Deutsch-Jozsa / Deutsch / BV: |0>^n |1> -> H^(n+1) -> U_f -> H^n. Devuelve estado (2,)*(n+1)."""
    st = np.zeros((2,) * (n + 1))
    st[(0,) * n + (1,)] = 1
    st = hadamard_all(st, range(n + 1), n + 1)
    st = aplicar_Uf(st, f, n, 1)
    return hadamard_all(st, range(n), n + 1)


print("== 1. Deutsch ==")
fs = {"f1 (constante 0)": lambda x: 0, "f2 (identidad)": lambda x: x[0], "f3 (negacion)": lambda x: 1 - x[0], "f4 (constante 1)": lambda x: 1}
for nombre, f in fs.items():
    st = dj_final(f, 1)
    p0 = float(np.sum(np.abs(st[0, :]) ** 2))
    print(f"  {nombre:<18} P(medir 0) = {p0:.4f}  -> {'constante' if p0 > 0.5 else 'balanceada'}  (1 consulta)")

print("\n== 2. Deutsch-Jozsa ==")
for n in range(1, 7):
    N = 2 ** n
    const = [lambda x: 0, lambda x: 1]
    ok = True
    for f in const:
        st = dj_final(f, n)
        ok &= np.isclose(np.sum(np.abs(st[(0,) * n]) ** 2), 1)
    for _ in range(5):
        mitad = set(rng.choice(N, N // 2, replace=False).tolist())
        fb = lambda x, mitad=mitad: int(int("".join(map(str, x)), 2) in mitad)
        st = dj_final(fb, n)
        ok &= np.isclose(np.sum(np.abs(st[(0,) * n]) ** 2), 0)
    print(f"  n={n}: P(0^n) = 1 en constantes y 0 en 5 balanceadas al azar: {bool(ok)} | clasico determinista: 2^(n-1)+1 = {N // 2 + 1} consultas")
# formula: estado tras la segunda capa de H = |-> (x) 2^-n sum_x sum_y (-1)^(f(x)+x.y)|y>
n = 3
mitad = set(rng.choice(8, 4, replace=False).tolist())
fb = lambda x: int(int("".join(map(str, x)), 2) in mitad)
st = dj_final(fb, n)
amp = np.zeros(8)
for y in range(8):
    for x in range(8):
        xb = [int(b) for b in format(x, "03b")]
        yb = [int(b) for b in format(y, "03b")]
        amp[y] += (-1) ** (fb(tuple(xb)) + int(np.dot(xb, yb)) % 2) / 8
minus = np.array([1, -1]) / np.sqrt(2)
pred = np.einsum("a,b->ab", amp, minus).reshape((2,) * 4)                # amp(y) (x) |->
print("  n=3: estado final == |-> (x) 2^-n sum (-1)^(f(x)+x.y)|y> (formula del curso):", np.allclose(st, pred))
k = 11
print(f"  probabilista: error 2^(-k+1) con k={k}: {2 ** (-k + 1):.5f} -> acierto {1 - 2 ** (-k + 1):.5f} (> 99,9 %: {1 - 2 ** (-k + 1) > 0.999})")
# simulacion del clasico probabilista: k cadenas aleatorias distintas?; el curso las toma al azar
N, fallos, T = 64, 0, 20000
for _ in range(T):
    mitad = set(rng.choice(N, N // 2, replace=False).tolist())
    xs = rng.integers(0, N, k)
    if len({int(x in mitad) for x in xs}) == 1:
        fallos += 1
print(f"  simulacion (N=64, balanceada, k={k} muestras con reemplazo): fallo observado {fallos / T:.5f} vs 2^(-k+1) = {2 ** (-k + 1):.5f}")

print("\n== 3. Bernstein-Vazirani ==")
for s in ("1011", "0000", "1111", "0110"):
    n = len(s)
    sb = [int(b) for b in s]
    f = lambda x, sb=sb: int(np.dot(x, sb)) % 2
    st = dj_final(f, n)
    probs = (np.abs(st) ** 2).sum(axis=-1)
    y = np.unravel_index(np.argmax(probs), probs.shape)
    print(f"  s={s}: salida {''.join(map(str, y))} con prob {probs[y]:.4f}")

print("\n== 4. Simon: tabla del curso (n=3, m=5, s=011) ==")
tabla = {"000": "10011", "001": "00101", "010": "00101", "011": "10011", "100": "11010", "101": "00001", "110": "00001", "111": "11010"}
s = "011"
xor = lambda a, b: "".join(str(int(p) ^ int(q)) for p, q in zip(a, b))
promesa = all((tabla[a] == tabla[b]) == (a == b or xor(a, s) == b) for a in tabla for b in tabla)
print("  la tabla cumple la promesa f(x)=f(y) <=> x=y o x xor s = y:", promesa)


def probs_simon(tabla, n, m):
    st = np.zeros((2,) * (n + m))
    st[(0,) * (n + m)] = 1
    st = hadamard_all(st, range(n), n + m)
    f = lambda x: int(tabla["".join(map(str, x))], 2)
    st = aplicar_Uf(st, f, n, m)
    st = hadamard_all(st, range(n), n + m)
    return (np.abs(st) ** 2).reshape(2 ** n, 2 ** m).sum(axis=1)


p = probs_simon(tabla, 3, 5)
for y in range(8):
    yb = format(y, "03b")
    dot = sum(int(a) * int(b) for a, b in zip(yb, s)) % 2
    print(f"    y={yb}: p = {p[y]:.4f}  (y.s = {dot})", end="  |" if y % 2 == 0 else "\n")
print("  p(y) = 1/4 si y.s = 0 y 0 si y.s = 1 (2^-(n-1) = 0,25):", all(np.isclose(p[y], 0.25 if sum(int(a) * int(b) for a, b in zip(format(y, '03b'), s)) % 2 == 0 else 0) for y in range(8)))

print("\n== 5. Post-procesado de Simon (eliminacion en GF(2)) ==")


def funcion_simon(n, s):
    """Funcion 2 a 1 aleatoria con f(x)=f(x xor s); s != 0."""
    f, etiquetas, sig = {}, {}, 0
    for x in range(2 ** n):
        r = min(x, x ^ s)
        if r not in etiquetas:
            etiquetas[r] = sig
            sig += 1
        f[x] = etiquetas[r]
    perm = rng.permutation(sig)
    return {x: int(perm[v]) for x, v in f.items()}


def muestras_simon(n, s, k):
    """Distribucion exacta: uniforme sobre y con y.s = 0."""
    ys = [y for y in range(2 ** n) if bin(y & s).count("1") % 2 == 0]
    return rng.choice(ys, k)


def espacio_nulo(n, ys):
    return [v for v in range(2 ** n) if all(bin(int(y) & v).count("1") % 2 == 0 for y in ys)]


n, T = 4, 3000
s = 0b0110
f = funcion_simon(n, s)
print("  funcion de prueba cumple la promesa:", all((f[a] == f[b]) == (a == b or a ^ s == b) for a in f for b in f))
print("   r   P(nulo = {0,s}) simulado   cota 1 - 2^-r")
for r in (1, 2, 4, 6, 10):
    ok = sum(set(espacio_nulo(n, muestras_simon(n, s, n + r))) == {0, s} for _ in range(T))
    print(f"  {r:>2}   {ok / T:.4f}                    {1 - 2 ** -r:.4f}")
rec = 0
for _ in range(T):
    nulo = [v for v in espacio_nulo(n, muestras_simon(n, s, n + 10)) if v != 0]
    rec += nulo == [s]
print(f"  k = n + 10 = {n + 10}: s recuperado en {rec}/{T} ({rec / T:.4f}; el curso dice > 99,9 %)")
