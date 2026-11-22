"""Paso 48: comprueba la leccion 1 (Density matrices) del curso IBM «General formulation of quantum information».
Condiciones de una matriz de densidad, estados puros, combinaciones convexas y el estado completamente mezclado,
teorema espectral y propiedad ciclica de la traza, esfera de Bloch (incluido el caso del qutrit), estados de varios
sistemas (Bell, producto, correlacionado, cq, separable, entrelazado) y traza parcial (tres formulas equivalentes)."""
import itertools
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
ket = lambda v: np.array(v, complex).reshape(-1, 1)
proj = lambda v: v @ v.conj().T
k0, k1 = ket([1, 0]), ket([0, 1]); kp, km = (k0 + k1) / np.sqrt(2), (k0 - k1) / np.sqrt(2)
kpi, kmi = (k0 + 1j * k1) / np.sqrt(2), (k0 - 1j * k1) / np.sqrt(2)
rng = np.random.default_rng(8)
def es_densidad(r, tol=1e-9): return abs(np.trace(r) - 1) < tol and np.allclose(r, r.conj().T) and np.linalg.eigvalsh(r).min() > -tol

print("=== 1. Definicion: traza 1 y semidefinida positiva ===")
for nombre, M in [("diag(1,0)", [[1, 0], [0, 0]]), ("[[1/2,1/2],[1/2,1/2]]", [[.5, .5], [.5, .5]]), ("[[3/4,i/8],[-i/8,1/4]]", [[.75, 1j / 8], [-1j / 8, .25]])]:
    print(f"  {nombre}: densidad {es_densidad(np.array(M, complex))}")
print("  PSD <=> M†M para alguna M (M cuadrada o no):", all(np.linalg.eigvalsh((lambda A: A.conj().T @ A)(rng.normal(size=(r, 3)) + 1j * rng.normal(size=(r, 3)))).min() > -1e-9 for r in (1, 2, 3, 5)))
neg = np.array([[1, -1], [-1, 1]], float); pos = np.array([[1, 2], [2, 1]], float)
print("  PSD con entradas negativas [[1,-1],[-1,1]]: autovalores", np.round(np.linalg.eigvalsh(neg), 6), "; entradas todas positivas pero no PSD [[1,2],[2,1]]:", np.round(np.linalg.eigvalsh(pos), 6))
print("  Tr(aA + bB) = a Tr A + b Tr B:", np.isclose(np.trace(2 * neg + 3 * pos), 2 * np.trace(neg) + 3 * np.trace(pos)))

print("\n=== 2. Estados puros y la tabla de la pagina ===")
for nombre, k in [("|0>", k0), ("|1>", k1), ("|+>", kp), ("|->", km), ("|+i>", kpi), ("|-i>", kmi)]:
    r = proj(k)
    print(f"  {nombre:5s}: rango {np.linalg.matrix_rank(r)}, proyector {np.allclose(r @ r, r)}, autovalores {np.round(np.linalg.eigvalsh(r), 6)}, diagonal = probabilidades {np.round(np.diag(r).real, 4)}")
v = ket([(1 + 2j) / 3, -2 / 3])
print("  |v> = (1+2i)/3 |0> - 2/3 |1>: norma", round(float(np.linalg.norm(v)), 6), "; |v><v| = (1/9)[[5, -2-4i],[-2+4i, 4]] (TeX de la pagina):", np.allclose(proj(v), np.array([[5, -2 - 4j], [-2 + 4j, 4]]) / 9))
th = rng.uniform(0, 2 * np.pi); phi_ = np.exp(1j * th) * v
print("  fase global: |phi> = e^{i th}|v> da la misma matriz de densidad:", np.allclose(proj(phi_), proj(v)))
psi_a, psi_b = ket(rng.normal(size=2) + 1j * rng.normal(size=2)), ket(rng.normal(size=2) + 1j * rng.normal(size=2))
psi_a /= np.linalg.norm(psi_a); psi_b /= np.linalg.norm(psi_b)
print("  fidelidad de la representacion: vectores distintos (sin fase) dan estadisticas distintas:",
      not np.allclose(proj(psi_a), proj(psi_b)), "y", [round(float(np.trace(proj(psi_a) @ P).real - np.trace(proj(psi_b) @ P).real), 4) for P in (X, Y, Z)])

