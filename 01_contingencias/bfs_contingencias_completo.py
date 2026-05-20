# =============================================================================
#  ANALISIS N-1 COMPLETO USANDO BFS
#  Caso: IEEE 24-bus (archivo case24IEEE_P_Glo_r.m)
#
#  QUE HACE ESTE SCRIPT:
#  ---------------------
#  Prueba UNA POR UNA las 38 lineas del sistema. Para cada linea:
#     1. La "saca" de la red (simula que se cayo).
#     2. Aplica BFS desde el bus 1 para ver hasta donde se puede llegar.
#     3. Si todos los buses siguen alcanzables -> la linea NO es critica.
#     4. Si algun bus queda aislado -> la linea SI es critica (lo reporta).
#
#  Al final imprime un resumen con todas las lineas criticas encontradas.
#
#  Esto se llama un "analisis N-1 completo" o "barrido N-1": se llama asi
#  porque revisa el efecto de perder 1 elemento (N-1) para CADA uno de
#  los N elementos del sistema.
# =============================================================================


# -----------------------------------------------------------------------------
# PASO 1: Lista de lineas (igual que en el script anterior)
# -----------------------------------------------------------------------------
# Cada elemento es una tupla (bus_origen, bus_destino).
# Las posiciones en la lista coinciden con la numeracion del archivo .m
# (linea 1 esta en la posicion 0, linea 2 en la posicion 1, etc.)

lineas = [
    (1, 2),    # linea 1
    (1, 3),    # linea 2
    (1, 5),    # linea 3
    (2, 4),    # linea 4
    (2, 6),    # linea 5
    (3, 9),    # linea 6
    (3, 24),   # linea 7
    (4, 9),    # linea 8
    (5, 10),   # linea 9
    (6, 10),   # linea 10
    (7, 8),    # linea 11
    (8, 9),    # linea 12
    (8, 10),   # linea 13
    (9, 11),   # linea 14
    (9, 12),   # linea 15
    (10, 11),  # linea 16
    (10, 12),  # linea 17
    (11, 13),  # linea 18
    (11, 14),  # linea 19
    (12, 13),  # linea 20
    (12, 23),  # linea 21
    (13, 23),  # linea 22
    (14, 16),  # linea 23
    (15, 16),  # linea 24
    (15, 21),  # linea 25
    (15, 21),  # linea 26 (paralela)
    (15, 24),  # linea 27
    (16, 17),  # linea 28
    (16, 19),  # linea 29
    (17, 18),  # linea 30
    (17, 22),  # linea 31
    (18, 21),  # linea 32
    (18, 21),  # linea 33 (paralela)
    (19, 20),  # linea 34
    (19, 20),  # linea 35 (paralela)
    (20, 23),  # linea 36
    (20, 23),  # linea 37 (paralela)
    (21, 22),  # linea 38
]

TOTAL_BUSES = 24


# -----------------------------------------------------------------------------
# PASO 2: Construir el grafo (mismo enfoque que antes)
# -----------------------------------------------------------------------------

def construir_grafo(lineas_activas):
    """
    A partir de una lista de lineas devuelve un diccionario:
        grafo[bus] = [lista de buses vecinos]
    """
    grafo = {}
    for bus in range(1, TOTAL_BUSES + 1):
        grafo[bus] = []

    for (origen, destino) in lineas_activas:
        grafo[origen].append(destino)
        grafo[destino].append(origen)

    return grafo


# -----------------------------------------------------------------------------
# PASO 3: BFS (Busqueda en Anchura)
# -----------------------------------------------------------------------------

def bfs(grafo, bus_inicial):
    """
    Devuelve el conjunto de buses alcanzables desde 'bus_inicial'.
    """
    visitados = set()
    cola = [bus_inicial]
    visitados.add(bus_inicial)

    while len(cola) > 0:
        bus_actual = cola.pop(0)
        for vecino in grafo[bus_actual]:
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(vecino)

    return visitados


