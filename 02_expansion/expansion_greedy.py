# =============================================================================
#  OPTIMIZACION DE EXPANSION DE TRANSMISION  (heuristica greedy)
#  Caso: IEEE 24-bus con candidatos de mpc.ne_branch
#
#  PROBLEMA QUE RESOLVEMOS:
#  ------------------------
#  Tenemos una red que NO aguanta la demanda actual (ya vimos 4 sobrecargas
#  en el caso base). Hay 39 lineas CANDIDATAS para construir, cada una con
#  un costo. Queremos decidir CUALES construir para que:
#     (a) el caso base no tenga sobrecargas;
#     (b) tampoco haya sobrecargas si se cae cualquiera de las lineas
#         criticas (contingencias 5, 10 y 22 declaradas en el archivo);
#     (c) el COSTO TOTAL de construir esas lineas sea lo mas bajo posible.
#
#  Este problema, planteado de forma exacta, es un MILP (programacion
#  lineal entera mixta): hay variables binarias 'construir o no' por cada
#  candidato y variables continuas para los flujos. La forma estandar de
#  resolverlo seria con un solver como CBC, Gurobi o CPLEX (en Python con
#  la libreria PuLP). Como aqui no podemos instalar PuLP, usamos una
#  heuristica GREEDY (avara).
#
#  COMO FUNCIONA UNA HEURISTICA GREEDY:
#  ------------------------------------
#  1. Empieza sin construir nada.
#  2. Calcula cuanta sobrecarga total tiene el sistema (en MW por encima
#     del limite, sumando las 4 situaciones: base + 3 contingencias).
#  3. Prueba a anadir uno por uno cada candidato y mira en cual el cociente
#     "MW de sobrecarga evitada / costo de construccion" es maximo.
#  4. Construye ese candidato. Repite.
#  5. Termina cuando ya no hay sobrecargas o no se puede mejorar mas.
#
#  IMPORTANTE: la solucion greedy NO siempre es la optima global. Para
#  garantizar la optima haria falta el MILP. Pero suele dar resultados
#  muy razonables y se calcula en segundos. Es como "ir tomando el camino
#  que parece mejor en cada paso" en vez de explorar todos los caminos.
# =============================================================================

import numpy as np

# -----------------------------------------------------------------------------
# DATOS BASE (igual a los scripts anteriores)
# -----------------------------------------------------------------------------

BASE_MVA = 100
TOTAL_BUSES = 24
SLACK_BUS = 1

cargas_mw = [
    324, 291, 540, 222, 213, 408, 375, 513, 525, 585,
      0,   0, 795, 582, 951, 300,   0, 999, 543, 384,
      0,   0,   0,   0,
]

generadores_pmax = {
    1: 576, 2: 576, 7: 900, 13: 1773, 15: 645, 16: 465,
    18: 1200, 21: 1200, 22: 900, 23: 1980,
}

# Lineas EXISTENTES: (from, to, x, rateA)
lineas_datos = [
    (1, 2,  0.0139, 200), (1, 3,  0.2112, 220), (1, 5,  0.0845, 220),
    (2, 4,  0.1267, 220), (2, 6,  0.1920, 220), (3, 9,  0.1190, 220),
    (3,24,  0.0839, 600), (4, 9,  0.1037, 220), (5,10,  0.0883, 220),
    (6,10,  0.0605, 200), (7, 8,  0.0614, 220), (8, 9,  0.1651, 220),
    (8,10,  0.1651, 220), (9,11,  0.0839, 600), (9,12,  0.0839, 600),
    (10,11, 0.0839, 600), (10,12, 0.0839, 600), (11,13, 0.0476, 625),
    (11,14, 0.0418, 625), (12,13, 0.0476, 625), (12,23, 0.0966, 625),
    (13,23, 0.0865, 625), (14,16, 0.0389, 625), (15,16, 0.0173, 625),
    (15,21, 0.0490, 625), (15,21, 0.0490, 625), (15,24, 0.0519, 625),
    (16,17, 0.0259, 625), (16,19, 0.0231, 625), (17,18, 0.0144, 625),
    (17,22, 0.1053, 625), (18,21, 0.0259, 625), (18,21, 0.0259, 625),
    (19,20, 0.0396, 625), (19,20, 0.0396, 625), (20,23, 0.0216, 625),
    (20,23, 0.0216, 625), (21,22, 0.0678, 625),
]