print("\n=== 3. Combinaciones convexas y el estado completamente mezclado ===")
rho = 0.5 * proj(k0) + 0.5 * proj(kp)
print("  1/2|0><0| + 1/2|+><+| =", np.round(rho.real, 4).tolist(), "= [[3/4,1/4],[1/4,1/4]]:", np.allclose(rho, np.array([[.75, .25], [.25, .25]])))
print("  promediar vectores: (|0>+|+>)/2 tiene norma", round(float(np.linalg.norm((k0 + kp) / 2)), 4), "!= 1; (psi + (-psi))/2 = 0:", np.allclose((v + (-v)) / 2, 0))
w, V = np.linalg.eigh(rho)
print("  autovalores:", np.round(w, 6), " frente a sin^2(pi/8), cos^2(pi/8) =", round(np.sin(np.pi / 8) ** 2, 6), round(np.cos(np.pi / 8) ** 2, 6), "= (2±sqrt2)/4:", np.allclose(w, [(2 - np.sqrt(2)) / 4, (2 + np.sqrt(2)) / 4]))
psi8 = ket([np.cos(np.pi / 8), np.sin(np.pi / 8)]); psi58 = ket([np.cos(5 * np.pi / 8), np.sin(5 * np.pi / 8)])
print("  descomposicion espectral con |psi_{pi/8}> y |psi_{5pi/8}>:", np.allclose(np.cos(np.pi / 8) ** 2 * proj(psi8) + np.sin(np.pi / 8) ** 2 * proj(psi58), rho))
v58 = ket([-np.sqrt(2 - np.sqrt(2)) / 2, np.sqrt(2 + np.sqrt(2)) / 2])
print("  forma explicita de |psi_{5pi/8}> (-sqrt(2-sqrt2)/2, sqrt(2+sqrt2)/2):", np.allclose(proj(v58), proj(psi58)))
I_m = 0.5 * proj(k0) + 0.5 * proj(k1)
print("  I/2 a partir de {0,1}, {+,-}, {+i,-i}:", np.allclose(I_m, I2 / 2), np.allclose(0.5 * proj(kp) + 0.5 * proj(km), I2 / 2), np.allclose(0.5 * proj(kpi) + 0.5 * proj(kmi), I2 / 2))
ok = True
for _ in range(20):
    A = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)); Q, _ = np.linalg.qr(A)          # base ortonormal aleatoria
    ok &= np.allclose(0.5 * proj(Q[:, [0]]) + 0.5 * proj(Q[:, [1]]), I2 / 2)
    U = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))[0]
    ok &= np.isclose(0.5 * np.linalg.norm(U[:, [0]]) ** 2 + 0.5 * np.linalg.norm(U[:, [1]]) ** 2, 1)
    p0 = 0.5 * abs((k0.conj().T @ U @ k0)[0, 0]) ** 2 + 0.5 * abs((k0.conj().T @ U @ k1)[0, 0]) ** 2
    ok &= np.isclose(p0, 0.5)
print("  cualquier base ortonormal da I/2 y, tras cualquier U, P(0) = 1/2 (20 casos):", ok)
print("  probabilistico: p=(0.3,0.7) -> diag(0.3,0.7); un diagonal es un estado probabilistico:", np.allclose(0.3 * proj(k0) + 0.7 * proj(k1), np.diag([.3, .7])))

print("\n=== 4. Teorema espectral y propiedad ciclica de la traza ===")
M = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)); R = M @ M.conj().T; R /= np.trace(R).real
w, V = np.linalg.eigh(R)
print("  densidad aleatoria 4x4: autovalores >= 0 y suman 1:", w.min() > 0, round(float(w.sum()), 8), "; R = sum_k lambda_k |psi_k><psi_k| con psi ortonormales:",
      np.allclose(sum(w[k] * proj(V[:, [k]]) for k in range(4)), R))
