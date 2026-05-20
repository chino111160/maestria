# =============================================================================
#  FLUJO DE POTENCIA AC  (metodo Newton-Raphson)
#  Caso: IEEE 24-bus
#
#  QUE ES Y POR QUE IMPORTA:
#  --------------------------
#  El flujo DC nos dijo donde estaban las sobrecargas de potencia activa,
#  pero asumio que los voltajes son siempre 1.0 pu. En la realidad los
#  voltajes varian (deben quedar entre 0.95 y 1.05 pu en este caso). El
#  flujo AC calcula los voltajes REALES y nos avisa si hay buses con
#  problemas de tension.
#
#  POR QUE ES MAS COMPLICADO:
#  Las ecuaciones AC son NO LINEALES (tienen senos y cosenos), asi que no
#  podemos simplemente resolver  Ax = b  como en el DC. Hay que iterar:
#     1. Empezar con una "estimacion" de voltajes y angulos (V=1, theta=0)
#     2. Calcular cuanta potencia "sobra" o "falta" en cada bus (mismatch)
#     3. Calcular la Jacobiana (matriz de derivadas)
#     4. Resolver  Jacobiana * delta_x = mismatch
#     5. Actualizar V y theta
#     6. Repetir hasta que el mismatch sea casi cero (convergencia)
#  Esto es el metodo de Newton-Raphson, el caballo de batalla del AC.
#
#  AQUI VAMOS A:
#  -------------
#  1. Correr AC PF sobre la red ORIGINAL (con todas las lineas existentes)
#     -> ver si hay buses con voltaje fuera de rango
#  2. Correr AC PF sobre la red EXPANDIDA (con las 8 lineas del greedy)
#     -> ver si la expansion del MILP/greedy tambien resuelve la voltaje
#
#  Datos extra que el AC necesita (y que el DC no usaba):
#     - resistencia r de cada linea  (perdidas)
#     - susceptancia b de cada linea (efecto capacitivo)
#     - voltaje de setpoint de cada generador (Vg)
# =============================================================================

import numpy as np

# -----------------------------------------------------------------------------
# DATOS (con r, x, b ahora para todas las lineas)
# -----------------------------------------------------------------------------

BASE_MVA = 100
TOTAL_BUSES = 24
SLACK_BUS = 1

# (bus, Pd_MW, Qd_MVAR, tipo) - tipo 1=PQ(carga), 2=PV(gen), 3=slack
# Los Q vienen de mpc.bus columna 4
buses_datos = [
    # bus, Pd, Qd, tipo
    (1, 324, 66, 3),  (2, 291, 60, 2),  (3, 540, 111, 2), (4, 222, 45, 1),
    (5, 213, 42, 1),  (6, 408, 84, 2),  (7, 375, 75, 2),  (8, 513, 105, 1),
    (9, 525, 108, 2), (10, 585, 120, 1),(11, 0, 0, 1),    (12, 0, 0, 1),
    (13, 795, 162, 2),(14, 582, 117, 2),(15, 951, 192, 2),(16, 300, 60, 2),
    (17, 0, 0, 1),    (18, 999, 204, 2),(19, 543, 111, 1),(20, 384, 78, 1),
    (21, 0, 0, 2),    (22, 0, 0, 2),    (23, 0, 0, 2),    (24, 0, 0, 1),
]

# Generadores: (bus, pmax, vg_setpoint)
gens_datos = [
    (1, 576, 1.0), (2, 576, 1.0), (7, 900, 1.0), (13, 1773, 1.0),
    (15, 645, 1.0), (16, 465, 1.0), (18, 1200, 1.0), (21, 1200, 1.0),
    (22, 900, 1.0), (23, 1980, 1.0),
]