# Lineas CANDIDATAS: (from, to, x, rateA, costo_en_unidades_monetarias)
# Vienen de mpc.ne_branch del archivo .m. La ultima columna es el costo.
candidatos = [
    ( 1,  2, 0.0139, 200,   3),
    ( 1,  3, 0.2112, 220,  55),
    ( 1,  5, 0.0845, 220,  22),
    ( 1,  8, 0.1344, 220,  35),  # conexion nueva
    ( 2,  4, 0.1267, 220,  33),
    ( 2,  6, 0.1920, 220,  50),
    ( 2,  8, 0.1267, 220,  33),  # conexion nueva
    ( 3,  9, 0.1190, 220,  31),
    ( 3, 24, 0.0839, 600,  50),
    ( 4,  9, 0.1037, 220,  27),
    ( 5, 10, 0.0883, 220,  23),
    ( 6,  7, 0.1920, 220,  50),  # conexion nueva (anti-isla del bus 7!)
    ( 6, 10, 0.0605, 200,  16),
    ( 7,  8, 0.0614, 220,  16),
    ( 8,  9, 0.1651, 220,  43),
    ( 8, 10, 0.1651, 220,  43),
    ( 9, 11, 0.0839, 600,  50),
    ( 9, 12, 0.0839, 600,  50),
    (10, 11, 0.0839, 600,  50),
    (10, 12, 0.0839, 600,  50),
    (11, 13, 0.0476, 625,  66),
    (11, 14, 0.0418, 625,  58),
    (12, 13, 0.0476, 625,  66),
    (12, 23, 0.0966, 625, 134),
    (13, 14, 0.0447, 625,  62),  # conexion nueva
    (13, 23, 0.0865, 625, 120),
    (14, 16, 0.0389, 625,  54),
    (14, 23, 0.0620, 625,  86),  # conexion nueva
    (15, 16, 0.0173, 625,  24),
    (15, 21, 0.0490, 625,  68),
    (15, 24, 0.0519, 625,  72),
    (16, 17, 0.0259, 625,  36),
    (16, 19, 0.0231, 625,  32),
    (16, 23, 0.0822, 625, 114),  # conexion nueva
    (17, 18, 0.0144, 625,  20),
    (17, 22, 0.1053, 625, 146),
    (18, 21, 0.0259, 625,  36),
    (19, 20, 0.0396, 625,  55),
    (19, 23, 0.0606, 625,  84),  # conexion nueva
    (20, 23, 0.0216, 625,  30),
    (21, 22, 0.0678, 625,  94),
]

# Contingencias del archivo (lineas existentes que se evaluan al caerse)
CONTINGENCIAS = [5, 10, 22]


# -----------------------------------------------------------------------------
# Funciones del flujo DC (las mismas)
# -----------------------------------------------------------------------------

factor = sum(cargas_mw) / sum(generadores_pmax.values())
generadores_pg = {b: pmax * factor for b, pmax in generadores_pmax.items()}

def construir_grafo(lineas):
    g = {b: [] for b in range(1, TOTAL_BUSES + 1)}
    for l in lineas:
        f, t = l[0], l[1]
        g[f].append(t); g[t].append(f)
    return g

def bfs(grafo, ini):
    vis = {ini}; cola = [ini]
    while cola:
        a = cola.pop(0)
        for v in grafo[a]:
            if v not in vis:
                vis.add(v); cola.append(v)
    return vis

def conectada(lineas):
    return len(bfs(construir_grafo(lineas), SLACK_BUS)) == TOTAL_BUSES

def flujo_dc(lineas):
    """Devuelve lista [(flujo_MW, rateA), ...] para cada linea."""
    n = TOTAL_BUSES
    P = np.zeros(n)
    for b, pg in generadores_pg.items(): P[b-1] += pg / BASE_MVA
    for i, pd in enumerate(cargas_mw):    P[i]   -= pd / BASE_MVA
    B = np.zeros((n, n))
    for l in lineas:
        f, t, x = l[0], l[1], l[2]
        b = 1.0/x
        B[f-1,f-1] += b; B[t-1,t-1] += b
        B[f-1,t-1] -= b; B[t-1,f-1] -= b
    idx = SLACK_BUS - 1
    keep = [i for i in range(n) if i != idx]
    theta = np.zeros(n)
    theta[keep] = np.linalg.solve(B[np.ix_(keep,keep)], P[keep])
    out = []
    for l in lineas:
        f, t, x, r = l[0], l[1], l[2], l[3]
        mw = (theta[f-1] - theta[t-1]) / x * BASE_MVA
        out.append((mw, r))
    return out


# -----------------------------------------------------------------------------
# Calculo de sobrecargas totales con un conjunto de candidatos construidos
# -----------------------------------------------------------------------------

def lineas_efectivas(construidos):
    """
    Devuelve la lista de lineas (existentes + candidatas construidas).
    'construidos' es una lista booleana del tamano de 'candidatos'.
    """
    extras = [candidatos[i] for i, ok in enumerate(construidos) if ok]
    return lineas_datos + extras

def sobrecarga_estado(construidos, contingencia=None):
    """
    Sobrecarga total (MW por encima de rateA) sumada sobre todas las lineas.
    Si 'contingencia' es un numero de linea EXISTENTE, esa linea se quita.
    Devuelve infinito si el sistema queda en isla (no se puede correr flujo).
    """
    activas = lineas_efectivas(construidos)
    if contingencia is not None:
        idx = contingencia - 1   # indice dentro de las EXISTENTES
        activas = [l for i, l in enumerate(activas) if i != idx]

    if not conectada(activas):
        return float("inf")

    flujos = flujo_dc(activas)
    sobr = 0.0
    for (mw, r) in flujos:
        if abs(mw) > r:
            sobr += abs(mw) - r
    return sobr

