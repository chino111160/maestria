"""Biblioteca: QUBO de coordinacion semaforica para una red GENERAL.

Generaliza 07_qubo_semaforico.py (malla fija 2x4, 2 planes) a cualquier grafo:
N intersecciones, K_i planes por interseccion, aristas 'corredor' y 'conflicto'.
La usan 54_qubo_red_general.py (verificacion) y 55_qubo_frustracion_escalado.py
(experimento). Datos SINTETICOS: no usa la topologia ni los flujos de Cuenca.

Modelo (planes p_i en {0..K_i-1}):
  C(p) = sum_i d[i][p_i] + sum_{(i,j) en E} M_ij[p_i, p_j]
  corredor : M[k,l] = w * (k != l)            (planes descoordinados rompen la onda verde)
  conflicto: M[k,l] = w * s_i[k] * s_j[l]      (s = carga que el plan manda al enlace comun)
Con K_i = 2 y s = [0, 1] se recupera exactamente el juguete del paso 7.

Codificaciones a QUBO  C(x) = c0 + sum_v h_v x_v + sum_{u<v} Q_uv x_u x_v :
  'binaria' (todos K_i = 2): una variable por interseccion (x_i = plan).
  'onehot'  (general): x_ik = 1 si i usa el plan k, mas la penalizacion A (1 - sum_k x_ik)^2.

Resolvedores, todos sobre la misma funcion de costo:
  exacto (fuerza bruta sobre 2^n), corte minimo (solo binaria y sin frustracion),
  ILP exacto (scipy.milp), busqueda local y recocido (espacio de planes),
  QAOA (vector de estado propio; el costo es diagonal, verificado contra PennyLane en 54).
"""
import time
from collections import deque

import networkx as nx
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp, minimize


# --------------------------------------------------------------------------- red
class Red:
    def __init__(self, d, aristas, s=None):
        """d[i] = retrasos locales de i por plan; aristas = [(i, j, tipo, w)].

        tipo 'matriz': w es directamente la matriz K_i x K_j de costos de interaccion
        (la usa el paso 57, donde cada extremo tiene su propio eje de la calle que los une)."""
        self.d = [np.asarray(x, float) for x in d]
        self.N = len(self.d)
        self.K = [len(x) for x in self.d]
        self.s = [np.asarray(x, float) for x in s] if s is not None else \
            [np.linspace(0.0, 1.0, k) for k in self.K]
        self.aristas = [(int(i), int(j), t, np.asarray(w, float) if t == "matriz" else float(w))
                        for i, j, t, w in aristas]
        assert all(t in ("corredor", "conflicto", "matriz") for _, _, t, _ in self.aristas)
        assert all((x >= 0).all() for x in self.d) and all(np.all(np.asarray(w) >= 0) for *_, w in self.aristas)
        self.M = [self._matriz(a) for a in self.aristas]
        self.vecinos = [[] for _ in range(self.N)]       # (indice de arista, otro extremo, soy_i)
        for e, (i, j, _, _) in enumerate(self.aristas):
            self.vecinos[i].append((e, j, True))
            self.vecinos[j].append((e, i, False))

    def _matriz(self, a):
        i, j, t, w = a
        if t == "matriz":
            assert w.shape == (self.K[i], self.K[j])
            return w
        if t == "corredor":
            Ki, Kj = self.K[i], self.K[j]
            return w * (np.arange(Ki)[:, None] != np.arange(Kj)[None, :]).astype(float)
        return w * np.outer(self.s[i], self.s[j])

    def costo(self, planes):
        c = sum(self.d[i][planes[i]] for i in range(self.N))
        return c + sum(M[planes[i], planes[j]] for (i, j, _, _), M in zip(self.aristas, self.M))

    def costo_nodo(self, planes, i, k):
        """Parte del costo que depende de que la interseccion i use el plan k."""
        c = self.d[i][k]
        for e, j, soy_i in self.vecinos[i]:
            c += self.M[e][k, planes[j]] if soy_i else self.M[e][planes[j], k]
        return c


