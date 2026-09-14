# =============================================================================
#  ANALISIS DE CENTRALIDAD Y CONECTIVIDAD  -  IEEE 24-bus
#
#  Este script implementa desde cero, sin librerias externas, tres metricas
#  clave de redes complejas:
#
#  1. CONECTIVIDAD
#     - Componentes conexas (usando BFS exhaustivo sobre todos los nodos)
#     - Tamano de la Componente Gigante Conexa (GCC)
#
#  2. CENTRALIDAD DE CERCANIA (Closeness Centrality)
#     Para cada nodo u:
#
#         C(u) = (n - 1) / sum_{v != u} dist(u, v)
#
#     Donde dist(u,v) es el numero de saltos (hops) del camino mas corto
#     entre u y v, calculado con BFS.
#     Interpretacion: un nodo con alta cercania esta a pocos pasos del
#     resto de la red. En la red electrica, identifica buses desde donde
#     se puede redistribuir energia rapidamente a cualquier punto.
#
#  3. CENTRALIDAD DE INTERMEDIACION (Betweenness Centrality)
#     Para cada nodo u:
#
#         B(u) = sum_{s!=u!=t} [ sigma(s,t|u) / sigma(s,t) ]
#
#     Donde sigma(s,t) = numero total de caminos minimos de s a t,
#     y sigma(s,t|u) = los que pasan por u.
#     Implementada con el ALGORITMO DE BRANDES (2001), que obtiene la
#     intermediacion de TODOS los nodos en una sola pasada O(V * E).
#     Interpretacion: un nodo con alta intermediacion es un "cuello de
#     botella". Si cae, desconecta o alarga los caminos entre muchos pares.
#     En la red electrica: los buses mas criticos ante fallas.
#
#  COMPARACION:
#     Corremos las tres metricas sobre la RED ORIGINAL y la RED EXPANDIDA
#     (con las 8 lineas del plan greedy). Asi vemos como la expansion
#     redistribuye la criticidad de los buses.
#
#  REQUIERE: Python 3 estandar (solo collections.deque, sin numpy ni pulp)
# =============================================================================

from collections import deque

# -----------------------------------------------------------------------------
# DATOS DE LA RED  (mismos que en los scripts anteriores)
# -----------------------------------------------------------------------------

TOTAL_BUSES = 24

# Lineas existentes: (from, to)  -- solo necesitamos la topologia aqui
lineas_existentes = [
    (1, 2),  (1, 3),  (1, 5),  (2, 4),  (2, 6),  (3, 9),  (3,24),
    (4, 9),  (5,10),  (6,10),  (7, 8),  (8, 9),  (8,10),  (9,11),
    (9,12), (10,11), (10,12), (11,13), (11,14), (12,13), (12,23),
    (13,23),(14,16), (15,16), (15,21), (15,21), (15,24), (16,17),
    (16,19),(17,18), (17,22), (18,21), (18,21), (19,20), (19,20),
    (20,23),(20,23), (21,22),
]

# Las 8 lineas que el greedy decidio construir
lineas_greedy = [
    (7, 8), (6,10), (14,16), (16,17), (6, 7), (2, 6), (5,10), (20,23),
]


# -----------------------------------------------------------------------------
# CONSTRUCCION DEL GRAFO (lista de adyacencia)
# -----------------------------------------------------------------------------

def construir_grafo(aristas):
    """
    Recibe una lista de tuplas (u, v) y devuelve un diccionario
    { nodo: [vecinos] } para los 24 buses del sistema.
    Las aristas son no dirigidas (se agregan en ambas direcciones).
    """
    grafo = {b: [] for b in range(1, TOTAL_BUSES + 1)}
    for (u, v) in aristas:
        grafo[u].append(v)
        grafo[v].append(u)
    return grafo


# =============================================================================
# 1. CONECTIVIDAD
# =============================================================================

def bfs_componente(grafo, nodo_inicio):
    """
    BFS desde nodo_inicio. Devuelve el conjunto de todos los nodos
    alcanzables (su componente conexa).
    """
    visitados = {nodo_inicio}
    cola = deque([nodo_inicio])
    while cola:
        actual = cola.popleft()
        for vecino in grafo[actual]:
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(vecino)
    return visitados


