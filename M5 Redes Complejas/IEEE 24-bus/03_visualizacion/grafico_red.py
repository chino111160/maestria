# Script to visualize the IEEE 24-bus network topology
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

# Create the graph
G = nx.Graph()
G.add_edges_from(lineas)

# Draw the graph
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(G, seed=42)  # positions for all nodes
nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=500, font_size=10, font_weight='bold', edge_color='gray')
plt.title('Topología de la Red IEEE 24-bus')
plt.axis('off')
plt.savefig('topologia_red.png', dpi=300, bbox_inches='tight')
# plt.show()  # Commented out to avoid GUI issues in headless environments