# =============================================================================
#  ANALISIS N-1 CON FLUJO DE POTENCIA DC
#  Caso: IEEE 24-bus (archivo case24IEEE_P_Glo_r.m)
#
#  QUE HACE ESTE SCRIPT:
#  ---------------------
#  Para cada una de las 38 lineas del sistema:
#     1. Simula su perdida (la "saca" de la red).
#     2. Verifica con BFS si la red sigue conectada.
#     3. Si sigue conectada, calcula el FLUJO DE POTENCIA DC.
#     4. Revisa si alguna OTRA linea queda sobrecargada
#        (es decir, si el flujo supera su capacidad rateA).
#     5. Reporta cada contingencia problematica.
#
#  CONCEPTOS BASICOS:
#  ------------------
#  - Flujo de potencia DC: version lineal y simplificada de las ecuaciones
#    de un sistema electrico. Asume voltajes = 1.0 pu y desprecia perdidas.
#    Solo importan los angulos de fase en cada bus.
#
#  - Ecuacion central: por cada linea  P_ij = (theta_i - theta_j) / x_ij
#    (potencia transmitida = diferencia de angulos / reactancia)
#
#  - Sistema matricial:  B * theta = P
#       B     = matriz de "susceptancias" (1/x) construida a partir de la red
#       theta = vector de angulos en cada bus (lo que queremos calcular)
#       P     = vector de inyecciones netas (generacion - carga) en cada bus
#
#  - Bus slack (de referencia): se fija theta = 0 en un bus. Aqui usamos el
#    bus 1 porque en el archivo aparece con tipo = 3 (slack).
#
#  REQUIERE:
#  ---------
#  Python 3 con numpy. Si no lo tienes:  pip install numpy
# =============================================================================

print("Starting flujoDC.py")
import numpy as np

# -----------------------------------------------------------------------------
# DATOS DE ENTRADA (copiados del archivo case24IEEE_P_Glo_r.m)
# -----------------------------------------------------------------------------

BASE_MVA = 100         # Base del sistema (mpc.baseMVA = 100)
TOTAL_BUSES = 24
SLACK_BUS = 1          # Bus 1 tiene type=3 en el archivo

# Cargas en MW: indice = numero_de_bus - 1
# (extraido de mpc.bus, columna Pd)
cargas_mw = [
    324, 291, 540, 222, 213, 408, 375, 513,
    525, 585,   0,   0, 795, 582, 951, 300,
      0, 999, 543, 384,   0,   0,   0,   0,
]

# Generadores: diccionario { bus: pmax_en_MW }
# Solo aparecen los que tienen pmax > 0 (los que no son condensadores sincronos)
# (extraido de mpc.gen, columna pmax)
generadores_pmax = {
     1:  576,
     2:  576,
     7:  900,
    13: 1773,
    15:  645,
    16:  465,
    18: 1200,
    21: 1200,
    22:  900,
    23: 1980,
}

# Lineas: (bus_origen, bus_destino, reactancia_x, capacidad_rateA_MW)
# (extraido de mpc.branch)
lineas_datos = [
    (1, 2,  0.0139, 200),  # 1
    (1, 3,  0.2112, 220),  # 2
    (1, 5,  0.0845, 220),  # 3
    (2, 4,  0.1267, 220),  # 4
    (2, 6,  0.1920, 220),  # 5  <- contingencia del archivo
    (3, 9,  0.1190, 220),  # 6
    (3,24,  0.0839, 600),  # 7
    (4, 9,  0.1037, 220),  # 8
    (5,10,  0.0883, 220),  # 9
    (6,10,  0.0605, 200),  # 10 <- contingencia del archivo
    (7, 8,  0.0614, 220),  # 11
    (8, 9,  0.1651, 220),  # 12
    (8,10,  0.1651, 220),  # 13
    (9,11,  0.0839, 600),  # 14
    (9,12,  0.0839, 600),  # 15
    (10,11, 0.0839, 600),  # 16
    (10,12, 0.0839, 600),  # 17
    (11,13, 0.0476, 625),  # 18
    (11,14, 0.0418, 625),  # 19
    (12,13, 0.0476, 625),  # 20
    (12,23, 0.0966, 625),  # 21
    (13,23, 0.0865, 625),  # 22 <- contingencia del archivo
    (14,16, 0.0389, 625),  # 23
    (15,16, 0.0173, 625),  # 24
    (15,21, 0.0490, 625),  # 25
    (15,21, 0.0490, 625),  # 26
    (15,24, 0.0519, 625),  # 27
    (16,17, 0.0259, 625),  # 28
    (16,19, 0.0231, 625),  # 29
    (17,18, 0.0144, 625),  # 30
    (17,22, 0.1053, 625),  # 31
    (18,21, 0.0259, 625),  # 32
    (18,21, 0.0259, 625),  # 33
    (19,20, 0.0396, 625),  # 34
    (19,20, 0.0396, 625),  # 35
    (20,23, 0.0216, 625),  # 36
    (20,23, 0.0216, 625),  # 37
    (21,22, 0.0678, 625),  # 38
]