def sobrecarga_total(construidos):
    """Suma sobrecargas en (base) + (cada contingencia)."""
    total = sobrecarga_estado(construidos, None)
    for c in CONTINGENCIAS:
        total += sobrecarga_estado(construidos, c)
    return total


# -----------------------------------------------------------------------------
# HEURISTICA GREEDY: ir anadiendo el mejor candidato uno por uno
# -----------------------------------------------------------------------------

def expansion_greedy(max_iter=25):
    n_cand = len(candidatos)
    construidos = [False] * n_cand
    orden_construccion = []

    actual = sobrecarga_total(construidos)
    print(f"Sobrecarga inicial total: {actual:.1f} MW "
          f"(suma de base + {len(CONTINGENCIAS)} contingencias)")
    print()

    for iteracion in range(1, max_iter + 1):
        if actual < 1.0:
            print(f"  Convergencia alcanzada: sobrecarga total < 1 MW.")
            break

        mejor_idx = -1
        mejor_ratio = 0.0
        mejor_resultante = float("inf")

        # Evaluar cada candidato no construido
        for i in range(n_cand):
            if construidos[i]:
                continue
            construidos[i] = True
            nueva = sobrecarga_total(construidos)
            construidos[i] = False

            mejora = actual - nueva   # MW de sobrecarga evitada
            costo = candidatos[i][4]
            if mejora <= 0 or costo <= 0:
                continue

            ratio = mejora / costo    # MW evitados por unidad de costo
            if ratio > mejor_ratio:
                mejor_ratio = ratio
                mejor_idx = i
                mejor_resultante = nueva

        if mejor_idx < 0:
            print(f"  No hay candidato que reduzca la sobrecarga.")
            break

        # Construir el mejor
        construidos[mejor_idx] = True
        c = candidatos[mejor_idx]
        orden_construccion.append((iteracion, mejor_idx, c, actual, mejor_resultante))
        print(f"  Iter {iteracion:2d}: construir candidato #{mejor_idx+1}  "
              f"(linea {c[0]}-{c[1]}, costo={c[4]})")
        print(f"           sobrecarga {actual:8.1f} MW -> {mejor_resultante:8.1f} MW  "
              f"(reduccion: {actual - mejor_resultante:.1f} MW)")
        actual = mejor_resultante

    return construidos, orden_construccion


# -----------------------------------------------------------------------------
# Programa principal
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 70)
    print("  EXPANSION DE TRANSMISION - HEURISTICA GREEDY")
    print("=" * 70)
    print()

    # Sobrecarga inicial detallada (sin construir nada)
    print("Estado inicial del sistema (sin construir candidatos):")
    print("-" * 70)
    sin_construir = [False] * len(candidatos)
    print(f"  Sobrecarga en caso base                : "
          f"{sobrecarga_estado(sin_construir):.1f} MW")
    for c in CONTINGENCIAS:
        v = sobrecarga_estado(sin_construir, c)
        if v == float("inf"):
            print(f"  Sobrecarga en contingencia linea {c:2d}    : ISLA "
                  f"(sistema no conectado)")
        else:
            print(f"  Sobrecarga en contingencia linea {c:2d}    : {v:.1f} MW")
    print()

    # Correr el greedy
    print("Ejecutando heuristica greedy...")
    print("-" * 70)
    construidos, orden = expansion_greedy(max_iter=30)
    print()

    # Resumen final
    print("=" * 70)
    print("  PLAN DE EXPANSION OBTENIDO")
    print("=" * 70)

    construidos_idx = [i for i, b in enumerate(construidos) if b]
    costo_total = sum(candidatos[i][4] for i in construidos_idx)

    print(f"  Lineas a construir : {len(construidos_idx)}")
    print(f"  Costo total        : {costo_total} unidades")
    print()
    print("  Detalle de construcciones (en orden de eleccion):")
    for (it, idx, c, antes, despues) in orden:
        print(f"    #{idx+1:2d}  ({c[0]:2d}-{c[1]:2d})  costo={c[4]:3d}  "
              f"reduce sobrecarga de {antes:7.1f} a {despues:7.1f} MW")
    print()

    # Verificacion final
    print("Verificacion del sistema expandido:")
    print("-" * 70)
    print(f"  Sobrecarga en caso base                : "
          f"{sobrecarga_estado(construidos):.1f} MW")
    for c in CONTINGENCIAS:
        v = sobrecarga_estado(construidos, c)
        if v == float("inf"):
            print(f"  Sobrecarga en contingencia linea {c:2d}    : ISLA")
        else:
            print(f"  Sobrecarga en contingencia linea {c:2d}    : {v:.1f} MW")

    print()
    print("NOTA: esta es una solucion HEURISTICA, no necesariamente la optima")
    print("global. Para garantizar el optimo se requiere resolver el problema")
    print("como MILP con un solver (CBC/Gurobi via la libreria PuLP).")