def analizar_conectividad(grafo):
    """
    Encuentra todas las componentes conexas del grafo lanzando BFS
    repetidamente desde nodos aun no visitados.
    Devuelve la lista de componentes ordenada de mayor a menor tamano.
    """
    pendientes = set(grafo.keys())
    componentes = []

    while pendientes:
        semilla = next(iter(pendientes))        # cualquier nodo no visitado
        componente = bfs_componente(grafo, semilla)
        componentes.append(componente)
        pendientes -= componente                # marcarlos como procesados

    componentes.sort(key=len, reverse=True)
    return componentes


# =============================================================================
# 2. CENTRALIDAD DE CERCANIA (BFS con distancias)
# =============================================================================

def bfs_distancias(grafo, origen):
    """
    BFS desde 'origen' que guarda la distancia (en saltos) a cada nodo.
    Devuelve un diccionario { nodo: distancia }.
    Solo incluye los nodos alcanzables desde 'origen'.
    """
    distancias = {origen: 0}
    cola = deque([origen])
    while cola:
        actual = cola.popleft()
        for vecino in grafo[actual]:
            if vecino not in distancias:
                distancias[vecino] = distancias[actual] + 1
                cola.append(vecino)
    return distancias


def calcular_closeness(grafo):
    """
    Calcula la centralidad de cercania para cada nodo usando la formula
    normalizada por el tamano de la componente alcanzable:

        C(u) = (|comp| - 1)^2 / [(n - 1) * sum_v dist(u,v)]

    El factor (|comp|-1)/(n-1) penaliza los nodos que solo alcanzan una
    fraccion de la red (util si hubiera islas). Para una red conexa,
    ambas formulas son equivalentes.
    """
    n = len(grafo)
    closeness = {}
    for u in grafo:
        distancias = bfs_distancias(grafo, u)
        alcanzados = len(distancias) - 1        # excluye al propio nodo u
        suma_dist  = sum(distancias.values())   # distancia total acumulada
        if suma_dist == 0 or alcanzados == 0:
            closeness[u] = 0.0
        else:
            # Normalizacion de Wasserman & Faust para grafos potencialmente
            # desconectados: penaliza proporcionalmente si no llega a todos.
            closeness[u] = (alcanzados ** 2) / ((n - 1) * suma_dist)
    return closeness


# =============================================================================
# 3. CENTRALIDAD DE INTERMEDIACION  -  Algoritmo de Brandes (2001)
# =============================================================================
#
# Idea clave: en vez de contar explicitamente todos los O(V^2) pares (s,t),
# Brandes acumula la "dependencia par" de cada nodo en una pasada reversa
# del arbol BFS.
#
# Para cada fuente s:
#   FASE 1 (BFS hacia adelante):
#     - dist[v]  = distancia minima s -> v
#     - sigma[v] = numero de caminos minimos s -> v
#     - pred[v]  = lista de predecesores de v en el arbol BFS
#     - pila     = nodos en orden de descubrimiento (para la fase 2)
#
#   FASE 2 (acumulacion hacia atras, desde las hojas hasta s):
#     Para cada w en orden inverso al descubrimiento:
#       Para cada v en pred[w]:
#         delta[v] += (sigma[v] / sigma[w]) * (1 + delta[w])
#     Betweenness[w] += delta[w]   (para w != s)
#
# Al final, para grafos no dirigidos se divide entre 2 (cada par se conto
# dos veces: una con s=u y otra con s=v).
# =============================================================================