# -----------------------------------------------------------------------------
# PASO 1: Despacho de generacion (cuanto produce cada generador)
# -----------------------------------------------------------------------------
# En un flujo de potencia DC simple necesitamos saber cuanto inyecta cada
# generador. Aqui usamos DESPACHO PROPORCIONAL:
#    cada generador produce el mismo porcentaje de su pmax.
# El porcentaje es el necesario para que la generacion total = la carga total.

total_carga = sum(cargas_mw)
total_pmax = sum(generadores_pmax.values())
factor_despacho = total_carga / total_pmax  # cuanto del pmax usa cada gen

# Diccionario { bus: pg_en_MW } con el despacho real
generadores_pg = {bus: pmax * factor_despacho
                  for bus, pmax in generadores_pmax.items()}


# -----------------------------------------------------------------------------
# PASO 2: BFS para verificar conectividad (lo mismo de antes)
# -----------------------------------------------------------------------------

def construir_grafo(lineas):
    grafo = {b: [] for b in range(1, TOTAL_BUSES + 1)}
    for (f, t, _x, _r) in lineas:
        grafo[f].append(t)
        grafo[t].append(f)
    return grafo

def bfs(grafo, bus_inicial):
    visitados = {bus_inicial}
    cola = [bus_inicial]
    while cola:
        actual = cola.pop(0)
        for vecino in grafo[actual]:
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(vecino)
    return visitados


# -----------------------------------------------------------------------------
# PASO 3: Flujo de potencia DC
# -----------------------------------------------------------------------------
# Resuelve  B * theta = P  con theta del slack fijado a 0.
# Devuelve una lista de tuplas (indice_linea, f, t, flujo_MW, rateA).

def flujo_dc(lineas):
    """
    Calcula el flujo de potencia DC para la red dada por 'lineas'.
    Asume que la red esta conectada (no hay islas).
    """
    n = TOTAL_BUSES

    # --- 3a. Vector de inyecciones netas P (en p.u.) ---
    # P[i] = (generacion en bus i+1) - (carga en bus i+1), todo en p.u.
    P = np.zeros(n)
    for bus, pg in generadores_pg.items():
        P[bus - 1] += pg / BASE_MVA
    for i, pd in enumerate(cargas_mw):
        P[i] -= pd / BASE_MVA

    # --- 3b. Matriz B (susceptancia) ---
    # Para cada linea entre buses f y t con reactancia x:
    #   B[f,f] += 1/x ;  B[t,t] += 1/x ;  B[f,t] -= 1/x ;  B[t,f] -= 1/x
    B = np.zeros((n, n))
    for (f, t, x, _r) in lineas:
        b = 1.0 / x
        B[f-1, f-1] += b
        B[t-1, t-1] += b
        B[f-1, t-1] -= b
        B[t-1, f-1] -= b

    # --- 3c. Quitar la fila y columna del slack ---
    # Eso fija theta_slack = 0 y permite invertir el sistema.
    idx_slack = SLACK_BUS - 1
    indices = [i for i in range(n) if i != idx_slack]
    B_red = B[np.ix_(indices, indices)]
    P_red = P[indices]

    # --- 3d. Resolver B_red * theta_red = P_red ---
    theta_red = np.linalg.solve(B_red, P_red)
    theta = np.zeros(n)
    for k, idx in enumerate(indices):
        theta[idx] = theta_red[k]

    # --- 3e. Calcular el flujo en cada linea ---
    # P_flow = (theta_from - theta_to) / x   (en p.u.)  -> luego pasamos a MW
    flujos = []
    for k, (f, t, x, rate) in enumerate(lineas, start=1):
        p_pu = (theta[f-1] - theta[t-1]) / x
        p_mw = p_pu * BASE_MVA
        flujos.append((k, f, t, p_mw, rate))

    return flujos


# -----------------------------------------------------------------------------
# PASO 4: Analizar una contingencia
# -----------------------------------------------------------------------------

def analizar_contingencia(numero_linea):
    """
    Saca la linea 'numero_linea', verifica conectividad y, si la red sigue
    conectada, corre el flujo DC y reporta sobrecargas.
    Devuelve un diccionario con los resultados.
    """
    indice = numero_linea - 1
    linea = lineas_datos[indice]
    activas = [l for i, l in enumerate(lineas_datos) if i != indice]

    # ¿La red sigue conectada?
    alcanzables = bfs(construir_grafo(activas), SLACK_BUS)
    aislados = sorted(set(range(1, TOTAL_BUSES + 1)) - alcanzables)

    if aislados:
        return {
            "linea": numero_linea,
            "desde": linea[0],
            "hasta": linea[1],
            "estado": "ISLA",          # no se puede correr flujo
            "aislados": aislados,
            "sobrecargas": [],
        }

    # Si esta conectada, resolvemos el flujo DC
    flujos = flujo_dc(activas)

    # Buscamos sobrecargas: |flujo| > rateA
    sobrecargas = []
    for (k, f, t, mw, rate) in flujos:
        if abs(mw) > rate:
            porcentaje = abs(mw) / rate * 100
            sobrecargas.append((k, f, t, mw, rate, porcentaje))

    return {
        "linea": numero_linea,
        "desde": linea[0],
        "hasta": linea[1],
        "estado": "OK" if not sobrecargas else "SOBRECARGA",
        "aislados": [],
        "sobrecargas": sobrecargas,
    }