def red_malla(filas, cols, rng, diagonales=0.0, dmin=2, dmax=10, wmin=2, wmax=7):
    """Malla filas x cols de 2 planes: filas = corredores (onda verde), columnas = conflictos.

    Con prob. `diagonales` se agrega en cada celda un corredor diagonal (r,c)-(r+1,c+1),
    como una avenida que cruza la malla: crea triangulos frustrados (2 corredores + 1 conflicto).
    """
    idx = lambda r, c: r * cols + c
    N = filas * cols
    d = [rng.integers(dmin, dmax, 2) for _ in range(N)]
    aristas = []
    for r in range(filas):
        for c in range(cols):
            if c + 1 < cols:
                aristas.append((idx(r, c), idx(r, c + 1), "corredor", int(rng.integers(wmin, wmax))))
            if r + 1 < filas:
                aristas.append((idx(r, c), idx(r + 1, c), "conflicto", int(rng.integers(wmin, wmax))))
            if r + 1 < filas and c + 1 < cols and rng.random() < diagonales:
                aristas.append((idx(r, c), idx(r + 1, c + 1), "corredor", int(rng.integers(wmin, wmax))))
    return Red(d, aristas)


# --------------------------------------------------------------------------- QUBO
class Qubo:
    def __init__(self, n, variables, binaria, A=0.0):
        self.n, self.variables, self.binaria, self.A = n, variables, binaria, A
        self.c0, self.h, self.Q = 0.0, np.zeros(n), np.zeros((n, n))   # Q triangular superior

    def suma(self, u, v, q):
        if u == v:
            self.h[u] += q
        else:
            a, b = min(u, v), max(u, v)
            self.Q[a, b] += q

    def energia(self, x):
        x = np.asarray(x, float)
        return self.c0 + self.h @ x + x @ self.Q @ x

    def a_ising(self):
        """x = (1 - z)/2  ->  C = const + sum hz_v z_v + sum J_uv z_u z_v."""
        Qs = self.Q + self.Q.T
        J = self.Q / 4.0
        hz = -self.h / 2.0 - Qs.sum(1) / 4.0
        const = self.c0 + self.h.sum() / 2.0 + self.Q.sum() / 4.0
        return const, hz, J


def a_qubo(red, codificacion="auto", A=None):
    binaria = all(k == 2 for k in red.K) and codificacion in ("auto", "binaria")
    if binaria:
        q = Qubo(red.N, [(i, None) for i in range(red.N)], True)
        for i in range(red.N):                          # d0 (1-x) + d1 x
            q.c0 += red.d[i][0]
            q.h[i] += red.d[i][1] - red.d[i][0]
        for (i, j, _, _), M in zip(red.aristas, red.M):
            q.c0 += M[0, 0]                             # M00 + (M10-M00)xi + (M01-M00)xj + (...)xi xj
            q.h[i] += M[1, 0] - M[0, 0]
            q.h[j] += M[0, 1] - M[0, 0]
            q.suma(i, j, M[0, 0] - M[0, 1] - M[1, 0] + M[1, 1])
        return q
    var = [(i, k) for i in range(red.N) for k in range(red.K[i])]
    pos = {ik: v for v, ik in enumerate(var)}
    if A is None:   # quitar todos los planes de i ahorra a lo sumo max d_i + sum max M; A debe superarlo
        A = 1.0 + max(red.d[i].max() + sum(red.M[e].max() for e, _, _ in red.vecinos[i])
                      for i in range(red.N))
    q = Qubo(len(var), var, False, A)
    for i in range(red.N):
        for k in range(red.K[i]):
            q.h[pos[(i, k)]] += red.d[i][k] - A        # A(1 - sum x)^2 = A - A sum x + 2A sum_{k<l} x_k x_l
            for l in range(k + 1, red.K[i]):
                q.suma(pos[(i, k)], pos[(i, l)], 2 * A)
        q.c0 += A
    for (i, j, _, _), M in zip(red.aristas, red.M):
        for k in range(red.K[i]):
            for l in range(red.K[j]):
                if M[k, l]:
                    q.suma(pos[(i, k)], pos[(j, l)], M[k, l])
    return q


def decodificar(q, red, x):
    """Bits -> planes (None si la asignacion one-hot no es valida)."""
    if q.binaria:
        return [int(b) for b in x]
    planes = [[] for _ in range(red.N)]
    for b, (i, k) in zip(x, q.variables):
        if b:
            planes[i].append(k)
    return [p[0] for p in planes] if all(len(p) == 1 for p in planes) else None


