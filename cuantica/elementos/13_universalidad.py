"""Paso 13: universalidad aproximada de {H, T, CNOT} (Boykin et al. 1999; Dawson y Nielsen 2005).

Se verifica numericamente:
  1. Boykin: W = T^-1 H T H es una rotacion de SU(2) con cos(lambda*pi) = cos^2(pi/8) y lambda irracional
     (e^{i 2 pi lambda} no es raiz de la unidad: raiz de x^4 + x^3 + x^2/4 + x + 1).
  2. {H, S} (Clifford de 1 qubit) genera un grupo FINITO (24 elementos salvo fase): no es universal; con T se vuelve denso.
  3. Aproximacion de unitarias arbitrarias por palabras en {H, T, T^-1}: el mejor error baja al crecer la longitud
     (Solovay-Kitaev: longitud O(log^c(1/eps))). Se ve la tendencia, no se prueba la cota.
  4. Con CNOT: se crea entrelazamiento (Bell) que ningun producto de puertas de 1 qubit crea; la universalidad de CNOT + SU(2) no se prueba.
NO se prueba: densidad (teorema), constante c ~ 3.97 del algoritmo SK, ni eficiencia de CNOT + 1 qubit (Barenco et al., citado por Boykin).
Metrica: d(U,V) = sqrt(1 - |tr(U^dag V)| / dim), invariante a fase global; para SU(2) ~ norma de operador salvo constantes.
"""
import numpy as np

H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
T = np.diag([1, np.exp(1j * np.pi / 4)])
Td = T.conj().T
S = np.diag([1, 1j])


def su2(U):
    return U / np.sqrt(np.linalg.det(U))


def dist(U, V):
    d = U.shape[0]
    return np.sqrt(max(0.0, 1 - abs(np.trace(U.conj().T @ V)) / d))


def clave(U):
    flat = U.reshape(-1)
    k = np.argmax(np.abs(flat) > 1e-6)
    U = U * (abs(flat[k]) / flat[k])
    return tuple(np.round(U.reshape(-1), 7).view(float).tolist())


# ---------------------------------------------------------------- 1. rotacion irracional
print("== 1. W = T^-1 H T H (Boykin, Ec. 5) ==")
W = su2(Td @ H @ T @ H)
cos_ang = np.trace(W).real / 2                                    # cos(angulo de giro/2)
lam = np.arccos(abs(cos_ang)) / np.pi
print(f"  cos(lambda*pi) = {abs(cos_ang):.6f} vs cos^2(pi/8) = {np.cos(np.pi / 8) ** 2:.6f}  -> lambda = {lam:.6f}")
z = np.exp(2j * np.pi * lam)
poly = z ** 4 + z ** 3 + z ** 2 / 4 + z + 1
print(f"  e^(i 2 pi lambda) es raiz de x^4 + x^3 + x^2/4 + x + 1 : |p(z)| = {abs(poly):.2e}")
print("  lambda*q mod 1 para q=1..12 (sin repeticion exacta si es irracional):",
      np.round([(lam * q) % 1 for q in range(1, 13)], 4))
# potencias de W: orden infinito -> ningun W^k = identidad (salvo signo/fase)
ordenes = [k for k in range(1, 20001) if dist(np.linalg.matrix_power(W, k), np.eye(2)) < 1e-6]
print("  k <= 20000 con W^k = identidad (salvo fase):", ordenes if ordenes else "ninguno")

# ---------------------------------------------------------------- 2. Clifford finito
print("\n== 2. {H, S}: grupo finito; {H, T}: crece sin cierre ==")


def cierre(gens, limite):
    vistos = {clave(np.eye(2, dtype=complex)): np.eye(2, dtype=complex)}
    frontera = [np.eye(2, dtype=complex)]
    while frontera and len(vistos) < limite:
        nueva = []
        for U in frontera:
            for g in gens:
                V = g @ U
                k = clave(V)
                if k not in vistos:
                    vistos[k] = V
                    nueva.append(V)
        frontera = nueva
    return vistos, not frontera


cl, cerrado = cierre([H, S], 10000)
print(f"  {{H, S}}: {len(cl)} elementos salvo fase global; cerrado: {cerrado} (el grupo de Clifford de 1 qubit tiene 24)")
cT, cerrado = cierre([H, T, Td], 3000)
print(f"  {{H, T, T^-1}}: alcanzados {len(cT)} elementos con tope 3000; cerrado: {cerrado}")

# ---------------------------------------------------------------- 3. aproximacion
print("\n== 3. Aproximacion de rotaciones arbitrarias por palabras en {H, T, T^-1} ==")
# BFS por longitud, guardando mejor error para varios objetivos
rng = np.random.default_rng(3)
objetivos = []
for _ in range(5):
    v = rng.normal(size=3)
    v /= np.linalg.norm(v)
    ang = rng.uniform(0, 2 * np.pi)
    U = np.cos(ang / 2) * np.eye(2) - 1j * np.sin(ang / 2) * (v[0] * np.array([[0, 1], [1, 0]]) + v[1] * np.array([[0, -1j], [1j, 0]]) + v[2] * np.diag([1, -1]))
    objetivos.append(U)
vistos = {clave(np.eye(2, dtype=complex)): np.eye(2, dtype=complex)}
frontera = [np.eye(2, dtype=complex)]
mejor = [dist(U, np.eye(2, dtype=complex)) for U in objetivos]
LMAX = 24
print("  longitud  elementos  mejor error (media de 5 objetivos)")
for L in range(1, LMAX + 1):
    nueva = []
    for U in frontera:
        for g in (H, T, Td):
            V = g @ U
            k = clave(V)
            if k not in vistos:
                vistos[k] = V
                nueva.append(V)
    frontera = nueva
    if not nueva or len(vistos) > 600000:
        print(f"  (parado en L={L}: {len(vistos)} elementos)")
        break
    M = np.array(list(vistos.values()))
    for i, U in enumerate(objetivos):
        tr = np.abs(np.einsum("ij,nij->n", U.conj(), M))
        mejor[i] = min(mejor[i], float(np.sqrt(max(0.0, 1 - tr.max() / 2))))
    if L % 4 == 0 or L == LMAX:
        print(f"  {L:>5}  {len(vistos):>9}  {np.mean(mejor):.4f}")
print("  (el error baja al crecer la longitud: consistente con la densidad; la tasa log^c(1/eps) es el teorema de Solovay-Kitaev)")

# ---------------------------------------------------------------- 4. con CNOT
print("\n== 4. Dos qubits: que aporta CNOT ==")
I2 = np.eye(2)
CNOT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=complex)
bell = CNOT @ np.kron(H, I2) @ np.array([1, 0, 0, 0], dtype=complex)
print("  CNOT·(H x I)|00> = Bell:", np.allclose(bell, [1 / np.sqrt(2), 0, 0, 1 / np.sqrt(2)]))
# un producto de puertas de 1 qubit nunca entrelaza: su 'concurrencia' (2|ad-bc|) es 0 para |00> -> producto
rng = np.random.default_rng(5)
mx = 0.0
for _ in range(2000):
    U = np.kron(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)), rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
    v = U @ np.array([1, 0, 0, 0], dtype=complex)
    v /= np.linalg.norm(v)
    mx = max(mx, 2 * abs(v[0] * v[3] - v[1] * v[2]))
print(f"  concurrencia maxima con puertas de 1 qubit (2000 al azar): {mx:.1e}  (con CNOT: 1)")
print("(que CNOT + SU(2) arbitrario sea universal lo cita Boykin de Barenco et al.; aqui no se prueba, ni se mide la tasa de aproximacion en 2 qubits)")