# -----------------------------------------------------------------------------
# PASO 5: Programa principal
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print()
    print("=" * 70)
    print("  ANALISIS N-1 CON FLUJO DE POTENCIA DC   -   IEEE 24-bus")
    print("=" * 70)
    print()
    print(f"Carga total del sistema   : {total_carga} MW")
    print(f"Capacidad total instalada : {total_pmax} MW")
    print(f"Factor de despacho        : {factor_despacho*100:.2f}% del pmax")
    print(f"Bus slack (referencia)    : {SLACK_BUS}")
    print()

    # ------------------- Caso base (red completa) -------------------
    print("Caso base (sin contingencias):")
    print("-" * 70)
    flujos_base = flujo_dc(lineas_datos)

    sobrec_base = [f for f in flujos_base if abs(f[3]) > f[4]]
    if not sobrec_base:
        print(f"  OK -> ninguna linea sobrecargada en el caso base.")
    else:
        print(f"  AVISO -> {len(sobrec_base)} lineas ya sobrecargadas:")
        for (k, f, t, mw, rate) in sobrec_base:
            print(f"    Linea {k} ({f}-{t}): {mw:+7.1f} MW (limite {rate} MW)")
    print()

    # ------------------- Barrido N-1 -------------------
    print("Barrido N-1: probando las 38 lineas, una por una")
    print("-" * 70)

    resultados = []
    for num in range(1, len(lineas_datos) + 1):
        r = analizar_contingencia(num)
        resultados.append(r)

        if r["estado"] == "ISLA":
            simbolo = "[!]"
            detalle = f"deja isla, buses aislados: {r['aislados']}"
        elif r["estado"] == "SOBRECARGA":
            simbolo = "[X]"
            n_sob = len(r["sobrecargas"])
            detalle = f"genera {n_sob} sobrecarga(s)"
        else:
            simbolo = "[ ]"
            detalle = "sin problemas"
        print(f"  {simbolo} Linea {r['linea']:2d} "
              f"({r['desde']:2d}-{r['hasta']:2d})  -> {detalle}")

    # ------------------- Resumen ordenado -------------------
    islas = [r for r in resultados if r["estado"] == "ISLA"]
    sobrec = [r for r in resultados if r["estado"] == "SOBRECARGA"]
    ok = [r for r in resultados if r["estado"] == "OK"]

    print()
    print("=" * 70)
    print("  RESUMEN DEL ANALISIS N-1")
    print("=" * 70)
    print(f"  Lineas analizadas      : {len(resultados)}")
    print(f"  Sin problemas (OK)     : {len(ok)}")
    print(f"  Generan sobrecarga (X) : {len(sobrec)}")
    print(f"  Dejan isla (!)         : {len(islas)}")
    print()

    if islas:
        print("Contingencias que dejan buses aislados:")
        for r in islas:
            print(f"  - Linea {r['linea']:2d} ({r['desde']}-{r['hasta']}): "
                  f"aislados {r['aislados']}")
        print()

    if sobrec:
        print("Contingencias que provocan sobrecargas (mas detalle):")
        for r in sobrec:
            print(f"  - Linea {r['linea']:2d} ({r['desde']}-{r['hasta']}):")
            for (k, f, t, mw, rate, pct) in r["sobrecargas"]:
                print(f"      Linea {k:2d} ({f:2d}-{t:2d}) "
                      f"flujo={mw:+7.1f} MW  limite={rate} MW  "
                      f"({pct:.1f}% de su capacidad)")
        print()

    # ------------------- Veredicto sobre 5, 10 y 22 -------------------
    print("Veredicto sobre las contingencias declaradas en mpc.N1contingency:")
    print("-" * 70)
    for num in [5, 10, 22]:
        r = resultados[num - 1]
        if r["estado"] == "OK":
            print(f"  Linea {num} ({r['desde']}-{r['hasta']}): OK, "
                  f"ni isla ni sobrecargas.")
        elif r["estado"] == "ISLA":
            print(f"  Linea {num} ({r['desde']}-{r['hasta']}): deja isla "
                  f"-> CRITICA por topologia.")
        else:
            print(f"  Linea {num} ({r['desde']}-{r['hasta']}): "
                  f"{len(r['sobrecargas'])} sobrecarga(s) "
                  f"-> CRITICA por carga.")

    print()
    print("Analisis terminado.")