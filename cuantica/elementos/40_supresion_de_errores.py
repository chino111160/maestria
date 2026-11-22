"""Paso 40 - Comprueba la leccion 3 (Error suppression and tailoring) del curso IBM Quantum Learning
"Tools for quantum advantage": desacoplamiento dinamico (XX, XY4) y twirling de Pauli.

Sin hardware: NumPy y Qiskit. Los datos de hardware de la pagina (ibm_fez) se usan solo como numeros a contrastar.
 A. Desacoplamiento dinamico con pulsos ideales: ruido casi estatico en Z, ruido isotropo, ruido con tiempo de correlacion.
 B. Ajuste de juguete (ruido de fase gaussiano con correlacion exponencial) a los puntos de hardware de la pagina.
 C. Aritmetica de la pagina: mejoras relativas, retardos, profundidad de 2 qubits con barreras.
 D. Twirling: validez de los 16 twirls del CNOT; acumulacion coherente en pares CX; el ejemplo GHZ con sobrerrotacion ZZ.
"""
import itertools

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from scipy.linalg import expm

np.set_printoptions(precision=4, suppress=True, linewidth=120)
rng = np.random.default_rng(11)
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
SIG = [X, Y, Z]

print("== A. Desacoplamiento dinamico con pulsos ideales ==")
estados = {
    "|+>": np.array([1, 1]) / np.sqrt(2), "|->": np.array([1, -1]) / np.sqrt(2),
    "|+i>": np.array([1, 1j]) / np.sqrt(2), "|-i>": np.array([1, -1j]) / np.sqrt(2),
    "|0>": np.array([1, 0], dtype=complex), "|1>": np.array([0, 1], dtype=complex),
}


def evoluciona(B, T, secuencia):
    """Campo estatico B (rad por unidad de tiempo) durante T con pulsos instantaneos."""
    H = sum(b * s for b, s in zip(B, SIG)) / 2
    if secuencia == "ninguna":
        return expm(-1j * H * T)
    if secuencia == "XX":
        W = expm(-1j * H * T / 2)
        return X @ W @ X @ W
    if secuencia == "XY4":
        W = expm(-1j * H * T / 4)
        return Y @ W @ X @ W @ Y @ W @ X @ W  # espera, X, espera, Y, espera, X, espera, Y
    raise ValueError


print("  XY4 deja el estado invariante salvo fase global: (Y X Y X) =", np.round(Y @ X @ Y @ X, 3).tolist())
T = 1.0
for sigma in (0.3, 1.0):
    print(f"  campo estatico isotropo, desviacion {sigma} rad por unidad de tiempo, T = {T}: fidelidad media sobre 400 campos")
    campos = rng.normal(0, sigma, (400, 3))
    campos_z = np.zeros((400, 3))
    campos_z[:, 2] = rng.normal(0, sigma, 400)
    print("    secuencia | solo Z, |+> | isotropo, |+> | isotropo, media de 6 estados")
    for sec in ("ninguna", "XX", "XY4"):
        fz = np.mean([abs(estados["|+>"].conj() @ evoluciona(B, T, sec) @ estados["|+>"])**2 for B in campos_z])
        fi = np.mean([abs(estados["|+>"].conj() @ evoluciona(B, T, sec) @ estados["|+>"])**2 for B in campos])
        f6 = np.mean([abs(v.conj() @ evoluciona(B, T, sec) @ v)**2 for B in campos for v in estados.values()])
        print(f"    {sec:9s} | {fz:11.4f} | {fi:13.4f} | {f6:.4f}")

print("\n  ruido de fase con tiempo de correlacion finito (Ornstein-Uhlenbeck): coherencia exp(-<phi^2>/2)")


def varianza_fase(T, tau_c, sigma, secuencia, n=1200):
    t = (np.arange(n) + 0.5) * T / n
    if secuencia == "ninguna":
        s = np.ones(n)
    elif secuencia == "XX":
        s = np.where(t < T / 2, 1.0, -1.0)  # pulso X a T/2 (y otro al final)
    else:  # XY4: pulsos en T/4, T/2, 3T/4; el signo de Z alterna con cada pulso
        s = np.array([1, -1, 1, -1])[np.minimum((t / (T / 4)).astype(int), 3)]
    dt = T / n
    K = sigma**2 * np.exp(-np.abs(t[:, None] - t[None, :]) / tau_c)
    return float(s @ K @ s) * dt * dt


for tau_c in (5.0, 50.0, 1e4):
    print(f"  tau_c = {tau_c:g} us, sigma = 0.15 rad/us:")
    for Tm in (1.36, 6.8, 34.0):
        fila = []
        for sec in ("ninguna", "XX", "XY4"):
            fila.append(f"{sec}: {np.exp(-varianza_fase(Tm, tau_c, 0.15, sec) / 2):.3f}")
        print(f"    T = {Tm:5.2f} us -> " + "; ".join(fila))