# Lineas: (from, to, r, x, b, rateA)
lineas_completas = [
    (1, 2,  0.0026, 0.0139, 0.4611, 200),  (1, 3,  0.0546, 0.2112, 0.0572, 220),
    (1, 5,  0.0218, 0.0845, 0.0229, 220),  (2, 4,  0.0328, 0.1267, 0.0343, 220),
    (2, 6,  0.0497, 0.1920, 0.0520, 220),  (3, 9,  0.0308, 0.1190, 0.0322, 220),
    (3,24,  0.0023, 0.0839, 0.0000, 600),  (4, 9,  0.0268, 0.1037, 0.0281, 220),
    (5,10,  0.0228, 0.0883, 0.0239, 220),  (6,10,  0.0139, 0.0605, 2.4590, 200),
    (7, 8,  0.0159, 0.0614, 0.0166, 220),  (8, 9,  0.0427, 0.1651, 0.0447, 220),
    (8,10,  0.0427, 0.1651, 0.0447, 220),  (9,11,  0.0023, 0.0839, 0.0000, 600),
    (9,12,  0.0023, 0.0839, 0.0000, 600),  (10,11, 0.0023, 0.0839, 0.0000, 600),
    (10,12, 0.0023, 0.0839, 0.0000, 600),  (11,13, 0.0061, 0.0476, 0.0999, 625),
    (11,14, 0.0054, 0.0418, 0.0879, 625),  (12,13, 0.0061, 0.0476, 0.0999, 625),
    (12,23, 0.0124, 0.0966, 0.2030, 625),  (13,23, 0.0111, 0.0865, 0.1818, 625),
    (14,16, 0.0050, 0.0389, 0.0818, 625),  (15,16, 0.0022, 0.0173, 0.0364, 625),
    (15,21, 0.0063, 0.0490, 0.1030, 625),  (15,21, 0.0063, 0.0490, 0.1030, 625),
    (15,24, 0.0067, 0.0519, 0.1091, 625),  (16,17, 0.0033, 0.0259, 0.0545, 625),
    (16,19, 0.0030, 0.0231, 0.0485, 625),  (17,18, 0.0018, 0.0144, 0.0303, 625),
    (17,22, 0.0135, 0.1053, 0.2212, 625),  (18,21, 0.0033, 0.0259, 0.0545, 625),
    (18,21, 0.0033, 0.0259, 0.0545, 625),  (19,20, 0.0051, 0.0396, 0.0833, 625),
    (19,20, 0.0051, 0.0396, 0.0833, 625),  (20,23, 0.0028, 0.0216, 0.0455, 625),
    (20,23, 0.0028, 0.0216, 0.0455, 625),  (21,22, 0.0087, 0.0678, 0.1424, 625),
]

# Las 8 lineas que el greedy decidio construir
# Aproximamos r ~ 0.13 * x (relacion tipica para 138kV) y b similar a paralela
nuevas_greedy = [
    (7, 8,  0.0159, 0.0614, 0.0166, 220),
    (6,10,  0.0139, 0.0605, 2.4590, 200),
    (14,16, 0.0050, 0.0389, 0.0818, 625),
    (16,17, 0.0033, 0.0259, 0.0545, 625),
    (6, 7,  0.0497, 0.1920, 0.0520, 220),
    (2, 6,  0.0497, 0.1920, 0.0520, 220),
    (5,10,  0.0228, 0.0883, 0.0239, 220),
    (20,23, 0.0028, 0.0216, 0.0455, 625),
]


# -----------------------------------------------------------------------------
# Construir la matriz de admitancia Ybus
# -----------------------------------------------------------------------------
# Para cada linea con impedancia z=r+jx y susceptancia shunt b:
#    y_serie = 1/(r+jx)
#    Y[from,from] += y_serie + j*b/2
#    Y[to,to]     += y_serie + j*b/2
#    Y[from,to]   -= y_serie
#    Y[to,from]   -= y_serie

def construir_ybus(lineas, n=TOTAL_BUSES):
    Y = np.zeros((n, n), dtype=complex)
    for (f, t, r, x, b, _rate) in lineas:
        z = complex(r, x)
        y = 1.0 / z
        ysh = complex(0, b/2.0)   # susceptancia shunt en cada extremo
        Y[f-1, f-1] += y + ysh
        Y[t-1, t-1] += y + ysh
        Y[f-1, t-1] -= y
        Y[t-1, f-1] -= y
    return Y


