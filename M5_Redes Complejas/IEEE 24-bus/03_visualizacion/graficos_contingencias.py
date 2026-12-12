# Script to visualize the IEEE 24-bus network contingencies
import networkx as nx
import matplotlib.pyplot as plt

# Data from fallasElectricas.py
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

TOTAL_BUSES = 24
CONTINGENCIAS = [5, 10, 22]

def construir_grafo(lineas_activas):
    grafo = {}
    for bus in range(1, TOTAL_BUSES + 1):
        grafo[bus] = []
    for (origen, destino) in lineas_activas:
        grafo[origen].append(destino)
        grafo[destino].append(origen)
    return grafo

def bfs(grafo, bus_inicial):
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

# Plot for each contingency
for num in CONTINGENCIAS:
    indice = num - 1
    linea_caida = lineas[indice]
    lineas_activas = lineas.copy()
    lineas_activas.pop(indice)
    grafo = construir_grafo(lineas_activas)
    alcanzables = bfs(grafo, bus_inicial=1)
    todos_los_buses = set(range(1, TOTAL_BUSES + 1))
    aislados = todos_los_buses - alcanzables

    # Create graph
    G = nx.Graph()
    G.add_edges_from(lineas_activas)

    # Node colors: green for reachable, red for isolated
    node_colors = []
    for node in G.nodes():
        if node in alcanzables:
            node_colors.append('lightgreen')
        else:
            node_colors.append('red')

    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_color=node_colors, node_size=500, font_size=10, font_weight='bold', edge_color='gray')
    plt.title(f'Contingencia: Línea {num} caída (conecta buses {linea_caida[0]} y {linea_caida[1]})\nBuses aislados: {sorted(aislados) if aislados else "Ninguno"}')
    plt.axis('off')
    plt.savefig(f'contingencia_linea_{num}.png', dpi=300, bbox_inches='tight')
    plt.close()

print("Gráficos generados para las contingencias.")