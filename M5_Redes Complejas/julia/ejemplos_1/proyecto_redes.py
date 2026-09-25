"""
PROYECTO: Detección de Anomalías en Redes Métricas de Centralidad en Grafos
Autor: Estudiante
Dataset: IoT-23 (Stratosphere Laboratory)
"""

import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import random
import os
from collections import Counter

# Configuración para reproducibilidad
random.seed(42)
np.random.seed(42)

# =============================================
# 1. RUTA DEL DATASET (CAMBIAR SEGÚN TU PC)
# =============================================
ruta_dataset = r"C:\Users\chino\Documents\maestria\m5rc\Nueva carpeta"

# Buscar automáticamente archivos válidos en la carpeta
archivos_encontrados = []
for archivo in os.listdir(ruta_dataset):
    if archivo.endswith('.binetflow') or archivo.endswith('.csv') or archivo.endswith('.pcap'):
        archivos_encontrados.append(archivo)

print(f"📂 Archivos encontrados en la carpeta: {archivos_encontrados}")

if len(archivos_encontrados) == 0:
    print("❌ No se encontraron archivos .binetflow, .csv o .pcap en la carpeta.")
    print("⚠️ Usando grafo de ejemplo (red corporativa de 20 nodos) para demostración.")
    usar_dataset_real = False
else:
    usar_dataset_real = True
    archivo_dataset = os.path.join(ruta_dataset, archivos_encontrados[0])
    print(f"✅ Usando dataset: {archivo_dataset}")

# =============================================
# 2. FUNCIÓN PARA CONSTRUIR GRAFO DESDE DATASET REAL
# =============================================
def construir_grafo_desde_iot23(ruta_archivo):
    """Construye un grafo NetworkX a partir de un archivo .binetflow o .csv del dataset IoT-23"""
    
    # Intentar leer el archivo (diferentes formatos)
    try:
        # Primero intentar como binetflow (tab-separated)
        df = pd.read_csv(ruta_archivo, sep='\t', low_memory=False)
        print("   Formato detectado: TSV (binetflow)")
    except:
        try:
            # Luego como CSV normal
            df = pd.read_csv(ruta_archivo, low_memory=False)
            print("   Formato detectado: CSV")
        except:
            print("   No se pudo leer el archivo como CSV/TSV")
            return None
    
    # Identificar columnas de IP origen y destino
    col_origen = None
    col_destino = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'srcaddr' in col_lower or 'id.orig_h' in col_lower or 'src' in col_lower:
            col_origen = col
        if 'dstaddr' in col_lower or 'id.resp_h' in col_lower or 'dst' in col_lower:
            col_destino = col
    
    if col_origen is None or col_destino is None:
        print(f"   Columnas disponibles: {df.columns.tolist()}")
        print("   No se encontraron columnas de IP origen/destino")
        return None
    
    print(f"   Usando columnas: Origen='{col_origen}', Destino='{col_destino}'")
    
    # Construir grafo
    G = nx.Graph()
    
    # Limitar a 5000 filas para que no sea demasiado pesado
    df_sample = df.head(5000)
    
    for idx, row in df_sample.iterrows():
        src = str(row[col_origen])
        dst = str(row[col_destino])
        
        # Saltar valores nulos o inválidos
        if src == 'nan' or dst == 'nan' or src == '' or dst == '':
            continue
        
        # Agregar nodos con atributos
        G.add_node(src, tipo='host')
        G.add_node(dst, tipo='host')
        
        # Agregar arista con peso
        if G.has_edge(src, dst):
            G[src][dst]['weight'] += 1
        else:
            G.add_edge(src, dst, weight=1)
    
    print(f"   Grafo construido: {G.number_of_nodes()} nodos, {G.number_of_edges()} aristas")
    return G

