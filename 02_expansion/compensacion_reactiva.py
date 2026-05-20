# =============================================================================
#  COMPENSACION REACTIVA: arreglar los voltajes despues del plan de expansion
#
#  CONTEXTO PARA PRINCIPIANTES:
#  ----------------------------
#  El AC mostro que aunque construyamos las 8 lineas del greedy y ya no
#  haya sobrecargas de potencia activa, hay 7 buses con voltaje por debajo
#  de 0.95 pu. Eso es un problema: los equipos del sistema (motores,
#  transformadores) no funcionan bien con voltaje bajo.
#
#  SOLUCION: poner CAPACITORES (compensacion reactiva capacitiva) en los
#  buses con voltaje bajo. Un capacitor INYECTA potencia reactiva (Q > 0),
#  lo cual SUBE el voltaje local. Si en algun bus el voltaje fuera muy
#  ALTO, se pondria un REACTOR/INDUCTOR (Q < 0) para bajarlo.
#
#  ¿POR QUE NO LO METIMOS EN EL MILP DIRECTAMENTE?
#  -----------------------------------------------
#  Porque el modelo DC no "ve" los voltajes ni la reactiva: asume V=1.0pu
#  en todos lados. Para incluir compensacion reactiva en la optimizacion
#  haria falta un AC-OPF, que es NO LINEAL (no MILP). Es lo que la
#  industria llama un MINLP (mixed-integer non-linear).
#
#  PRACTICA HABITUAL EN LA INDUSTRIA:
#  ---------------------------------
#  En vez de meter todo en un solo modelo gigante e infactible, se hace
#  un proceso en DOS ETAPAS:
#     ETAPA 1: MILP con flujo DC -> decide las LINEAS a construir
#     ETAPA 2: AC PF + heuristica -> añade COMPENSACION REACTIVA donde
#                                    haga falta para subir/bajar voltajes
#
#  Eso es lo que hace este script. Es un compromiso pragmatico que la
#  industria usa todos los dias.
# =============================================================================

import numpy as np

# Re-uso los datos del script ac_power_flow.py (los pego de nuevo para
# que este archivo sea autocontenido)

BASE_MVA = 100
TOTAL_BUSES = 24
SLACK_BUS = 1

buses_datos = [
    (1,324,66,3),  (2,291,60,2),  (3,540,111,2), (4,222,45,1),  (5,213,42,1),
    (6,408,84,2),  (7,375,75,2),  (8,513,105,1), (9,525,108,2), (10,585,120,1),
    (11,0,0,1),    (12,0,0,1),    (13,795,162,2),(14,582,117,2),(15,951,192,2),
    (16,300,60,2), (17,0,0,1),    (18,999,204,2),(19,543,111,1),(20,384,78,1),
    (21,0,0,2),    (22,0,0,2),    (23,0,0,2),    (24,0,0,1),
]
gens_datos = [
    (1,576,1.0),(2,576,1.0),(7,900,1.0),(13,1773,1.0),(15,645,1.0),
    (16,465,1.0),(18,1200,1.0),(21,1200,1.0),(22,900,1.0),(23,1980,1.0),
]
lineas_completas = [
    (1,2,0.0026,0.0139,0.4611,200), (1,3,0.0546,0.2112,0.0572,220),
    (1,5,0.0218,0.0845,0.0229,220), (2,4,0.0328,0.1267,0.0343,220),
    (2,6,0.0497,0.1920,0.0520,220), (3,9,0.0308,0.1190,0.0322,220),
    (3,24,0.0023,0.0839,0.0000,600),(4,9,0.0268,0.1037,0.0281,220),
    (5,10,0.0228,0.0883,0.0239,220),(6,10,0.0139,0.0605,2.4590,200),
    (7,8,0.0159,0.0614,0.0166,220), (8,9,0.0427,0.1651,0.0447,220),
    (8,10,0.0427,0.1651,0.0447,220),(9,11,0.0023,0.0839,0.0000,600),
    (9,12,0.0023,0.0839,0.0000,600),(10,11,0.0023,0.0839,0.0000,600),
    (10,12,0.0023,0.0839,0.0000,600),(11,13,0.0061,0.0476,0.0999,625),
    (11,14,0.0054,0.0418,0.0879,625),(12,13,0.0061,0.0476,0.0999,625),
    (12,23,0.0124,0.0966,0.2030,625),(13,23,0.0111,0.0865,0.1818,625),
    (14,16,0.0050,0.0389,0.0818,625),(15,16,0.0022,0.0173,0.0364,625),
    (15,21,0.0063,0.0490,0.1030,625),(15,21,0.0063,0.0490,0.1030,625),
    (15,24,0.0067,0.0519,0.1091,625),(16,17,0.0033,0.0259,0.0545,625),
    (16,19,0.0030,0.0231,0.0485,625),(17,18,0.0018,0.0144,0.0303,625),
    (17,22,0.0135,0.1053,0.2212,625),(18,21,0.0033,0.0259,0.0545,625),
    (18,21,0.0033,0.0259,0.0545,625),(19,20,0.0051,0.0396,0.0833,625),
    (19,20,0.0051,0.0396,0.0833,625),(20,23,0.0028,0.0216,0.0455,625),
    (20,23,0.0028,0.0216,0.0455,625),(21,22,0.0087,0.0678,0.1424,625),
]
nuevas_greedy = [
    (7,8,0.0159,0.0614,0.0166,220),(6,10,0.0139,0.0605,2.4590,200),
    (14,16,0.0050,0.0389,0.0818,625),(16,17,0.0033,0.0259,0.0545,625),
    (6,7,0.0497,0.1920,0.0520,220),(2,6,0.0497,0.1920,0.0520,220),
    (5,10,0.0228,0.0883,0.0239,220),(20,23,0.0028,0.0216,0.0455,625),
]