print("  coste de los pulsos: con error de pulso p por pulso (supuesto mio, no de la pagina), la coherencia se multiplica por (1-2p)^n_pulsos")
tau_c, sigma = 20.0, 0.15
for p in (5e-4, 5e-3):
    print(f"    p = {p}: T (us) | sin DD | XX (2 pulsos) | XY4 (4 pulsos)")
    for Tm in (0.1, 0.5, 2.0, 10.0):
        base = np.exp(-varianza_fase(Tm, tau_c, sigma, "ninguna") / 2)
        xx = np.exp(-varianza_fase(Tm, tau_c, sigma, "XX") / 2) * (1 - 2 * p)**2
        x4 = np.exp(-varianza_fase(Tm, tau_c, sigma, "XY4") / 2) * (1 - 2 * p)**4
        print(f"      {Tm:6.1f}     | {base:.4f} | {xx:.4f}        | {x4:.4f}")

print("\n== B. Ajuste de juguete a los puntos de hardware de la pagina (ibm_fez, |<X>| medio de 10 qubits) ==")
T1ex = np.array([0, 1.36, 2.72, 4.08, 5.44, 6.80])
nodd1 = np.array([0.954, 0.827, 0.793, 0.729, 0.661, 0.586])
xx1 = np.array([0.961, 0.927, 0.900, 0.876, 0.854, 0.826])
T2ex = np.array([0, 6.8, 13.6, 20.4, 27.2, 34.0])
nodd2 = np.array([0.968, 0.612, 0.462, 0.339, 0.225, 0.204])
xy4 = np.array([0.968, 0.839, 0.705, 0.580, 0.481, 0.393])
Tt = np.concatenate([T1ex, T2ex])
d_nodd = np.concatenate([nodd1, nodd2])
mejor = None
for sigma in np.linspace(0.02, 0.4, 20):
    for tau_c in (0.5, 1, 2, 5, 10, 20, 50, 200):
        v0 = 0.96
        pred_nodd = np.array([v0 * np.exp(-varianza_fase(t, tau_c, sigma, "ninguna") / 2) if t > 0 else v0 for t in Tt])
        err = np.sum((pred_nodd - d_nodd)**2)
        if mejor is None or err < mejor[0]:
            mejor = (err, sigma, tau_c)
err, sigma_f, tau_f = mejor
print(f"  ajuste solo con los puntos SIN DD: sigma = {sigma_f:.3f} rad/us, tau_c = {tau_f} us, error cuadratico = {err:.4f}")
for nombre, T_, med in (("XX (hardware)", T1ex, xx1), ("XY4 (hardware)", T2ex, xy4)):
    sec = "XX" if "XX" in nombre else "XY4"
    pred = np.array([0.96 * np.exp(-varianza_fase(t, tau_f, sigma_f, sec) / 2) if t > 0 else 0.96 for t in T_])
    print(f"  {nombre}: medido {med}; modelo con ese ruido {np.round(pred, 3)}")
print("  (modelo gaussiano de fase pura con pulsos ideales; las diferencias indican ruido no gaussiano/no solo de fase, errores de pulso y variacion entre qubits)")

print("\n== C. Aritmetica de la pagina ==")
mejora = xx1[1:] / nodd1[1:] - 1
print("  mejora relativa de XX sobre sin DD en la primera tanda:", np.round(mejora * 100, 1), "% ('tipicamente mas de un 20 % mejor' solo desde el tercer punto)")
print(f"  retardo del primer punto no nulo: {20 * 17 * 4e-3:.2f} us = 20 puertas de 2 qubits (la pagina dice 'aproximadamente 100')")
print("  la tabla impresa tras la tanda de XY4 usa contrast_dd (los datos XX) con la etiqueta 'DD(XY4)': el bucle desempaqueta c2 pero imprime c1")


def pares_cx(capas):
    q = QuantumRegister(2, "q")
    c = ClassicalRegister(1, "c")
    qc = QuantumCircuit(q, c)
    qc.h(q[0])
    for _ in range(capas):
        qc.barrier()
        qc.cx(q[0], q[1])
        qc.cx(q[0], q[1])
    qc.h(q[0])
    qc.measure(q[0], c[0])
    return qc


qc5 = pares_cx(5)
print(f"  profundidad 'de dos qubits' del circuito de 5 capas con el filtro de la pagina: {qc5.depth(lambda i: len(i.qubits) > 1)}; "
      f"sin barreras: {qc5.depth(lambda i: len(i.qubits) > 1 and i.operation.name != 'barrier')}; CX = {qc5.count_ops()['cx']}; barreras = {qc5.count_ops()['barrier']} (la pagina imprime 15)")


def rtz(n, d):
    q = QuantumRegister(n, "q")
    qc = QuantumCircuit(q)
    for _ in range(d):
        qc.h(q)
        for i in range(0, n - 1, 2):
            qc.cz(q[i], q[i + 1])
        qc.x(q)
        for i in range(1, n - 1, 2):
            qc.cz(q[i], q[i + 1])
        qc.h(q)
    return qc