def bits(z, n):                       # convencion PennyLane: variable 0 = bit mas significativo
    return [(z >> (n - 1 - v)) & 1 for v in range(n)]


def energias(q):
    """Vector de las 2^n energias, O(n 2^n): cada variable nueva se agrega como bit menos significativo."""
    E = np.array([q.c0])
    for v in range(q.n):
        idx = np.arange(E.size)
        lin = np.full(E.size, q.h[v])
        for u in range(v):
            if q.Q[u, v]:
                lin += q.Q[u, v] * ((idx >> (v - 1 - u)) & 1)
        E = np.stack([E, E + lin], axis=-1).reshape(-1)
    return E


# --------------------------------------------------------------------------- resolvedores clasicos
def exacto(q):
    E = energias(q)
    opt = E.min()
    return opt, np.flatnonzero(np.isclose(E, opt)), E


def frustracion(q):
    """None si existe un cambio de variables que deja todos los Q_uv <= 0 (problema submodular);
    si no, devuelve el ciclo impar que lo impide. Solo para codificacion binaria."""
    n = q.n
    ady = [[] for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if q.Q[u, v]:
                distinto = q.Q[u, v] > 0             # Q>0 exige invertir solo uno de los dos
                ady[u].append((v, distinto)); ady[v].append((u, distinto))
    f = [None] * n
    for r in range(n):
        if f[r] is not None:
            continue
        f[r] = 0
        cola = deque([r])
        while cola:
            u = cola.popleft()
            for v, distinto in ady[u]:
                esperado = f[u] ^ distinto
                if f[v] is None:
                    f[v] = esperado; cola.append(v)
                elif f[v] != esperado:
                    return f"conflicto de signos entre las variables {u} y {v}"
    q._volteo = f
    return None


def corte_minimo(q):
    """Minimo exacto en tiempo polinomial si no hay frustracion (QUBO binario submodular tras voltear)."""
    assert q.binaria
    if frustracion(q) is not None:
        return None
    f = np.array(q._volteo)
    # x_v = f_v + (1 - 2 f_v) y_v  ->  QUBO en y con todos los Q' <= 0
    s = 1 - 2 * f
    c = q.c0 + q.h @ f + f @ q.Q @ f
    a = q.h * s + ((q.Q + q.Q.T) @ f) * s
    B = q.Q * np.outer(s, s)
    G = nx.DiGraph()
    G.add_nodes_from(["s", "t"] + list(range(q.n)))
    for u in range(q.n):
        for v in range(u + 1, q.n):
            b = B[u, v]
            if b:                                    # b y_u y_v = b y_u + (-b) y_u (1 - y_v)
                assert b < 0
                a[u] += b
                G.add_edge(u, v, capacity=-b)
    for v in range(q.n):                             # y_v = 1  <=>  v del lado de s
        if a[v] > 0:
            G.add_edge(v, "t", capacity=a[v])
        elif a[v] < 0:
            c += a[v]
            G.add_edge("s", v, capacity=-a[v])
    corte, (S, _) = nx.minimum_cut(G, "s", "t")
    y = np.array([1 if v in S else 0 for v in range(q.n)])
    x = f + s * y
    return c + corte, x


def ilp(red, limite_s=60):
    """Optimo exacto por programacion entera (one-hot en planes + linealizacion de productos)."""
    var = [(i, k) for i in range(red.N) for k in range(red.K[i])]
    pos = {ik: v for v, ik in enumerate(var)}
    costos = [red.d[i][k] for i, k in var]
    pares = []
    for (i, j, _, _), M in zip(red.aristas, red.M):
        for k in range(red.K[i]):
            for l in range(red.K[j]):
                if M[k, l] > 0:
                    pares.append((pos[(i, k)], pos[(j, l)], M[k, l]))
    nx_, ny = len(var), len(pares)
    cvec = np.array(costos + [m for *_, m in pares])
    filas, lo, hi = [], [], []
    for i in range(red.N):                           # un plan por interseccion
        r = np.zeros(nx_ + ny); r[[pos[(i, k)] for k in range(red.K[i])]] = 1
        filas.append(r); lo.append(1); hi.append(1)
    for t, (u, v, _) in enumerate(pares):            # y >= x_u + x_v - 1
        r = np.zeros(nx_ + ny); r[u] = 1; r[v] = 1; r[nx_ + t] = -1
        filas.append(r); lo.append(-np.inf); hi.append(1)
    res = milp(cvec, constraints=LinearConstraint(np.array(filas), lo, hi),
               integrality=np.r_[np.ones(nx_), np.zeros(ny)], bounds=Bounds(0, 1),
               options={"time_limit": limite_s})
    planes = [None] * red.N
    for v, (i, k) in enumerate(var):
        if res.x[v] > 0.5:
            planes[i] = k
    return res.fun, planes, res.status == 0


def busqueda_local(red, rng):
    p = [int(rng.integers(k)) for k in red.K]
    mejora = True
    while mejora:
        mejora = False
        for i in rng.permutation(red.N):
            c = [red.costo_nodo(p, i, k) for k in range(red.K[i])]
            k = int(np.argmin(c))
            if c[k] < c[p[i]] - 1e-9:
                p[i], mejora = k, True
    return red.costo(p), p


def recocido(red, rng, pasos, T0=None):
    p = [int(rng.integers(k)) for k in red.K]
    c = red.costo(p)
    if T0 is None:
        T0 = (np.mean([M.max() for M in red.M]) if red.M else 0.0) + np.mean([np.ptp(x) for x in red.d])
    mejor, mejor_p = c, list(p)
    for t in range(pasos):
        T = T0 * (1 - t / pasos) + 1e-3
        i = int(rng.integers(red.N))
        k = int(rng.integers(red.K[i] - 1)); k += k >= p[i]           # otro plan distinto
        delta = red.costo_nodo(p, i, k) - red.costo_nodo(p, i, p[i])
        if delta < 0 or rng.random() < np.exp(-delta / T):
            p[i] = k; c += delta
            if c < mejor - 1e-9:
                mejor, mejor_p = c, list(p)
    return mejor, mejor_p


# --------------------------------------------------------------------------- QAOA (vector de estado)
def estado_qaoa(E, n, gammas, betas):
    """|+>^n, luego p capas exp(-i g E) (diagonal) y mezclador prod RX(2b) = exp(-i b X)."""
    psi = np.full(E.size, 1 / np.sqrt(E.size), complex)
    for g, b in zip(gammas, betas):
        psi = psi * np.exp(-1j * g * E)
        c, s = np.cos(b), -1j * np.sin(b)
        for v in range(n):                           # variable v = bit (n-1-v) contando desde el LSB
            t = psi.reshape(2 ** v, 2, -1)
            a0, a1 = t[:, 0, :].copy(), t[:, 1, :].copy()
            t[:, 0, :] = c * a0 + s * a1
            t[:, 1, :] = c * a1 + s * a0
    return psi


def qaoa(E, n, p, arranques=6, rng=None, semilla_param=None):
    """Minimiza <C> con L-BFGS-B desde varios arranques. Las energias se normalizan (media 0, desv 1)
    para que la escala de gamma no dependa de la instancia. Devuelve (<C>, P(optimo), probs, params)."""
    rng = rng or np.random.default_rng(0)
    En = (E - E.mean()) / E.std()
    f = lambda th: float(np.abs(estado_qaoa(En, n, th[:p], th[p:])) ** 2 @ En)
    mejor = None
    inicios = [np.r_[rng.uniform(0, 1.0, p), rng.uniform(0, np.pi / 2, p)] for _ in range(arranques)]
    if semilla_param is not None:
        inicios.insert(0, semilla_param)
    for th0 in inicios:
        r = minimize(f, th0, method="L-BFGS-B")
        if mejor is None or r.fun < mejor.fun:
            mejor = r
    pr = np.abs(estado_qaoa(En, n, mejor.x[:p], mejor.x[p:])) ** 2
    opt = E.min()
    return float(pr @ E), float(pr[np.isclose(E, opt)].sum()), pr, mejor.x


def cronometro():
    t0 = time.perf_counter()
    return lambda: time.perf_counter() - t0