# =============================================
# 3. CREAR GRAFO DE EJEMPLO (RED CORPORATIVA)
# =============================================
def construir_grafo_ejemplo():
    """Construye el grafo de ejemplo del PDF (20 nodos)"""
    G = nx.Graph()
    
    nodos = {
        0: ("firewall", "FW-Perimetral"),
        1: ("router", "Router-Core"),
        2: ("router", "Router-DMZ"),
        3: ("server", "Web-Server"),
        4: ("server", "DB-Server"),
        5: ("server", "Mail-Server"),
        6: ("router", "Router-LAN-A"),
        7: ("router", "Router-LAN-B"),
        8: ("host", "PC-Admin"),
        9: ("host", "PC-User1"),
        10: ("host", "PC-User2"),
        11: ("host", "PC-User3"),
        12: ("host", "PC-User4"),
        13: ("host", "PC-User5"),
        14: ("host", "Impresora"),
        15: ("host", "IoT-Device1"),
        16: ("host", "IoT-Device2"),
        17: ("server", "SIEM-Server"),
        18: ("host", "PC-User6"),
        19: ("host", "PC-User7"),
    }
    
    for nid, (tipo, nombre) in nodos.items():
        G.add_node(nid, tipo=tipo, nombre=nombre)
    
    aristas = [
        (0, 1, 1000), (1, 2, 500), (1, 6, 500), (1, 7, 500),
        (1, 17, 1000), (2, 3, 100), (2, 5, 100), (6, 4, 100),
        (6, 8, 100), (6, 9, 100), (6, 10, 100), (6, 14, 10),
        (7, 11, 100), (7, 12, 100), (7, 13, 100), (7, 15, 10),
        (7, 16, 10), (7, 18, 100), (7, 19, 100), (8, 4, 100),
        (3, 5, 100), (17, 3, 100), (17, 5, 100),
    ]
    
    for u, v, w in aristas:
        G.add_edge(u, v, weight=w)
    
    return G, nodos

# =============================================
# 4. SELECCIONAR GRAFO PARA TRABAJAR
# =============================================
if usar_dataset_real:
    print("\n🔧 Construyendo grafo desde dataset IoT-23...")
    G = construir_grafo_desde_iot23(archivo_dataset)
    nodos_dict = {n: (G.nodes[n].get('tipo', 'host'), str(n)) for n in G.nodes()}
    
    if G is None or G.number_of_nodes() == 0:
        print("⚠️ Error al cargar dataset. Usando grafo de ejemplo.")
        G, nodos_dict = construir_grafo_ejemplo()
else:
    print("\n🔧 Usando grafo de ejemplo (red corporativa)")
    G, nodos_dict = construir_grafo_ejemplo()

print(f"\n📊 Resumen del grafo:")
print(f"   Nodos: {G.number_of_nodes()}")
print(f"   Aristas: {G.number_of_edges()}")
print(f"   Densidad: {nx.density(G):.6f}")
print(f"   Conectado: {nx.is_connected(G)}")

# =============================================
# 5. PARTE 2: MÉTRICAS DE CENTRALIDAD
# =============================================
print("\n" + "="*60)
print("PARTE 2: CÁLCULO DE MÉTRICAS DE CENTRALIDAD")
print("="*60)

# Calcular métricas
degree_c = nx.degree_centrality(G)
betweenness_c = nx.betweenness_centrality(G)
closeness_c = nx.closeness_centrality(G)
pagerank = nx.pagerank(G, alpha=0.85)

# Mostrar top 5 por Betweenness
print(f"\n{'Nodo':>6} {'Nombre':<25} {'Tipo':<12} {'Degree':>8} {'Between':>10} {'Close':>8} {'PageRank':>10}")
print("-" * 85)

top5 = sorted(betweenness_c.items(), key=lambda x: x[1], reverse=True)[:5]
for nid, bc_val in top5:
    if isinstance(nid, int):
        tipo, nombre = nodos_dict[nid]
    else:
        tipo = G.nodes[nid].get('tipo', 'host')
        nombre = str(nid)[:20]
    
    print(f"{str(nid):>6} {nombre:<25} {tipo:<12} {degree_c[nid]:>8.4f} {bc_val:>10.4f} {closeness_c[nid]:>8.4f} {pagerank[nid]:>10.4f}")

# =============================================
# 6. PARTE 3: DETECCIÓN DE ANOMALÍAS CON Z-SCORE
# =============================================
print("\n" + "="*60)
print("PARTE 3: DETECCIÓN DE ANOMALÍAS CON Z-SCORE")
print("="*60)

# Score compuesto: 50% Betweenness + 30% Degree + 20% PageRank
scores = {}
for n in G.nodes():
    scores[n] = (betweenness_c[n] * 0.5 + 
                 degree_c[n] * 0.3 + 
                 pagerank[n] * 0.2)

vals = np.array(list(scores.values()))
media = np.mean(vals)
std = np.std(vals)
umbral_z = 1.5