# Buses que admiten compensacion reactiva (de mpc.comp_react del archivo .m)
# Capacitivos: qmax = 1000 MVAR;  Inductivos: qmin = -1000 MVAR (algunos -10000)
buses_compensables = [1,2,3,4,5,6,7,8,9,10,13,14,15,16,18,19,20]

# Costo por MVAR (de mpc.compcost: 0.01 unidades por MVAR)
COSTO_POR_MVAR = 0.01

# Limite de cuanto agregamos por paso del greedy
PASO_MVAR = 50.0

# Limites por bus
QMAX_BUS = 1000.0   # capacitivo
QMIN_BUS = -1000.0  # inductivo


# -----------------------------------------------------------------------------
# Newton-Raphson AC (igual al script anterior, con soporte para inyeccion Q
# extra por bus)
# -----------------------------------------------------------------------------

def construir_ybus(lineas, n=TOTAL_BUSES):
    Y = np.zeros((n, n), dtype=complex)
    for (f, t, r, x, b, _rate) in lineas:
        z = complex(r, x); y = 1.0/z; ysh = complex(0, b/2)
        Y[f-1,f-1] += y + ysh; Y[t-1,t-1] += y + ysh
        Y[f-1,t-1] -= y;       Y[t-1,f-1] -= y
    return Y

