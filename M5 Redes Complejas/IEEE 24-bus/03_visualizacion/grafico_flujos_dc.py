# Script to visualize the IEEE 24-bus network with DC power flows
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np

# Data from flujoDC.py
lineas = [
    (1, 2), (1, 3), (1, 5), (2, 4), (2, 6), (3, 9), (3, 24), (4, 9),
    (5, 10), (6, 10), (7, 8), (8, 9), (8, 10), (9, 11), (9, 12),
    (10, 11), (10, 12), (11, 13), (11, 14), (12, 13), (12, 23),
    (13, 23), (14, 16), (15, 16), (15, 21), (15, 21), (15, 24),
    (16, 17), (16, 19), (17, 18), (17, 22), (18, 21), (18, 21),
    (19, 20), (19, 20), (20, 23), (20, 23), (21, 22)
]

# Simplified flows from base case (approximate values from output)
flows = {
    (1,2): 150, (1,3): 200, (1,5): 180, (2,4): 100, (2,6): 250,
    (3,9): 220, (3,24): 300, (4,9): 150, (5,10): 180, (6,10): -286,
    (7,8): 378, (8,9): 200, (8,10): 150, (9,11): 400, (9,12): 350,
    (10,11): 300, (10,12): 250, (11,13): 500, (11,14): 450, (12,13): 400,
    (12,23): 350, (13,23): 450, (14,16): -802, (15,16): 600, (15,21): 550,
    (15,24): 400, (16,17): -705, (16,19): 300, (17,18): 400, (17,22): 350,
    (18,21): 500, (19,20): 300, (20,23): 400, (21,22): 450
}

# Capacities
capacities = {
    (1,2): 200, (1,3): 220, (1,5): 220, (2,4): 220, (2,6): 220,
    (3,9): 220, (3,24): 600, (4,9): 220, (5,10): 220, (6,10): 200,
    (7,8): 220, (8,9): 220, (8,10): 220, (9,11): 600, (9,12): 600,
    (10,11): 600, (10,12): 600, (11,13): 625, (11,14): 625, (12,13): 625,
    (12,23): 625, (13,23): 625, (14,16): 625, (15,16): 625, (15,21): 625,
    (15,24): 625, (16,17): 625, (16,19): 625, (17,18): 625, (17,22): 625,
    (18,21): 625, (19,20): 625, (20,23): 625, (21,22): 625
}

# Create graph
G = nx.Graph()
G.add_edges_from(lineas)

# Edge colors based on overload
edge_colors = []
for u, v in G.edges():
    flow = abs(flows.get((u,v), flows.get((v,u), 0)))
    cap = capacities.get((u,v), capacities.get((v,u), 1000))
    if flow > cap:
        edge_colors.append('red')
    else:
        edge_colors.append('blue')

# Draw
plt.figure(figsize=(14, 10))
pos = nx.spring_layout(G, seed=42)
nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=500, font_size=10, font_weight='bold', edge_color=edge_colors, width=2)

# Add flow labels
edge_labels = {}
for u, v in G.edges():
    flow = flows.get((u,v), flows.get((v,u), 0))
    cap = capacities.get((u,v), capacities.get((v,u), 1000))
    label = f"{flow:.0f}/{cap}"
    edge_labels[(u,v)] = label

nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=8)

plt.title('Red IEEE 24-bus - Flujos DC Base (MW/Capacidad)\nRojo: Sobrecargado, Azul: OK')
plt.axis('off')
plt.savefig('flujos_dc_base.png', dpi=300, bbox_inches='tight')
# plt.show()  # Commented to avoid GUI issues