print(f"\n📈 Score compuesto: μ = {media:.4f}, σ = {std:.4f}")
print(f"🔔 Umbral (z > {umbral_z}) → score > {media + umbral_z * std:.4f}")

anomalos = []
for n in G.nodes():
    z = (scores[n] - media) / std if std > 0 else 0
    if z > umbral_z:
        anomalos.append((n, z))
        if isinstance(n, int):
            tipo, nombre = nodos_dict[n]
        else:
            tipo = G.nodes[n].get('tipo', 'host')
            nombre = str(n)[:30]
        print(f"   [ANÓMALO] {nombre[:20]:<20} | z = {z:.2f}")

print(f"\n✅ Total nodos anómalos detectados: {len(anomalos)}")

# =============================================
# 7. PARTE 4: SIMULACIÓN SIR
# =============================================
print("\n" + "="*60)
print("PARTE 4: SIMULACIÓN DE PROPAGACIÓN DE MALWARE (SIR)")
print("="*60)

def simular_sir(G, nodo_inicial, beta=0.3, gamma=0.1, pasos=20):
    """Modelo SIR discreto sobre el grafo"""
    estado = {n: 'S' for n in G.nodes()}
    estado[nodo_inicial] = 'I'
    
    hist_S, hist_I, hist_R = [], [], []
    
    for paso in range(pasos):
        nuevo_estado = estado.copy()
        
        for nodo in G.nodes():
            if estado[nodo] == 'I':
                # Infectar vecinos
                for vecino in G.neighbors(nodo):
                    if estado[vecino] == 'S' and random.random() < beta:
                        nuevo_estado[vecino] = 'I'
                # Recuperación
                if random.random() < gamma:
                    nuevo_estado[nodo] = 'R'
        
        estado = nuevo_estado
        
        hist_S.append(sum(1 for v in estado.values() if v == 'S'))
        hist_I.append(sum(1 for v in estado.values() if v == 'I'))
        hist_R.append(sum(1 for v in estado.values() if v == 'R'))
    
    return hist_S, hist_I, hist_R

# Elegir nodo inicial (el más anómalo o el primero)
if anomalos:
    nodo_inicial = anomalos[0][0]
else:
    nodo_inicial = list(G.nodes())[0]

print(f"🦠 Nodo inicial de infección: {nodo_inicial}")
print(f"   β = 0.3, γ = 0.1, R₀ = 3.0 (condición de epidemia)")

S_hist, I_hist, R_hist = simular_sir(G, nodo_inicial, beta=0.3, gamma=0.1, pasos=20)

# Graficar SIR
fig, ax = plt.subplots(figsize=(10, 5))
pasos = range(1, len(S_hist) + 1)
ax.plot(pasos, S_hist, color='#2196F3', lw=2, label='Susceptibles (S)')
ax.plot(pasos, I_hist, color='#A51008', lw=2, label='Infectados (I)')
ax.plot(pasos, R_hist, color='#4CAF50', lw=2, label='Recuperados (R)')
ax.fill_between(pasos, I_hist, alpha=0.15, color='#A51008')
ax.set_xlabel('Paso de tiempo')
ax.set_ylabel('Número de nodos')
ax.set_title(f'Propagación de Malware - Modelo SIR (origen: {nodo_inicial})')
ax.legend()
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('sir_propagacion.png', dpi=150)
plt.show()
print("📊 Gráfico guardado como 'sir_propagacion.png'")

# =============================================
# 8. PARTE 5: RESILIENCIA - NODOS DE ARTICULACIÓN Y PUENTES
# =============================================
print("\n" + "="*60)
print("PARTE 5: RESILIENCIA - NODOS DE ARTICULACIÓN Y PUENTES")
print("="*60)

# Nodos de articulación
articulation_pts = list(nx.articulation_points(G))
print(f"\n🔗 Nodos de articulación encontrados: {len(articulation_pts)}")

for n in articulation_pts[:10]:  # Mostrar máximo 10
    grado = G.degree(n)
    if isinstance(n, int) and n in nodos_dict:
        tipo, nombre = nodos_dict[n]
        print(f"   ID={n} | {nombre:<15} | Grado={grado}")
    else:
        print(f"   {str(n)[:20]:<20} | Grado={grado}")