A = rng.normal(size=(3, 5)) + 1j * rng.normal(size=(3, 5)); Bm = rng.normal(size=(5, 3)) + 1j * rng.normal(size=(5, 3))
print("  Tr(AB) = Tr(BA) con A 3x5, B 5x3:", np.isclose(np.trace(A @ Bm), np.trace(Bm @ A)))
phi = ket(rng.normal(size=4) + 1j * rng.normal(size=4)); print("  Tr(|phi><phi|) = <phi|phi>:", np.isclose(np.trace(proj(phi)), (phi.conj().T @ phi)[0, 0]))
print("  una densidad de 100 estados puros uniformes tambien se escribe con 2 (qubit):", end=" ")
estados = [ket(rng.normal(size=2) + 1j * rng.normal(size=2)) for _ in range(100)]; estados = [e / np.linalg.norm(e) for e in estados]
rr = sum(proj(e) for e in estados) / 100; ww, VV = np.linalg.eigh(rr); print(np.allclose(ww[0] * proj(VV[:, [0]]) + ww[1] * proj(VV[:, [1]]), rr), "autovalores", np.round(ww, 4))

print("\n=== 5. Esfera de Bloch ===")
ok = True
for _ in range(50):
    th_, ph_ = rng.uniform(0, np.pi), rng.uniform(0, 2 * np.pi)
    psi = ket([np.cos(th_ / 2), np.exp(1j * ph_) * np.sin(th_ / 2)])
    r = (I2 + np.sin(th_) * np.cos(ph_) * X + np.sin(th_) * np.sin(ph_) * Y + np.cos(th_) * Z) / 2
    ok &= np.allclose(proj(psi), r)
print("  |psi><psi| = (I + sin th cos ph X + sin th sin ph Y + cos th Z)/2 (50 casos):", ok)
bl = lambda r: np.array([np.trace(r @ P).real for P in (X, Y, Z)])
print("  vectores de Bloch de los seis estados:", {n: np.round(bl(proj(k)), 3).tolist() for n, k in [("0", k0), ("1", k1), ("+", kp), ("-", km), ("+i", kpi), ("-i", kmi)]})
ok = all(np.allclose(proj(ket([np.cos(a), np.sin(a)])), (I2 + np.sin(2 * a) * X + np.cos(2 * a) * Z) / 2) for a in rng.uniform(0, np.pi, 20))
print("  |alpha> = cos a|0> + sin a|1> -> (I + sin 2a X + cos 2a Z)/2:", ok)
print("  mezcla de antipodas = centro:", np.allclose(bl(0.5 * proj(kp) + 0.5 * proj(km)), 0), "; 1/2|0><0| + 1/2|+><+| -> Bloch", np.round(bl(rho), 4), "dentro de la bola (longitud", round(float(np.linalg.norm(bl(rho))), 4), "= 1/sqrt2)")
ok = True
for _ in range(200):
    r = rng.normal(size=3); r *= rng.uniform(0, 1.6) / np.linalg.norm(r)
    rho_r = (I2 + r[0] * X + r[1] * Y + r[2] * Z) / 2
    ok &= (np.linalg.eigvalsh(rho_r).min() >= -1e-12) == (np.linalg.norm(r) <= 1 + 1e-12)
print("  qubit: (I + r.sigma)/2 es densidad <=> |r| <= 1 (200 casos):", ok)
# qutrit: matrices de Gell-Mann; vectores unitarios que no dan densidad
gm = []
for j in range(3):
    for k in range(j + 1, 3):
        a_ = np.zeros((3, 3), complex); a_[j, k] = a_[k, j] = 1; gm.append(a_)
        b_ = np.zeros((3, 3), complex); b_[j, k] = -1j; b_[k, j] = 1j; gm.append(b_)