# -----------------------------------------------------------------------------
# Newton-Raphson para flujo AC
# -----------------------------------------------------------------------------
# Variables:
#   V[i]     = magnitud de voltaje en el bus i (pu)
#   theta[i] = angulo en el bus i (radianes)
# Conocidos (segun el tipo de bus):
#   slack (tipo 3): V y theta fijados (V=Vg, theta=0)
#   PV    (tipo 2): V fijado, P inyectada conocida -> incognitas: theta y Q
#   PQ    (tipo 1): P y Q inyectadas conocidas    -> incognitas: theta y V

def newton_raphson_ac(lineas, max_iter=30, tol=1e-4):
    n = TOTAL_BUSES
    Y = construir_ybus(lineas, n)
    G = Y.real; B = Y.imag

    # Inicializar V, theta
    V = np.ones(n)
    theta = np.zeros(n)
    # Setear V de cada PV bus a su Vg, y del slack a su Vm
    v_setpoint = {bus: vg for (bus, _, vg) in gens_datos}
    V[SLACK_BUS - 1] = 0.955   # el archivo dice Vm=0.955 en el slack
    for bus, _, vg in gens_datos:
        if bus != SLACK_BUS:
            V[bus - 1] = vg

    # Despacho proporcional de generacion (como en el DC)
    total_pd = sum(b[1] for b in buses_datos)
    total_pmax = sum(g[1] for g in gens_datos)
    factor = total_pd / total_pmax
    pg_mw = {g[0]: g[1] * factor for g in gens_datos}

    # Inyecciones especificadas (P y Q netas en pu)
    Pesp = np.zeros(n); Qesp = np.zeros(n)
    for (bus, pd, qd, tipo) in buses_datos:
        Pesp[bus-1] -= pd / BASE_MVA
        Qesp[bus-1] -= qd / BASE_MVA
    for bus, pg in pg_mw.items():
        Pesp[bus-1] += pg / BASE_MVA
    # Q de los generadores: lo deja libre el NR (son PV o slack)

    # Tipos de bus
    tipo_bus = {b[0]: b[3] for b in buses_datos}
    idx_pq = [b-1 for b in range(1, n+1) if tipo_bus[b] == 1]
    idx_pv = [b-1 for b in range(1, n+1) if tipo_bus[b] == 2]
    idx_no_slack = idx_pq + idx_pv
    n_pq = len(idx_pq); n_no_slack = len(idx_no_slack)

    for iteracion in range(max_iter):
        # Calcular potencias inyectadas con V,theta actuales
        # P_i = V_i * sum_j V_j * (G_ij cos(theta_i-theta_j) + B_ij sin(theta_i-theta_j))
        # Q_i = V_i * sum_j V_j * (G_ij sin(theta_i-theta_j) - B_ij cos(theta_i-theta_j))
        Pcalc = np.zeros(n); Qcalc = np.zeros(n)
        for i in range(n):
            for j in range(n):
                d = theta[i] - theta[j]
                Pcalc[i] += V[i]*V[j]*(G[i,j]*np.cos(d) + B[i,j]*np.sin(d))
                Qcalc[i] += V[i]*V[j]*(G[i,j]*np.sin(d) - B[i,j]*np.cos(d))

        # Mismatches: solo de las ecuaciones que tienen incognitas
        dP = (Pesp - Pcalc)[idx_no_slack]    # tamaño: n_no_slack
        dQ = (Qesp - Qcalc)[idx_pq]          # tamaño: n_pq
        F = np.concatenate([dP, dQ])

        # Criterio de convergencia
        if np.max(np.abs(F)) < tol:
            return V, theta, Pcalc, Qcalc, iteracion+1, True

        # Construir Jacobiana  J = [ J11 J12 ; J21 J22 ]
        # J11 = dP/dtheta, J12 = dP/dV, J21 = dQ/dtheta, J22 = dQ/dV
        N = n_no_slack + n_pq
        J = np.zeros((N, N))

        # Llenamos bloque por bloque (esto es lento pero clarisimo)
        for ki, i in enumerate(idx_no_slack):
            # ---- dP/dtheta ----
            for kj, j in enumerate(idx_no_slack):
                if i == j:
                    J[ki, kj] = -Qcalc[i] - B[i,i]*V[i]**2
                else:
                    d = theta[i]-theta[j]
                    J[ki, kj] = V[i]*V[j]*(G[i,j]*np.sin(d) - B[i,j]*np.cos(d))
            # ---- dP/dV (solo respecto a V de los PQ) ----
            for kj, j in enumerate(idx_pq):
                if i == j:
                    J[ki, n_no_slack+kj] = Pcalc[i]/V[i] + G[i,i]*V[i]
                else:
                    d = theta[i]-theta[j]
                    J[ki, n_no_slack+kj] = V[i]*(G[i,j]*np.cos(d) + B[i,j]*np.sin(d))
        for ki, i in enumerate(idx_pq):
            row = n_no_slack + ki
            # ---- dQ/dtheta ----
            for kj, j in enumerate(idx_no_slack):
                if i == j:
                    J[row, kj] = Pcalc[i] - G[i,i]*V[i]**2
                else:
                    d = theta[i]-theta[j]
                    J[row, kj] = -V[i]*V[j]*(G[i,j]*np.cos(d) + B[i,j]*np.sin(d))
            # ---- dQ/dV ----
            for kj, j in enumerate(idx_pq):
                if i == j:
                    J[row, n_no_slack+kj] = Qcalc[i]/V[i] - B[i,i]*V[i]
                else:
                    d = theta[i]-theta[j]
                    J[row, n_no_slack+kj] = V[i]*(G[i,j]*np.sin(d) - B[i,j]*np.cos(d))

        # Resolver J * dx = F
        try:
            dx = np.linalg.solve(J, F)
        except np.linalg.LinAlgError:
            return V, theta, Pcalc, Qcalc, iteracion+1, False

        # Actualizar
        for ki, i in enumerate(idx_no_slack):
            theta[i] += dx[ki]
        for ki, i in enumerate(idx_pq):
            V[i] += dx[n_no_slack + ki]

    return V, theta, Pcalc, Qcalc, max_iter, False