def calcular_betweenness(grafo):
    """
    Algoritmo de Brandes para betweenness centrality.
    Complejidad: O(V * E) en grafos no ponderados.
    Devuelve un diccionario { nodo: betweenness_normalizada }.
    """
    nodos = list(grafo.keys())
    n = len(nodos)
    betweenness = {v: 0.0 for v in nodos}

    for s in nodos:
        # ---- Inicializacion ----
        pila   = []                        # nodos en orden de descubrimiento
        pred   = {v: [] for v in nodos}    # predecesores en el arbol BFS
        sigma  = {v: 0   for v in nodos}   # numero de caminos minimos desde s
        dist   = {v: -1  for v in nodos}   # distancia desde s (-1 = no visto)
        delta  = {v: 0.0 for v in nodos}   # dependencia par acumulada

        sigma[s] = 1
        dist[s]  = 0
        cola = deque([s])

        # ---- FASE 1: BFS hacia adelante ----
        while cola:
            v = cola.popleft()
            pila.append(v)
            for w in grafo[v]:
                # Primera vez que alcanzamos w?
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    cola.append(w)
                # Estamos en un camino minimo hacia w?
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    pred[w].append(v)

        # ---- FASE 2: acumulacion hacia atras (de hojas a raiz) ----
        while pila:
            w = pila.pop()                  # orden inverso = hojas primero
            for v in pred[w]:
                # Contribucion de w a la dependencia de v
                delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                betweenness[w] += delta[w]

    # Para grafos no dirigidos cada par (s,t) se proceso dos veces
    for v in betweenness:
        betweenness[v] /= 2.0

    # Normalizacion: dividimos por el maximo numero de pares posibles
    # (n-1)(n-2)/2 para que el valor quede en [0, 1]
    max_pares = (n - 1) * (n - 2) / 2.0
    if max_pares > 0:
        for v in betweenness:
            betweenness[v] /= max_pares

    return betweenness


# =============================================================================
# UTILIDADES DE REPORTE
# =============================================================================

def imprimir_ranking(metrica_dict, nombre, top=10):
    """Imprime el ranking de los 'top' nodos con mayor valor de la metrica."""
    ranking = sorted(metrica_dict.items(), key=lambda x: x[1], reverse=True)
    print(f"  Top {top} por {nombre}:")
    print(f"  {'Rank':>5} {'Bus':>5} {'Valor':>10}")
    print("  " + "-" * 25)
    for i, (bus, val) in enumerate(ranking[:top], 1):
        print(f"  {i:>5} {bus:>5} {val:>10.4f}")
    print()


def comparar_metricas(close_orig, close_exp, bet_orig, bet_exp):
    """
    Muestra lado a lado los cambios de centralidad entre la red original
    y la red expandida. Util para interpretar el impacto de la expansion.
    """
    print("  Comparacion de centralidad (original vs expandida)")
    print(f"  {'Bus':>5}  {'Close_orig':>12} {'Close_exp':>12}"
          f"  {'Bet_orig':>10} {'Bet_exp':>10}  {'Cambio_bet':>12}")
    print("  " + "-" * 72)
    buses = sorted(close_orig.keys())
    for b in buses:
        co = close_orig[b];  ce = close_exp[b]
        bo = bet_orig[b];    be = bet_exp[b]
        delta_b = be - bo
        marca = " <-- sube" if delta_b >  0.002 else \
                " <-- baja" if delta_b < -0.002 else ""
        print(f"  {b:>5}  {co:>12.4f} {ce:>12.4f}"
              f"  {bo:>10.4f} {be:>10.4f}  {delta_b:>+12.4f}{marca}")
    print()


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================