print("  profundidades de 2 qubits de los circuitos RTZ (n = 10, d = 3, 7, ..., 23):",
      [rtz(10, d).depth(lambda i: len(i.qubits) > 1) for d in range(3, 27, 4)], "(la pagina: [6, 14, 22, 30, 38, 46])")

print("\n== D. Twirling de Pauli ==")
PA = [I2, X, Y, Z]
CX = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=complex)  # control primero, objetivo segundo
twirls = []
for a, b in itertools.product(range(4), range(4)):
    P = np.kron(PA[a], PA[b])
    Q = CX @ P @ CX.conj().T
    twirls.append((P, Q))
ok = all(np.allclose(Q @ CX @ P, CX) for P, Q in twirls)
print(f"  los 16 twirls (P antes, Q = CX P CX^dag despues) dejan el CNOT exacto: {ok}")
es_pauli = all(any(np.allclose(Q, s * np.kron(PA[c], PA[d])) for c in range(4) for d in range(4) for s in (1, -1)) for _, Q in twirls)
print(f"  Q es siempre un producto de Pauli (hasta signo): {es_pauli}")


def aplica2(psi, U, j, n):
    out = np.tensordot(U.reshape(2, 2, 2, 2), psi, axes=([2, 3], [j, j + 1]))
    return np.moveaxis(out, [0, 1], [j, j + 1])


def error(modelo, eps):
    K = {"ZZ": np.kron(Z, Z), "ZX": np.kron(Z, X), "IX": np.kron(I2, X)}[modelo]
    return expm(-1j * eps * K)


print("  acumulacion en pares CX (|+>|0>, sobrerrotacion exp(-i eps K) tras cada CX, eps = 0.1), <X> del qubit 0:")
for modelo in ("ZX", "IX"):
    E = error(modelo, 0.1)
    fila = []
    for capas in (1, 2, 3, 5, 10):
        def valor(twirl):
            psi = np.zeros(4, dtype=complex)
            psi[0] = 1
            psi = np.kron(np.array([1, 1]) / np.sqrt(2), np.array([1, 0])).astype(complex)
            for _ in range(2 * capas):
                if twirl:
                    P, Q = twirls[rng.integers(16)]
                    psi = Q @ E @ CX @ P @ psi
                else:
                    psi = E @ CX @ psi
            Xq0 = np.kron(X, I2)
            return float((psi.conj() @ Xq0 @ psi).real)
        sin_tw = valor(False)
        con_tw = np.mean([valor(True) for _ in range(600)])
        fila.append(f"capas {capas}: {sin_tw:+.3f} / {con_tw:+.3f}")
    print(f"    modelo {modelo}: (sin twirling / con twirling) " + " | ".join(fila))

print("  GHZ de n qubits con la sobrerrotacion de la pagina (CX seguido de exp(-i eps Z Z)), fidelidad con el GHZ ideal:")
n, eps = 6, 0.15
ghz = np.zeros(2**n, dtype=complex)
ghz[0] = ghz[-1] = 1 / np.sqrt(2)


def prepara(modelo, twirl):
    psi = np.zeros((2,) * n, dtype=complex)
    psi[(0,) * n] = 1
    H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
    psi = np.moveaxis(np.tensordot(H, psi, axes=([1], [0])), 0, 0)
    E = error(modelo, eps)
    for j in range(n - 1):
        if twirl:
            P, Q = twirls[rng.integers(16)]
            U = Q @ E @ CX @ P
        else:
            U = E @ CX
        psi = aplica2(psi, U, j, n)
    return abs(ghz.conj() @ psi.reshape(-1))**2


for modelo in ("ZZ", "ZX", "IX"):
    sin_tw = prepara(modelo, False)
    con_tw = np.mean([prepara(modelo, True) for _ in range(800)])
    print(f"    error {modelo}: sin twirling {sin_tw:.4f}; con twirling (promedio de 800 muestras) {con_tw:.4f}")
print("  la pagina explica que el twirling de la sobrerrotacion ZZ introduce errores X, Y, X Z, Y X que sacan al estado del subespacio GHZ;")
print("  pero un twirling de Pauli solo cambia el signo de un error ZZ (Pauli conjugado por Pauli): el canal sigue siendo {I, ZZ}")
E = error("ZZ", 0.15)
prob = {}
for P, Q in twirls:
    K = Q @ E @ CX @ P @ CX.conj().T  # error efectivo tras quitar el CX ideal
    c = [np.trace(np.kron(PA[a], PA[b]).conj().T @ K) / 4 for a in range(4) for b in range(4)]
    for idx, v in enumerate(c):
        if abs(v) > 1e-9:
            prob.setdefault("IXYZ"[idx // 4] + "IXYZ"[idx % 4], 0)
            prob["IXYZ"[idx // 4] + "IXYZ"[idx % 4]] += abs(v)**2 / 16
print("  terminos de Pauli presentes en el error efectivo twirlado (ZZ, eps = 0.15):", {k: round(v, 4) for k, v in prob.items()})