# -----------------------------------------------------------------------------
# PASO 4: Probar una sola contingencia y devolver el resultado
# -----------------------------------------------------------------------------
# A diferencia del script anterior, aqui NO imprimimos directamente, sino
# que devolvemos los datos. Asi el bloque principal puede recolectar todos
# los resultados y mostrarlos ordenados al final.

def probar_contingencia(numero_linea):
    """
    Simula la caida de 'numero_linea' y devuelve un diccionario con:
        - 'linea': numero de linea
        - 'desde', 'hasta': buses que conectaba la linea
        - 'aislados': conjunto de buses que quedan aislados (vacio si nada)
        - 'critica': True/False segun si dejo buses aislados
    """
    indice = numero_linea - 1
    desde, hasta = lineas[indice]

    # Copia de las lineas sin la que se cae
    lineas_activas = lineas.copy()
    lineas_activas.pop(indice)

    # Construir el grafo y aplicar BFS desde el bus 1
    grafo = construir_grafo(lineas_activas)
    alcanzables = bfs(grafo, bus_inicial=1)

    # Calcular los buses aislados
    todos = set(range(1, TOTAL_BUSES + 1))
    aislados = todos - alcanzables

    return {
        "linea": numero_linea,
        "desde": desde,
        "hasta": hasta,
        "aislados": sorted(aislados),
        "critica": len(aislados) > 0,
    }


# -----------------------------------------------------------------------------
# PASO 5: Programa principal: barrido N-1 completo
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print()
    print("=" * 65)
    print("  ANALISIS N-1 COMPLETO   -   IEEE 24-bus")
    print("  Algoritmo: BFS desde el bus 1, para cada linea del sistema")
    print("=" * 65)
    print()

    # --- Prueba de control: red sin contingencias ---
    grafo_base = construir_grafo(lineas)
    base = bfs(grafo_base, bus_inicial=1)
    print(f"Red base (sin contingencias): {len(base)}/{TOTAL_BUSES} buses "
          f"alcanzables desde el bus 1.")
    if len(base) != TOTAL_BUSES:
        print("AVISO: la red base ya tiene buses aislados. Revisa los datos.")
    print()

    # --- Barrido: probamos las 38 lineas ---
    print("Probando todas las lineas, una por una...")
    print("-" * 65)

    resultados = []
    for num in range(1, len(lineas) + 1):
        r = probar_contingencia(num)
        resultados.append(r)

        # Imprime una linea corta por cada caso, con un simbolo claro
        if r["critica"]:
            simbolo = "[X]"   # critica
        else:
            simbolo = "[ ]"   # no critica
        print(f"  {simbolo} Linea {r['linea']:2d}  "
              f"({r['desde']:2d}-{r['hasta']:2d})  ", end="")
        if r["critica"]:
            print(f"-> Deja aislados: {r['aislados']}")
        else:
            print("-> red sigue conectada")

    # --- Resumen final: solo las lineas criticas ---
    criticas = [r for r in resultados if r["critica"]]

    print()
    print("=" * 65)
    print("  RESUMEN")
    print("=" * 65)
    print(f"Lineas analizadas    : {len(resultados)}")
    print(f"Lineas no criticas   : {len(resultados) - len(criticas)}")
    print(f"Lineas criticas      : {len(criticas)}")
    print()

    if len(criticas) == 0:
        print("Resultado: la red CUMPLE el criterio N-1 de conectividad.")
        print("Es decir, no existe ninguna linea cuya unica caida deje")
        print("buses aislados. Cada bus tiene al menos un camino alternativo.")
    else:
        print("Lineas criticas encontradas:")
        for r in criticas:
            print(f"  - Linea {r['linea']:2d} ({r['desde']}-{r['hasta']}): "
                  f"deja aislados {r['aislados']}")
        print()
        print("Estas lineas son puntos debiles del sistema:")
        print("  - Su perdida deja al menos un bus desconectado.")
        print("  - Habria que reforzar la red anadiendo una linea nueva")
        print("    de las candidatas que aparecen en mpc.ne_branch.")

    print()
    print("Analisis terminado.")
