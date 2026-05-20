# =============================================================================
#  ANALISIS DE CONTINGENCIAS N-1 USANDO BFS
#  Caso: IEEE 24-bus (archivo case24IEEE_P_Glo_r.m)
#
#  OBJETIVO DEL SCRIPT:
#  --------------------
#  Verificar si la red electrica sigue CONECTADA cuando se cae una linea
#  importante (linea 5, 10 o 22). Si despues de quitar la linea hay buses
#  que ya no se pueden alcanzar, esos buses forman una "isla electrica"
#  (se quedaron sin conexion al resto).
#
#  Lo hacemos con un algoritmo llamado BFS (Breadth-First Search),
#  que en espanol seria "Busqueda en Anchura".
#
#  COMO LEER ESTE SCRIPT:
#  ----------------------
#  Lee de arriba hacia abajo. Cada bloque tiene un comentario que explica
#  que hace. Si nunca has programado en Python, no te preocupes: lo unico
#  que necesitas saber es:
#    - "#" al inicio de una linea es un comentario (Python lo ignora).
#    - Las listas se escriben con corchetes: [1, 2, 3]
#    - Los diccionarios se escriben con llaves: {clave: valor}
#    - "def nombre():" define una funcion (un bloque de codigo reutilizable).
# =============================================================================


# -----------------------------------------------------------------------------
# PASO 1: Definir las lineas (branches) de la red
# -----------------------------------------------------------------------------
# Cada linea conecta dos buses. La copiamos tal cual del archivo .m, en el
# mismo orden, para que la "linea 5" del script sea la misma que la del archivo.
#
# Formato de cada elemento: (bus_origen, bus_destino)
#
# IMPORTANTE: en Python las listas empiezan en 0, pero en MATPOWER las
# lineas se cuentan desde 1. Mas abajo nos encargamos de eso.

lineas = [
    (1, 2),    # linea 1
    (1, 3),    # linea 2
    (1, 5),    # linea 3
    (2, 4),    # linea 4
    (2, 6),    # linea 5  <-- contingencia
    (3, 9),    # linea 6
    (3, 24),   # linea 7
    (4, 9),    # linea 8
    (5, 10),   # linea 9
    (6, 10),   # linea 10 <-- contingencia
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
    (13, 23),  # linea 22 <-- contingencia
    (14, 16),  # linea 23
    (15, 16),  # linea 24
    (15, 21),  # linea 25
    (15, 21),  # linea 26 (linea paralela, igual a la 25)
    (15, 24),  # linea 27
    (16, 17),  # linea 28
    (16, 19),  # linea 29
    (17, 18),  # linea 30
    (17, 22),  # linea 31
    (18, 21),  # linea 32
    (18, 21),  # linea 33 (linea paralela)
    (19, 20),  # linea 34
    (19, 20),  # linea 35 (linea paralela)
    (20, 23),  # linea 36
    (20, 23),  # linea 37 (linea paralela)
    (21, 22),  # linea 38
]

# Total de buses del caso IEEE 24
TOTAL_BUSES = 24

# Lineas que vamos a analizar como contingencias N-1
# (vienen de mpc.N1contingency = [5; 10; 22;] en el archivo)
CONTINGENCIAS = [5, 10, 22]


# -----------------------------------------------------------------------------
# PASO 2: Construir el "grafo" de la red
# -----------------------------------------------------------------------------
# Un grafo es solo una forma de representar conexiones. Lo guardamos como un
# diccionario donde:
#    clave  = numero de bus
#    valor  = lista de buses vecinos (con los que tiene una linea directa)
#
# Ejemplo: si el bus 1 esta conectado a los buses 2, 3 y 5, tendremos:
#    grafo[1] = [2, 3, 5]

def construir_grafo(lineas_activas):
    """
    Recibe una lista de lineas activas y devuelve el grafo de la red.
    """
    grafo = {}

    # Inicializamos cada bus con una lista vacia de vecinos
    for bus in range(1, TOTAL_BUSES + 1):
        grafo[bus] = []

    # Recorremos cada linea y registramos la conexion en AMBOS sentidos
    # (porque la electricidad fluye en los dos sentidos, no es una calle de
    # un solo sentido)
    for (origen, destino) in lineas_activas:
        grafo[origen].append(destino)
        grafo[destino].append(origen)

    return grafo