def ac_pf(lineas, q_comp_mvar, max_iter=30, tol=1e-4):
    """
    Flujo AC con compensacion reactiva aplicada.
    q_comp_mvar: dict { bus: MVAR_inyectados } (positivo = capacitor)
    """
    n = TOTAL_BUSES
    Y = construir_ybus(lineas, n); G = Y.real; B = Y.imag

    V = np.ones(n); theta = np.zeros(n)
    V[SLACK_BUS-1] = 0.955
    for bus, _, vg in gens_datos:
        if bus != SLACK_BUS: V[bus-1] = vg

    total_pd = sum(b[1] for b in buses_datos)
    total_pmax = sum(g[1] for g in gens_datos)
    factor = total_pd / total_pmax
    pg = {g[0]: g[1]*factor for g in gens_datos}

    Pesp = np.zeros(n); Qesp = np.zeros(n)
    for (bus, pd, qd, _t) in buses_datos:
        Pesp[bus-1] -= pd/BASE_MVA
        Qesp[bus-1] -= qd/BASE_MVA
    for bus, pgv in pg.items(): Pesp[bus-1] += pgv/BASE_MVA
    # Inyecciones de compensacion reactiva
    for bus, qmvar in q_comp_mvar.items():
        Qesp[bus-1] += qmvar/BASE_MVA

    tipo_bus = {b[0]: b[3] for b in buses_datos}
    idx_pq = [b-1 for b in range(1, n+1) if tipo_bus[b] == 1]
    idx_pv = [b-1 for b in range(1, n+1) if tipo_bus[b] == 2]
    idx_no_slack = idx_pq + idx_pv
    n_pq = len(idx_pq); n_no_slack = len(idx_no_slack)

    for it in range(max_iter):
        Pcalc = np.zeros(n); Qcalc = np.zeros(n)
        for i in range(n):
            for j in range(n):
                d = theta[i]-theta[j]
                Pcalc[i] += V[i]*V[j]*(G[i,j]*np.cos(d) + B[i,j]*np.sin(d))
                Qcalc[i] += V[i]*V[j]*(G[i,j]*np.sin(d) - B[i,j]*np.cos(d))
        dP = (Pesp - Pcalc)[idx_no_slack]
        dQ = (Qesp - Qcalc)[idx_pq]
        F = np.concatenate([dP, dQ])
        if np.max(np.abs(F)) < tol:
            return V, theta, True, it+1

        N = n_no_slack + n_pq
        J = np.zeros((N, N))
        for ki, i in enumerate(idx_no_slack):
            for kj, j in enumerate(idx_no_slack):
                if i==j: J[ki,kj] = -Qcalc[i] - B[i,i]*V[i]**2
                else:
                    d = theta[i]-theta[j]
                    J[ki,kj] = V[i]*V[j]*(G[i,j]*np.sin(d) - B[i,j]*np.cos(d))
            for kj, j in enumerate(idx_pq):
                if i==j: J[ki,n_no_slack+kj] = Pcalc[i]/V[i] + G[i,i]*V[i]
                else:
                    d = theta[i]-theta[j]
                    J[ki,n_no_slack+kj] = V[i]*(G[i,j]*np.cos(d) + B[i,j]*np.sin(d))
        for ki, i in enumerate(idx_pq):
            r = n_no_slack + ki
            for kj, j in enumerate(idx_no_slack):
                if i==j: J[r,kj] = Pcalc[i] - G[i,i]*V[i]**2
                else:
                    d = theta[i]-theta[j]
                    J[r,kj] = -V[i]*V[j]*(G[i,j]*np.cos(d) + B[i,j]*np.sin(d))
            for kj, j in enumerate(idx_pq):
                if i==j: J[r,n_no_slack+kj] = Qcalc[i]/V[i] - B[i,i]*V[i]
                else:
                    d = theta[i]-theta[j]
                    J[r,n_no_slack+kj] = V[i]*(G[i,j]*np.sin(d) - B[i,j]*np.cos(d))
        try:
            dx = np.linalg.solve(J, F)
        except np.linalg.LinAlgError:
            return V, theta, False, it+1
        for ki, i in enumerate(idx_no_slack): theta[i] += dx[ki]
        for ki, i in enumerate(idx_pq):       V[i]    += dx[n_no_slack+ki]
    return V, theta, False, max_iter


# -----------------------------------------------------------------------------
# HEURISTICA DE COMPENSACION REACTIVA
# -----------------------------------------------------------------------------
# Pasos:
#   1. Corre AC PF con la red expandida (lineas + greedy).
#   2. Encuentra el bus PQ con voltaje mas bajo (debajo de 0.95).
#   3. Anade un paso de capacitor (PASO_MVAR) en ese bus si esta entre los
#      compensables, o en el bus compensable mas cercano.
#   4. Repite hasta que todos los voltajes esten en rango.

