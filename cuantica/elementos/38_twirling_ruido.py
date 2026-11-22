"""Paso 38 - Comprueba la parte comprobable de la leccion 1 (Introduction) del curso IBM Quantum Learning
"Tools for quantum advantage": la afirmacion sobre el twirling de Pauli ("remodela el ruido para que se comporte como
un proceso estocastico de Pauli; frena la acumulacion de errores coherentes").

La pagina es conceptual (sin codigo): las demas afirmaciones (continuo supresion-mitigacion-correccion, definicion de
ventaja cuantica) no son comprobables por simulacion. Aqui, con un qubit y NumPy:
 A. Un error coherente (sobrerotacion Rx(eps)) tiene matriz chi con terminos fuera de la diagonal; tras el twirling
    de Pauli la matriz chi queda diagonal (canal de Pauli) con la misma fidelidad de proceso.
 B. Acumulacion: n repeticiones de la sobrerotacion dan infidelidad sin(n eps/2)^2 ~ n^2 (coherente);
    con twirling entre repeticiones crece ~ n (estocastico).
 C. Un canal no unitario general (amortiguamiento de amplitud) tambien queda en forma de Pauli tras el twirling.
"""
import numpy as np

np.set_printoptions(precision=4, suppress=True, linewidth=110)
I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
PAULIS = [I, X, Y, Z]


def chi_desde_kraus(kraus):
    """Matriz chi en la base de Pauli: E(rho) = sum chi_ab P_a rho P_b."""
    chi = np.zeros((4, 4), dtype=complex)
    for K in kraus:
        c = np.array([np.trace(P.conj().T @ K) / 2 for P in PAULIS])
        chi += np.outer(c, c.conj())
    return chi


def canal(kraus, rho):
    return sum(K @ rho @ K.conj().T for K in kraus)


def twirl(kraus):
    """Twirling de Pauli: E_T(rho) = 1/4 sum_P P E(P rho P) P  (kraus: P K P)."""
    return [P @ K @ P / 2 for P in PAULIS for K in kraus]


def rx(t):
    return np.cos(t / 2) * I - 1j * np.sin(t / 2) * X


print("== A. Error coherente Rx(eps): chi antes y despues del twirling ==")
eps = 0.2
ch = chi_desde_kraus([rx(eps)])
ct = chi_desde_kraus(twirl([rx(eps)]))
print("  chi coherente (|.|):\n", np.abs(ch))
print("  fuera de la diagonal (max) antes:", np.abs(ch - np.diag(np.diag(ch))).max().round(4),
      "| despues del twirling:", np.abs(ct - np.diag(np.diag(ct))).max().round(12))
print("  diagonal tras el twirling:", np.real(np.diag(ct)), "| cos^2(eps/2) =", round(np.cos(eps / 2)**2, 4),
      "| sin^2(eps/2) =", round(np.sin(eps / 2)**2, 4))
print("  fidelidad de proceso (chi_00) antes y despues:", ch[0, 0].real.round(6), ct[0, 0].real.round(6))

print("\n== B. Acumulacion de errores (n repeticiones, error por puerta eps = 0.1) ==")
eps = 0.1
print("   n | infidelidad coherente | sin^2(n eps/2) | con twirling (cada capa) | n sin^2(eps/2)")
Pa = np.sin(eps / 2)**2
for n in (1, 2, 5, 10, 20, 50):
    # coherente: U^n
    Un = np.linalg.matrix_power(rx(eps), n)
    f_coh = 1 - abs(np.trace(Un) / 2)**2
    # con twirling: canal de Pauli con p = sin^2(eps/2) por capa -> componer
    p = np.array([1 - Pa, Pa, 0, 0])  # probabilidades I, X, Y, Z
    tot = np.array([1.0, 0, 0, 0])
    for _ in range(n):
        nuevo = np.zeros(4)
        # producto de grupo de Pauli (modulo fases): indices 0=I,1=X,2=Y,3=Z, XOR en el codigo (00,01,11,10)
        cod = [0, 1, 3, 2]
        inv = {c: i for i, c in enumerate(cod)}
        for a in range(4):
            for b in range(4):
                nuevo[inv[cod[a] ^ cod[b]]] += tot[a] * p[b]
        tot = nuevo
    f_tw = 1 - tot[0]
    print(f"  {n:3d} | {f_coh:.6f}            | {np.sin(n * eps / 2)**2:.6f}      | {f_tw:.6f}                 | {n * Pa:.6f}")

print("\n== C. Canal no unitario: amortiguamiento de amplitud con gamma = 0.2 ==")
g = 0.2
K0 = np.array([[1, 0], [0, np.sqrt(1 - g)]], dtype=complex)
K1 = np.array([[0, np.sqrt(g)], [0, 0]], dtype=complex)
ch = chi_desde_kraus([K0, K1])
ct = chi_desde_kraus(twirl([K0, K1]))
print("  fuera de la diagonal antes (max):", np.abs(ch - np.diag(np.diag(ch))).max().round(4),
      "| despues:", np.abs(ct - np.diag(np.diag(ct))).max().round(12))
print("  probabilidades de Pauli tras el twirling (I, X, Y, Z):", np.real(np.diag(ct)), "| suma =", np.real(np.trace(ct)).round(6))
# el twirling conserva la fidelidad de proceso: chi_00 igual
print("  chi_00 antes y despues:", ch[0, 0].real.round(6), ct[0, 0].real.round(6))
# un canal de Pauli no puede reproducir el efecto sobre |0>: el twirl pierde el sesgo hacia |0>
rho1 = np.array([[0, 0], [0, 1]], dtype=complex)
sal_orig = canal([K0, K1], rho1)
sal_tw = canal(twirl([K0, K1]), rho1)
print("  P(|1>) tras el canal original sobre |1>:", sal_orig[1, 1].real.round(4), "| tras el canal con twirling:", sal_tw[1, 1].real.round(4))
