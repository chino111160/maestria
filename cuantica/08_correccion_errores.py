"""Paso 8: correccion de errores cuanticos: repeticion de 3 qubits, fase y Shor de 9.

Contrasta con la Leccion 1 de 'Foundations of Quantum Error Correction' (IBM).
Todo con vector de estado exacto. Los codigos de 9 qubits usan un decodificador
IDEAL: el sindrome se obtiene como valores esperados de los estabilizadores
(medicion perfecta), no con circuitos de ancillas; solo el codigo de 3 qubits
de la parte 1 usa ancillas reales.
Convencion Qiskit: en una etiqueta de Pauli, el ultimo caracter actua sobre el qubit 0.
"""
import itertools
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Pauli, partial_trace, state_fidelity


def entrada() -> QuantumCircuit:
    """Estado logico de entrada ry(1.1) rz(0.7)|0>: alfa y beta no nulos, asi
    cualquier error logico (X, Y o Z) cambia la fidelidad."""
    qc = QuantumCircuit(1)
    qc.ry(1.1, 0)
    qc.rz(0.7, 0)
    return qc


def pauli(spec: dict, n: int) -> Pauli:
    lab = ["I"] * n
    for q, p in spec.items():
        lab[n - 1 - q] = p
    return Pauli("".join(lab))


# ---------------------------------------------------------------- 1. Repeticion con ancillas
print("== 1. Codigo de repeticion de 3 qubits (bit-flip) con circuito de sindrome ==")


def circuito_3q(error, q_err):
    qc = QuantumCircuit(5)                        # datos 0-2, ancillas 3-4
    qc.compose(entrada(), qubits=[0], inplace=True)
    qc.cx(0, 1)
    qc.cx(0, 2)                                   # codificar
    if error:
        getattr(qc, error.lower())(q_err)
    return qc


def corrige_3q(error, q_err):
    qc = circuito_3q(error, q_err)
    qc.cx(0, 3)
    qc.cx(1, 3)
    qc.cx(1, 4)
    qc.cx(2, 4)                                   # sindrome en las ancillas
    sind = int(np.argmax(Statevector(qc).probabilities([3, 4])))   # bit 0 = ancilla 3
    qc.x(4)
    qc.ccx(3, 4, 0)
    qc.x(4)                                       # (anc3, anc4) = (1, 0) -> X en q0
    qc.ccx(3, 4, 1)                               # (1, 1) -> X en q1
    qc.x(3)
    qc.ccx(3, 4, 2)
    qc.x(3)                                       # (0, 1) -> X en q2
    rho = partial_trace(Statevector(qc), [3, 4])
    ref = QuantumCircuit(3)
    ref.compose(entrada(), qubits=[0], inplace=True)
    ref.cx(0, 1)
    ref.cx(0, 2)
    return sind, float(state_fidelity(rho, Statevector(ref)))


print("sindrome (anc4 anc3) y fidelidad tras corregir:")
for error, q in ((None, None), ("X", 0), ("X", 1), ("X", 2), ("Z", 1)):
    s, f = corrige_3q(error, q)
    nombre = "sin error" if error is None else f"{error} en q{q}"
    print(f"  {nombre:<10} sindrome = {s:02b}  fidelidad = {f:.4f}")
print("(X en q0, q1, q2 dan sindromes distintos y fidelidad 1; Z no se detecta: sindrome 00 y fidelidad < 1)")


# ---------------------------------------------------------------- Decodificador generico por estabilizadores
def preparar(n, codificar, estabs, tipos=("X", "Y", "Z")):
    """Tabla sindrome -> correccion. 'tipos' son los errores que el codigo debe corregir: en los
    codigos de 3 qubits solo uno (Y comparte sindrome con X o con Z y daria una correccion equivocada)."""
    qc = QuantumCircuit(n)
    qc.compose(entrada(), qubits=[0], inplace=True)
    codificar(qc)
    logico = Statevector(qc)
    tabla = {}
    candidatos = [("I", None)] + [(p, q) for q in range(n) for p in tipos]
    for p, q in candidatos:
        e = pauli({} if q is None else {q: p}, n)
        s = sindrome(logico.evolve(e), estabs)
        tabla.setdefault(s, e)
    return logico, tabla