# Puentes (si el grafo no es muy grande)
if G.number_of_edges() < 1000:
    bridges = list(nx.bridges(G))
    print(f"\n🌉 Puentes críticos encontrados: {len(bridges)}")
    for u, v in bridges[:10]:
        print(f"   {u} <--> {v}")
else:
    print("\n🌉 El grafo tiene muchas aristas, omitiendo cálculo de puentes.")

# Análisis de impacto: eliminar el nodo con mayor betweenness
nodo_critico = max(betweenness_c.items(), key=lambda x: x[1])[0]
print(f"\n💥 Analizando impacto de eliminar nodo crítico: {nodo_critico}")

G_test = G.copy()
G_test.remove_node(nodo_critico)
componentes = list(nx.connected_components(G_test))
print(f"   Sin este nodo: {len(componentes)} componentes")
print(f"   Tamaños: {sorted([len(c) for c in componentes], reverse=True)}")

# =============================================
# 9. PARTE EXTRA: DETECCIÓN DE BOTNET
# =============================================
print("\n" + "="*60)
print("PARTE EXTRA: DETECCIÓN DE BOTNET")
print("="*60)

# Calcular clustering
clustering = nx.clustering(G)
clustering_promedio = nx.average_clustering(G)
print(f"📊 Coeficiente de clustering promedio: {clustering_promedio:.4f}")

# Detectar posibles comunidades con Louvain (si el grafo no es muy grande)
if G.number_of_nodes() < 500:
    try:
        from networkx.algorithms.community import louvain_communities
        comunidades = louvain_communities(G, seed=42, resolution=1.0)
        print(f"\n🏘️ Comunidades detectadas por Louvain: {len(comunidades)}")
        
        for i, com in enumerate(comunidades):
            if len(com) > 2:
                com_clustering = nx.average_clustering(G.subgraph(com))
                print(f"   Comunidad {i}: {len(com)} nodos, clustering={com_clustering:.3f}")
    except ImportError:
        print("   Louvain no disponible (instalar: pip install networkx[default])")
    except:
        print("   Error al calcular comunidades (grafo demasiado grande)")

# =============================================
# 10. VISUALIZACIÓN DEL GRAFO (opcional)
# =============================================
if G.number_of_nodes() <= 50:
    print("\n🎨 Generando visualización del grafo...")
    plt.figure(figsize=(12, 8))
    
    # Colores por tipo de nodo
    colores = []
    for n in G.nodes():
        if isinstance(n, int) and n in nodos_dict:
            tipo = nodos_dict[n][0]
        else:
            tipo = G.nodes[n].get('tipo', 'host')
        
        if tipo == 'router':
            colores.append('red')
        elif tipo == 'firewall':
            colores.append('orange')
        elif tipo == 'server':
            colores.append('blue')
        else:
            colores.append('green')
    
    pos = nx.spring_layout(G, seed=42, k=1, iterations=50)
    nx.draw(G, pos, node_color=colores, node_size=500, with_labels=True, 
            font_size=8, font_weight='bold', edge_color='gray', alpha=0.7)
    plt.title("Topología de Red - Visualización de Grafos")
    plt.tight_layout()
    plt.savefig('topologia_red.png', dpi=150)
    plt.show()
    print("📊 Visualización guardada como 'topologia_red.png'")

# =============================================
# 11. RESUMEN FINAL
# =============================================
print("\n" + "="*60)
print("RESUMEN FINAL DEL ANÁLISIS")
print("="*60)
print(f"""
📌 DATOS DEL GRAFO:
   • Nodos totales: {G.number_of_nodes()}
   • Aristas totales: {G.number_of_edges()}
   • Densidad: {nx.density(G):.6f}
   • ¿Grafo conectado?: {nx.is_connected(G)}

📌 MÉTRICAS DE CENTRALIDAD:
   • Mayor Degree: {max(degree_c.items(), key=lambda x: x[1])}
   • Mayor Betweenness: {max(betweenness_c.items(), key=lambda x: x[1])}
   • Mayor PageRank: {max(pagerank.items(), key=lambda x: x[1])}

📌 SEGURIDAD:
   • Nodos anómalos detectados: {len(anomalos)}
   • Nodos de articulación: {len(articulation_pts)}
   • Punto crítico (mayor betweenness): {nodo_critico}

✅ Análisis completado. Revise las gráficas generadas.
""")