if __name__ == "__main__":

    # Construir los dos grafos
    grafo_orig = construir_grafo(lineas_existentes)
    grafo_exp  = construir_grafo(lineas_existentes + lineas_greedy)

    print()
    print("=" * 70)
    print("  ANALISIS DE CENTRALIDAD Y CONECTIVIDAD  -  IEEE 24-bus")
    print("=" * 70)

    # ------------------------------------------------------------------
    # 1. CONECTIVIDAD
    # ------------------------------------------------------------------
    print()
    print("1. CONECTIVIDAD")
    print("-" * 70)

    for nombre, grafo in [("Red original", grafo_orig),
                           ("Red expandida", grafo_exp)]:
        componentes = analizar_conectividad(grafo)
        gcc = componentes[0]
        print(f"  {nombre}:")
        print(f"    Numero de componentes conexas : {len(componentes)}")
        print(f"    Tamano de la GCC              : {len(gcc)} buses "
              f"({len(gcc)/TOTAL_BUSES*100:.0f}%)")
        if len(componentes) > 1:
            print(f"    Componentes aisladas: "
                  + ", ".join(str(c) for c in componentes[1:]))
        else:
            print(f"    La red es totalmente conexa.")
        print()

    # ------------------------------------------------------------------
    # 2. CENTRALIDAD DE CERCANIA
    # ------------------------------------------------------------------
    print("2. CENTRALIDAD DE CERCANIA (Closeness Centrality)")
    print("-" * 70)
    print("  Interpretacion: valor mas alto = bus mas 'central' en distancia")
    print("  (puede redistribuir energia a cualquier nodo en pocos saltos)")
    print()

    close_orig = calcular_closeness(grafo_orig)
    close_exp  = calcular_closeness(grafo_exp)

    print("  [Red original]")
    imprimir_ranking(close_orig, "Closeness (original)")
    print("  [Red expandida]")
    imprimir_ranking(close_exp, "Closeness (expandida)")

    # ------------------------------------------------------------------
    # 3. CENTRALIDAD DE INTERMEDIACION (Brandes)
    # ------------------------------------------------------------------
    print("3. CENTRALIDAD DE INTERMEDIACION (Betweenness - Algoritmo de Brandes)")
    print("-" * 70)
    print("  Interpretacion: valor mas alto = bus por el que pasan mas")
    print("  caminos minimos. Si cae, desconecta o alarga muchas rutas.")
    print()

    print("  Calculando para red original...  ", end="", flush=True)
    bet_orig = calcular_betweenness(grafo_orig)
    print("listo.")

    print("  Calculando para red expandida... ", end="", flush=True)
    bet_exp = calcular_betweenness(grafo_exp)
    print("listo.")
    print()

    print("  [Red original]")
    imprimir_ranking(bet_orig, "Betweenness (original)")
    print("  [Red expandida]")
    imprimir_ranking(bet_exp, "Betweenness (expandida)")

    # ------------------------------------------------------------------
    # 4. COMPARACION COMPLETA: impacto de la expansion en centralidad
    # ------------------------------------------------------------------
    print("4. IMPACTO DE LA EXPANSION EN LA CENTRALIDAD (todos los buses)")
    print("-" * 70)
    comparar_metricas(close_orig, close_exp, bet_orig, bet_exp)

    # ------------------------------------------------------------------
    # 5. RESUMEN EJECUTIVO
    # ------------------------------------------------------------------
    print("5. RESUMEN EJECUTIVO")
    print("-" * 70)

    top_close_orig = max(close_orig, key=close_orig.get)
    top_close_exp  = max(close_exp,  key=close_exp.get)
    top_bet_orig   = max(bet_orig,   key=bet_orig.get)
    top_bet_exp    = max(bet_exp,    key=bet_exp.get)

    print(f"  Bus mas central por CERCANIA:")
    print(f"    Original  -> Bus {top_close_orig}  "
          f"(C = {close_orig[top_close_orig]:.4f})")
    print(f"    Expandida -> Bus {top_close_exp}  "
          f"(C = {close_exp[top_close_exp]:.4f})")
    print()
    print(f"  Bus mas critico por INTERMEDIACION:")
    print(f"    Original  -> Bus {top_bet_orig}  "
          f"(B = {bet_orig[top_bet_orig]:.4f})")
    print(f"    Expandida -> Bus {top_bet_exp}  "
          f"(B = {bet_exp[top_bet_exp]:.4f})")
    print()

    # Detectar buses cuya intermediacion cambio mas del 20% relativo
    print("  Buses con mayor cambio de intermediacion tras la expansion:")
    cambios = []
    for b in bet_orig:
        if bet_orig[b] > 1e-6:
            cambio_rel = (bet_exp[b] - bet_orig[b]) / bet_orig[b] * 100
            cambios.append((b, bet_orig[b], bet_exp[b], cambio_rel))
    cambios.sort(key=lambda x: abs(x[3]), reverse=True)
    print(f"  {'Bus':>5}  {'Bet_orig':>10} {'Bet_exp':>10}  {'Cambio %':>10}")
    print("  " + "-" * 42)
    for (b, bo, be, cp) in cambios[:8]:
        signo = "baja" if cp < 0 else "sube"
        print(f"  {b:>5}  {bo:>10.4f} {be:>10.4f}  {cp:>+9.1f}%  ({signo})")

    print()
    print("Analisis terminado.")
    print()
    print("NOTA METODOLOGICA:")
    print("  - El grafo es NO PONDERADO (cada linea = 1 salto).")
    print("  - Lineas paralelas (ej: 15-21 doble circuito) no reducen la")
    print("    distancia topologica pero si aumentan la capacidad de flujo.")
    print("  - Para redes ponderadas por impedancia o capacidad, se usaria")
    print("    Dijkstra en lugar de BFS para calcular distancias.")