def sindrome(sv, estabs):
    return tuple(int(round(float(np.real(sv.expectation_value(S))))) for S in estabs)


def recupera(logico, tabla, estabs, errores):
    """Aplica {qubit: Pauli} al estado logico, decodifica y devuelve la fidelidad con el original."""
    n = logico.num_qubits
    sv = logico.evolve(pauli(errores, n)) if errores else logico
    corr = tabla.get(sindrome(sv, estabs))
    if corr is not None:
        sv = sv.evolve(corr)
    return abs(logico.inner(sv)) ** 2


def prob_fallo(flags, p, n):
    """P(fallo) = suma de p^k (1-p)^(n-k) sobre los subconjuntos de k errores que el decodificador no corrige."""
    return sum(p ** len(s) * (1 - p) ** (n - len(s)) for s, fallo in flags.items() if fallo)


def equilibrio(flags, n):
    a, b = 1e-4, 0.6
    f = lambda p: prob_fallo(flags, p, n) - p
    for _ in range(80):
        m = (a + b) / 2
        if f(a) * f(m) <= 0:
            b = m
        else:
            a = m
    return (a + b) / 2


# ---------------------------------------------------------------- 2. Fase
print("\n== 2. Codigo de repeticion de fase (3 qubits, base |+>/|->) ==")


def cod_fase(qc):
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.h([0, 1, 2])


est_fase = [pauli({0: "X", 1: "X"}, 3), pauli({1: "X", 2: "X"}, 3)]
lg_f, tb_f = preparar(3, cod_fase, est_fase, tipos=("Z",))
for p_, q in (("Z", 0), ("Z", 1), ("Z", 2), ("X", 1)):
    print(f"  {p_} en q{q}: fidelidad tras decodificar = {recupera(lg_f, tb_f, est_fase, {q: p_}):.4f}")
print("(un Z se corrige; un X no: el codigo de fase es el dual del de bit-flip)")


# ---------------------------------------------------------------- 3. Shor
print("\n== 3. Codigo de Shor de 9 qubits ==")


def cod_shor(qc):
    qc.cx(0, 3)
    qc.cx(0, 6)
    qc.h([0, 3, 6])
    for b in (0, 3, 6):
        qc.cx(b, b + 1)
        qc.cx(b, b + 2)


est_shor = []
for b in (0, 3, 6):
    est_shor += [pauli({b: "Z", b + 1: "Z"}, 9), pauli({b + 1: "Z", b + 2: "Z"}, 9)]
est_shor += [pauli({q: "X" for q in range(0, 6)}, 9), pauli({q: "X" for q in range(3, 9)}, 9)]
lg_s, tb_s = preparar(9, cod_shor, est_shor)

q0 = QuantumCircuit(9)
cod_shor(q0)
ket0 = Statevector(q0)
esperado = np.zeros(512, dtype=complex)
for a, b, c in itertools.product((0, 7), repeat=3):       # cada bloque es 000 o 111
    esperado[a | (b << 3) | (c << 6)] = 1 / (2 * np.sqrt(2))
print("|0_L> = (|000>+|111>)^3 / (2 sqrt 2):", np.allclose(ket0.data, esperado))
print(f"estabilizadores: {len(est_shor)} (6 de tipo ZZ y 2 de tipo X de seis qubits); "
      f"sindromes distintos en la tabla: {len(tb_s)} (de 28 casos: identidad y 27 errores de un qubit)")

todos_ok = all(recupera(lg_s, tb_s, est_shor, {q: p_}) > 1 - 1e-9 for q in range(9) for p_ in "XYZ")
print("los 27 errores de un solo qubit (X, Y, Z en cada uno) se corrigen:", todos_ok)

pares = list(itertools.combinations(range(9), 2))
y_ok = sum(recupera(lg_s, tb_s, est_shor, {a: "Y", b: "Y"}) > 1 - 1e-9 for a, b in pares)
print(f"pares de errores Y corregidos: {y_ok} de {len(pares)} (el curso: con dos errores falla)")
print(f"dos Z en el mismo bloque (q0, q1): fidelidad {recupera(lg_s, tb_s, est_shor, {0: 'Z', 1: 'Z'}):.4f}"
      " (degenerado: no falla)")