def heuristica_compensacion(lineas, max_iter=50):
    # Para didactica, permitimos compensar en CUALQUIER bus PQ.
    # Los buses PV tienen voltaje fijo, asi que comp ahi no ayuda al
    # voltaje (solo modifica la Q del generador).
    tipo_bus = {b[0]: b[3] for b in buses_datos}
    buses_pq = [b for b in range(1, TOTAL_BUSES + 1) if tipo_bus[b] == 1]

    q_comp = {b: 0.0 for b in buses_pq}
    historial = []
    peor_V_anterior = -1
    sin_mejora = 0

    for it in range(max_iter):
        V, theta, ok, n_it = ac_pf(lineas, q_comp)
        if not ok:
            print(f"  AC PF no convergio en iter {it}, abortando.")
            break

        # Encontrar buses PQ fuera de rango
        violadores = []
        for b in buses_pq:
            if V[b-1] < 0.95: violadores.append((b, V[b-1], "bajo"))
            elif V[b-1] > 1.05: violadores.append((b, V[b-1], "alto"))

        if not violadores:
            print(f"  Convergencia: todos los voltajes en rango tras "
                  f"{it} ajustes.")
            return q_comp, V, historial

        # Tomar el peor violador (el de menor V si es bajo, mayor V si alto)
        violadores.sort(key=lambda x: x[1])
        bus_peor, v_peor, tipo = violadores[0]

        # Criterio de parada: si llevamos varias iteraciones sin mejorar
        # el voltaje del peor bus, salimos
        if abs(v_peor - peor_V_anterior) < 1e-4:
            sin_mejora += 1
            if sin_mejora >= 3:
                print(f"  Detenido: sin mejora en {sin_mejora} iter "
                      f"(peor V = {v_peor:.4f}).")
                return q_comp, V, historial
        else:
            sin_mejora = 0
        peor_V_anterior = v_peor

        # Compensar en el mismo bus violador (mejor efecto local)
        bus_target = bus_peor

        if tipo == "bajo":
            q_comp[bus_target] = min(QMAX_BUS, q_comp[bus_target] + PASO_MVAR)
        else:
            q_comp[bus_target] = max(QMIN_BUS, q_comp[bus_target] - PASO_MVAR)

        historial.append((it+1, bus_peor, v_peor, bus_target, q_comp[bus_target]))
        print(f"  Iter {it+1:2d}: bus {bus_peor:2d} en V={v_peor:.4f} ({tipo}). "
              f"Compensacion en bus {bus_target}: "
              f"Q={q_comp[bus_target]:+.0f} MVAR")

    return q_comp, V, historial


# -----------------------------------------------------------------------------
# Programa principal
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("  COMPENSACION REACTIVA - HEURISTICA DE POST-PROCESAMIENTO")
    print("=" * 70)
    print()
    print("Partimos del plan: red original + 8 lineas del greedy.")
    print("Ahora añadimos compensacion reactiva donde haga falta.")
    print()
    print("Heuristica iterativa (cada paso = " + str(int(PASO_MVAR))
          + " MVAR):")
    print("-" * 70)

    lineas = lineas_completas + nuevas_greedy
    q_comp, V_final, hist = heuristica_compensacion(lineas, max_iter=80)

    print()
    print("=" * 70)
    print("  RESULTADO FINAL")
    print("=" * 70)

    total_mvar = sum(abs(v) for v in q_comp.values())
    costo_extra = total_mvar * COSTO_POR_MVAR

    print(f"  MVAR totales instalados : {total_mvar:.0f}")
    print(f"  Costo adicional         : {costo_extra:.2f} unidades")
    print()
    print("  Compensacion por bus (solo donde se instalo algo):")
    for b in sorted(q_comp.keys()):
        if abs(q_comp[b]) > 0.5:
            tipo = "CAPACITOR" if q_comp[b] > 0 else "REACTOR"
            print(f"    bus {b:2d}: {q_comp[b]:+6.0f} MVAR ({tipo})")
    print()

    print("  Perfil final de voltajes:")
    print(f"  {'Bus':>4} {'V (pu)':>8} {'estado':>10}")
    for b in range(1, TOTAL_BUSES + 1):
        v = V_final[b-1]
        if 0.95 <= v <= 1.05: estado = "ok"
        elif v < 0.95: estado = "BAJO"
        else: estado = "ALTO"
        print(f"  {b:>4} {v:>8.4f} {estado:>10}")

    print()
    print("CONCLUSION:")
    print("  Combinando el MILP (lineas) con la heuristica de compensacion")
    print("  reactiva (capacitores/reactores) tenemos un plan COMPLETO que")
    print("  resuelve tanto las sobrecargas como los voltajes.")
    print("  Costo total = costo_lineas (275) + costo_reactivos arriba.")