# -----------------------------------------------------------------------------
# PASO 3: El algoritmo BFS (Busqueda en Anchura)
# -----------------------------------------------------------------------------
# Idea simple:
#   1. Empiezas en un bus (el "bus inicial").
#   2. Lo marcas como "visitado".
#   3. Vas a sus vecinos directos, los marcas como visitados.
#   4. Luego vas a los vecinos de esos, y asi sucesivamente.
#   5. Cuando ya no hay mas buses nuevos que visitar, terminas.
#
# Al final, todos los buses que NO marcaste son los que estan en una isla
# (no se puede llegar a ellos desde el bus inicial).

def bfs(grafo, bus_inicial):
    """
    Recorre el grafo desde 'bus_inicial' usando BFS.
    Devuelve un conjunto con todos los buses que se pueden alcanzar.
    """
    visitados = set()       # Aqui guardamos los buses ya visitados
    cola = [bus_inicial]    # La "cola" de buses por visitar (estilo fila del banco)

    visitados.add(bus_inicial)

    # Mientras quede algo en la cola, seguimos
    while len(cola) > 0:
        # Sacamos el PRIMER bus de la cola (esto es lo que hace que sea BFS:
        # FIFO = first in, first out)
        bus_actual = cola.pop(0)

        # Miramos a todos los vecinos del bus actual
        for vecino in grafo[bus_actual]:
            # Si no lo habiamos visitado todavia, lo marcamos y lo encolamos
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(vecino)

    return visitados


# -----------------------------------------------------------------------------
# PASO 4: Analizar una contingencia (quitar una linea y comprobar)
# -----------------------------------------------------------------------------

def analizar_contingencia(numero_linea):
    """
    Simula que se cae la linea 'numero_linea' y comprueba si la red sigue
    conectada (todos los buses alcanzables desde el bus 1).
    """
    # Recordatorio: el usuario habla de "linea 5", pero en Python la lista
    # empieza en indice 0. Por eso restamos 1.
    indice = numero_linea - 1
    linea_caida = lineas[indice]

    print("=" * 60)
    print(f"CONTINGENCIA: cae la linea {numero_linea}  "
          f"(conecta los buses {linea_caida[0]} y {linea_caida[1]})")
    print("=" * 60)

    # Hacemos una copia de la lista de lineas y quitamos la que se cae
    lineas_activas = lineas.copy()
    lineas_activas.pop(indice)

    # Construimos el grafo SIN esa linea
    grafo = construir_grafo(lineas_activas)

    # Aplicamos BFS desde el bus 1
    alcanzables = bfs(grafo, bus_inicial=1)

    # Todos los buses de la red
    todos_los_buses = set(range(1, TOTAL_BUSES + 1))

    # Los que NO se alcanzaron son los que quedaron en una isla
    aislados = todos_los_buses - alcanzables

    # Mostramos el resultado
    if len(aislados) == 0:
        print(f"OK -> La red sigue conectada. Los {TOTAL_BUSES} buses son "
              f"alcanzables desde el bus 1.")
        print("     Esta linea NO es critica para la conectividad.")
    else:
        print(f"ALERTA -> {len(aislados)} bus(es) quedaron aislados:")
        print(f"          {sorted(aislados)}")
        print("          Esta linea SI es critica: su perdida deja una isla.")

    print()  # linea en blanco para separar


# -----------------------------------------------------------------------------
# PASO 5: Punto de entrada del programa
# -----------------------------------------------------------------------------
# Esto es lo que se ejecuta cuando corres el script con: python bfs_contingencias.py

if __name__ == "__main__":
    print()
    print("ANALISIS DE CONTINGENCIAS N-1  -  IEEE 24-bus")
    print("Algoritmo: BFS (Busqueda en Anchura) desde el bus 1")
    print()

    # Primero verificamos que la red SIN contingencias este conectada
    # (es como una prueba de control para saber que todo funciona bien)
    print("Prueba inicial: red completa, sin lineas caidas")
    print("-" * 60)
    grafo_base = construir_grafo(lineas)
    alcanzables_base = bfs(grafo_base, bus_inicial=1)
    if len(alcanzables_base) == TOTAL_BUSES:
        print(f"OK -> Los {TOTAL_BUSES} buses estan conectados. "
              f"La red base esta bien.")
    else:
        print(f"AVISO -> Solo se alcanzan {len(alcanzables_base)} buses "
              f"en la red base. Revisa los datos.")
    print()

    # Ahora analizamos cada contingencia de la lista
    for num in CONTINGENCIAS:
        analizar_contingencia(num)

    print("Analisis terminado.")