print(f"dos X en el mismo bloque (q0, q1): fidelidad {recupera(lg_s, tb_s, est_shor, {0: 'X', 1: 'X'}):.4f}"
      " (falla)")


# ---------------------------------------------------------------- 4. Punto de equilibrio
print("\n== 4. Punto de equilibrio: probabilidad de fallo logico frente a p ==")
est_bf = [pauli({0: "Z", 1: "Z"}, 3), pauli({1: "Z", 2: "Z"}, 3)]


def cod_bf(qc):
    qc.cx(0, 1)
    qc.cx(0, 2)


lg_b, tb_b = preparar(3, cod_bf, est_bf, tipos=("X",))
flags_b = {}
for k in range(4):
    for sub in itertools.combinations(range(3), k):
        flags_b[sub] = recupera(lg_b, tb_b, est_bf, {q: "X" for q in sub}) < 1 - 1e-9
for p in (0.01, 0.1, 0.3):
    print(f"  3 qubits, errores X, p={p}: simulado {prob_fallo(flags_b, p, 3):.5f}"
          f"   curso 3p^2-2p^3 = {3 * p * p - 2 * p ** 3:.5f}")
print(f"  equilibrio 3 qubits: {equilibrio(flags_b, 3):.4f}   (curso: 1/2)")

flags_s = {}
for k in range(10):                                        # 512 subconjuntos de errores Y
    for sub in itertools.combinations(range(9), k):
        flags_s[sub] = recupera(lg_s, tb_s, est_shor, {q: "Y" for q in sub}) < 1 - 1e-9
analitico = lambda p: 1 - (1 - p) ** 9 - 9 * p * (1 - p) ** 8
for p in (0.01, 0.0323, 0.1):
    print(f"  Shor, errores Y, p={p}: simulado {prob_fallo(flags_s, p, 9):.5f}"
          f"   curso 1-(1-p)^9-9p(1-p)^8 = {analitico(p):.5f}")
print(f"  equilibrio Shor: {equilibrio(flags_s, 9):.4f}   (curso: ~0.0323)")
print("(por debajo del equilibrio codificar ayuda; por encima, empeora)")


# ---------------------------------------------------------------- 5. Formalismo de estabilizadores: n, k, d
print("\n== 5. Parametros [[n, k, d]] por fuerza bruta (Leccion 2 del curso) ==")


def grupo_estabilizador(gens):
    """Elementos del grupo generado, como pares (x, z) de bits (se ignoran las fases)."""
    n = gens[0].num_qubits
    base = Pauli("I" * n)
    actual = {(tuple(base.x), tuple(base.z)): base}
    for g in gens:
        nuevos = {}
        for k, e in actual.items():
            h = e.compose(g)
            nuevos[(tuple(h.x), tuple(h.z))] = h
        actual.update(nuevos)
    return actual


def parametros(gens, nombre):
    n = gens[0].num_qubits
    conmutan = all(a.commutes(b) for a in gens for b in gens)
    grupo = grupo_estabilizador(gens)
    r = len(gens)
    k = n - r
    # distancia: peso minimo de un Pauli que conmuta con todos los generadores y no esta en el grupo
    d = None
    for w in range(1, n + 1):
        for pos in itertools.combinations(range(n), w):
            for ps in itertools.product("XYZ", repeat=w):
                e = pauli(dict(zip(pos, ps)), n)
                if all(e.commutes(g) for g in gens) and (tuple(e.x), tuple(e.z)) not in grupo:
                    d = w
                    break
            if d:
                break
        if d:
            break
    print(f"  {nombre}: generadores conmutan = {conmutan}; |grupo| = {len(grupo)} (2^{r} = {2 ** r}); "
          f"[[n={n}, k={k}, d={d}]]")


parametros(est_shor, "Shor")
est_5q = [Pauli(s) for s in ("XZZXI", "IXZZX", "XIXZZ", "ZXIXZ")]
parametros(est_5q, "codigo de 5 qubits (generadores del curso)")
parametros(est_bf, "repeticion de 3 qubits (ZZI, IZZ)")
print("(d = peso minimo de un Pauli no detectable y no trivial; corrige errores de peso hasta (d-1)/2)")