gm.append(np.diag([1, -1, 0]).astype(complex)); gm.append(np.diag([1, 1, -2]).astype(complex) / np.sqrt(3))
valido = 0
for _ in range(2000):
    r = rng.normal(size=8); r /= np.linalg.norm(r)
    rho3 = (np.eye(3) + np.sqrt(3) * sum(ri * g for ri, g in zip(r, gm))) / 3
    valido += np.linalg.eigvalsh(rho3).min() >= -1e-12
print(f"  qutrit: de 2000 vectores unitarios de R^8 solo {valido} dan una matriz de densidad (si fuera una bola, todos): no es una esfera")

print("\n=== 6. Varios sistemas ===")
def kron(*a):
    out = np.eye(1, dtype=complex)
    for x in a: out = np.kron(out, x)
    return out
b = {"phi+": (np.kron(k0, k0) + np.kron(k1, k1)) / np.sqrt(2), "phi-": (np.kron(k0, k0) - np.kron(k1, k1)) / np.sqrt(2),
     "psi+": (np.kron(k0, k1) + np.kron(k1, k0)) / np.sqrt(2), "psi-": (np.kron(k0, k1) - np.kron(k1, k0)) / np.sqrt(2)}
def ptr(r, dims, tra):
    n = len(dims); r = r.reshape(dims + dims)
    for i, s in enumerate(sorted(tra, reverse=True)):
        n_ = len(dims) - i; r = np.trace(r, axis1=s, axis2=s + n_)
    k = int(np.prod([d for i, d in enumerate(dims) if i not in tra])); return r.reshape(k, k)
for n_, v_ in b.items():
    r = proj(v_)
    print(f"  Bell {n_}: densidad {es_densidad(r)}, pura (rango {np.linalg.matrix_rank(r)}), reducido A = I/2: {np.allclose(ptr(r, [2, 2], [1]), I2 / 2)}, reducido B = I/2: {np.allclose(ptr(r, [2, 2], [0]), I2 / 2)}")
print("  Bell phi+ = (1/2)[[1,0,0,1],[0,0,0,0],[0,0,0,0],[1,0,0,1]]:", np.allclose(proj(b["phi+"]), 0.5 * np.array([[1, 0, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [1, 0, 0, 1]])))
Ar = proj(ket([1, 0])) ; Br = proj(kp)
print("  producto: Tr_B(rho_A (x) sigma_B) = rho_A y Tr_A = sigma_B:", np.allclose(ptr(np.kron(Ar, Br), [2, 2], [1]), Ar), np.allclose(ptr(np.kron(Ar, Br), [2, 2], [0]), Br))
def pt_trans(r, d=(2, 2)):                              # transposicion parcial sobre el segundo sistema
    return r.reshape(d + d).transpose(0, 3, 2, 1).reshape(d[0] * d[1], -1)
bit = 0.5 * np.kron(proj(k0), proj(k0)) + 0.5 * np.kron(proj(k1), proj(k1))
sep = 0.5 * np.kron(proj(k0), proj(k0)) + 0.5 * np.kron(proj(k1), proj(kp))
cq = 0.5 * np.kron(proj(k0), proj(k0)) + 0.5 * np.kron(proj(k1), proj(kp))
print("  bit compartido: densidad", es_densidad(bit), "; separable (PPT, autovalor minimo de la transpuesta parcial):", round(float(np.linalg.eigvalsh(pt_trans(bit)).min()), 4),
      "; separable general:", round(float(np.linalg.eigvalsh(pt_trans(sep)).min()), 4), "; Bell phi+:", round(float(np.linalg.eigvalsh(pt_trans(proj(b["phi+"]))).min()), 4), "(< 0 => entrelazado)")
print("  el estado de la pagina rho = 1/2|0><0|(x)|0><0| + 1/2|1><1|(x)|+><+|: reducido A =", np.round(ptr(sep, [2, 2], [1]).real, 4).tolist(), "(I/2); reducido B =", np.round(ptr(sep, [2, 2], [0]).real, 4).tolist(), "(= [[3/4,1/4],[1/4,1/4]])")
print("  matriz 4x4 de la pagina [[1/2,0,0,0],[0,0,0,0],[0,0,1/4,1/4],[0,0,1/4,1/4]] en orden |00>,|01>,|10>,|11> (tensor |1><1|(x)|+><+|):", np.allclose(sep, np.array([[.5, 0, 0, 0], [0, 0, 0, 0], [0, 0, .25, .25], [0, 0, .25, .25]])))
# tres formulas de la traza parcial para un estado aleatorio de 2 qubits
Mm = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)); R2 = Mm @ Mm.conj().T; R2 /= np.trace(R2).real
rA_formula = sum(np.kron(I2, np.eye(2)[[b_], :]) @ R2 @ np.kron(I2, np.eye(2)[:, [b_]]) for b_ in range(2))
blocks = [[R2[2 * i:2 * i + 2, 2 * j:2 * j + 2] for j in range(2)] for i in range(2)]
rA_bloques = np.array([[np.trace(blocks[i][j]) for j in range(2)] for i in range(2)])
rB_bloques = blocks[0][0] + blocks[1][1]
print("  Tr_B por sum (I (x) <b|) rho (I (x) |b>), por trazas de bloques y por reshape coinciden:", np.allclose(rA_formula, rA_bloques) and np.allclose(rA_bloques, ptr(R2, [2, 2], [1])),
      "; Tr_A = suma de bloques diagonales:", np.allclose(rB_bloques, ptr(R2, [2, 2], [0])))