# -----------------------------------------------------------------------------
# Reportar resultados de un caso
# -----------------------------------------------------------------------------

def reportar(titulo, lineas):
    print(f"\n{'='*70}\n  {titulo}\n{'='*70}")
    V, theta, Pcalc, Qcalc, iters, ok = newton_raphson_ac(lineas)
    if not ok:
        print(f"  NO CONVERGIO en {iters} iteraciones.")
        return
    print(f"  Convergencia en {iters} iteraciones.")
    print()
    print(f"  {'Bus':>4} {'V (pu)':>8} {'theta (deg)':>12} {'estado':>14}")
    print("  " + "-" * 50)
    fuera = 0
    for b in range(1, TOTAL_BUSES + 1):
        v = V[b-1]; t_deg = np.degrees(theta[b-1])
        if v < 0.95:
            estado = "BAJO (<0.95)"; fuera += 1
        elif v > 1.05:
            estado = "ALTO (>1.05)"; fuera += 1
        else:
            estado = "ok"
        marca = " <-- FUERA" if estado != "ok" else ""
        print(f"  {b:>4} {v:>8.4f} {t_deg:>12.2f}  {estado:>14}{marca}")
    print()
    print(f"  Buses con voltaje fuera de rango: {fuera}")

    # Perdidas totales (suma de P inyectado = perdidas si gen = carga)
    perdidas = sum(Pcalc) * BASE_MVA
    print(f"  Perdidas totales del sistema    : {perdidas:.1f} MW")


# -----------------------------------------------------------------------------
# Programa principal
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    reportar("RED ORIGINAL (solo lineas existentes)", lineas_completas)
    reportar("RED EXPANDIDA (con las 8 lineas del greedy)",
             lineas_completas + nuevas_greedy)

    print()
    print("OBSERVACIONES:")
    print("  - El AC nos muestra el voltaje en cada bus, que el DC ocultaba.")
    print("  - Las perdidas que el DC asumia cero, el AC las cuantifica.")
    print("  - Si hay buses con V fuera de [0.95, 1.05], el plan necesita")
    print("    ademas inyeccion de potencia REACTIVA (compensacion) en esos")
    print("    puntos. Eso es lo que vemos en el siguiente script.")