Mi, Ni = rng.normal(size=(2, 2)) + 0j, rng.normal(size=(2, 2)) + 0j
print("  Tr_A(M (x) N) = Tr(M) N y Tr_B(M (x) N) = Tr(N) M:", np.allclose(ptr(np.kron(Mi, Ni), [2, 2], [0]), np.trace(Mi) * Ni), np.allclose(ptr(np.kron(Mi, Ni), [2, 2], [1]), np.trace(Ni) * Mi))
# estado puro: rho_A = sum_b |phi_b><phi_b| con phi_b = (I (x) <b|)|psi>
psi2 = ket(rng.normal(size=6) + 1j * rng.normal(size=6)); psi2 /= np.linalg.norm(psi2)                 # A de dimension 2, B de dimension 3
phis = [np.kron(np.eye(2), np.eye(3)[[b_], :]) @ psi2 for b_ in range(3)]
print("  psi en A(2) x B(3): rho_A = sum_b |phi_b><phi_b|:", np.allclose(sum(proj(p_) for p_ in phis), ptr(proj(psi2), [2, 3], [1])), "; Tr rho_A = 1:", np.isclose(np.trace(ptr(proj(psi2), [2, 3], [1])), 1))
# no senalizacion: cualquier operacion local de B (unitaria o medida) no cambia rho_A
r = proj(psi2)
U3 = np.linalg.qr(rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3)))[0]; UB = np.kron(np.eye(2), U3)
print("  no senalizacion: rho_A no cambia con una unitaria local de B ni con una medida de B sin mirar el resultado:",
      np.allclose(ptr(UB @ r @ UB.conj().T, [2, 3], [1]), ptr(r, [2, 3], [1])),
      np.allclose(sum(np.kron(np.eye(2), proj(np.eye(3)[:, [b_]])) @ r @ np.kron(np.eye(2), proj(np.eye(3)[:, [b_]])) for b_ in range(3)).reshape(6, 6).trace(), 1) and
      np.allclose(ptr(sum(np.kron(np.eye(2), proj(np.eye(3)[:, [b_]])) @ r @ np.kron(np.eye(2), proj(np.eye(3)[:, [b_]])) for b_ in range(3)), [2, 3], [1]), ptr(r, [2, 3], [1])))
print("  clasico-cuantico: sum_k p_k |k><k| (x) rho_k es densidad y su reducido sobre el segundo sistema es sum_k p_k rho_k:",
      np.allclose(ptr(0.3 * np.kron(proj(k0), proj(kp)) + 0.7 * np.kron(proj(k1), proj(kmi)), [2, 2], [0]), 0.3 * proj(kp) + 0.7 * proj(kmi)))
