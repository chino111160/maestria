# =============================================================================
#  DIAGRAMA VISUAL DE LA RED IEEE 24-BUS
#  Muestra: caso base + 3 contingencias (lineas 5, 10 y 22).
#  Las lineas se colorean segun cuanto se cargan respecto a su limite (rateA).
#
#  COLORES:
#     verde  = flujo <  80% de su capacidad   (todo bien)
#     amarillo = 80% - 100%                   (cerca del limite)
#     naranja  = 100% - 130%                  (sobrecarga moderada)
#     rojo     = > 130%                       (sobrecarga severa)
#
#  Los buses se dibujan asi:
#     cuadrado = bus con generador
#     circulo  = bus solo con carga (o sin gen ni carga)
#     tamano   = proporcional a (gen + carga) en MW
#     contorno rojo = bus aislado en esta contingencia
# =============================================================================

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.lines import Line2D

# -----------------------------------------------------------------------------
# Datos del caso (los mismos que en los scripts anteriores)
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

# Posiciones (x,y) de cada bus para dibujar el diagrama
# (aproximacion del layout estandar del IEEE 24-RTS)
posiciones = {
     1: (1.0, 2.0),  2: (3.0, 2.0),  3: (5.0, 4.0),  4: (3.0, 3.2),
     5: (1.0, 3.2),  6: (4.0, 2.7),  7: (6.5, 2.0),  8: (6.5, 3.7),
     9: (4.0, 4.7), 10: (5.0, 5.0), 11: (3.0, 5.7), 12: (5.2, 6.0),
    13: (4.2, 7.0), 14: (2.8, 7.4), 15: (3.0, 9.0), 16: (1.8, 8.0),
    17: (0.8, 8.0), 18: (0.8, 9.5), 19: (2.8, 8.5), 20: (4.5, 8.7),
    21: (1.8, 9.8), 22: (0.8, 11.0),23: (5.0, 8.0), 24: (5.5, 6.5),
}

# Despacho proporcional
factor = sum(cargas_mw) / sum(generadores_pmax.values())
generadores_pg = {bus: pmax * factor for bus, pmax in generadores_pmax.items()}


# -----------------------------------------------------------------------------
# Funciones de flujo (igual a las del script anterior)
# -----------------------------------------------------------------------------

def construir_grafo(lineas):
    g = {b: [] for b in range(1, TOTAL_BUSES + 1)}
    for (f, t, _x, _r) in lineas:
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

def flujo_dc(lineas):
    n = TOTAL_BUSES
    P = np.zeros(n)
    for b, pg in generadores_pg.items(): P[b-1] += pg / BASE_MVA
    for i, pd in enumerate(cargas_mw):    P[i]   -= pd / BASE_MVA
    B = np.zeros((n, n))
    for (f, t, x, _r) in lineas:
        b = 1.0/x
        B[f-1,f-1] += b; B[t-1,t-1] += b
        B[f-1,t-1] -= b; B[t-1,f-1] -= b
    idx = SLACK_BUS - 1
    keep = [i for i in range(n) if i != idx]
    theta = np.zeros(n)
    theta[keep] = np.linalg.solve(B[np.ix_(keep,keep)], P[keep])
    return [((theta[f-1]-theta[t-1])/x * BASE_MVA, r)
            for (f, t, x, r) in lineas]


# -----------------------------------------------------------------------------
# Funcion para dibujar UN escenario (caso base o contingencia)
# -----------------------------------------------------------------------------

def color_segun_carga(pct):
    """Devuelve un color segun el porcentaje de uso de la linea."""
    if pct < 80:   return "#2ca02c"   # verde
    if pct < 100:  return "#ffdd00"   # amarillo
    if pct < 130:  return "#ff8c00"   # naranja
    return "#d62728"                  # rojo

def dibujar_red(ax, lineas_activas, linea_caida_idx=None, titulo=""):
    """
    Dibuja la red en el subplot ax.
    Si linea_caida_idx esta dado, la dibuja como linea punteada gris.
    """
    # Detectar islas
    alcanzables = bfs(construir_grafo(lineas_activas), SLACK_BUS)
    aislados = set(range(1, TOTAL_BUSES + 1)) - alcanzables

    # Calcular flujos solo si la red esta conectada
    flujos = []
    sobrecargas_count = 0
    if not aislados:
        resultado = flujo_dc(lineas_activas)
        flujos = resultado
        sobrecargas_count = sum(1 for (mw, r) in flujos if abs(mw) > r)

    # --- Dibujar las lineas ---
    # 1) Primero la linea caida (si hay) como referencia, punteada
    if linea_caida_idx is not None:
        (f, t, _x, _r) = lineas_datos[linea_caida_idx]
        x1, y1 = posiciones[f]
        x2, y2 = posiciones[t]
        ax.plot([x1, x2], [y1, y2], "--", color="gray",
                linewidth=1, zorder=1, alpha=0.6)

    # 2) Las lineas activas, coloreadas por carga
    if not aislados:
        for (f, t, _x, rate), (mw, _r2) in zip(lineas_activas, flujos):
            pct = abs(mw) / rate * 100
            col = color_segun_carga(pct)
            x1, y1 = posiciones[f]; x2, y2 = posiciones[t]
            lw = 1.5 + min(pct/40, 3)   # grosor mayor si esta mas cargada
            ax.plot([x1, x2], [y1, y2], color=col,
                    linewidth=lw, zorder=2)
    else:
        # sin flujo: lineas en gris claro
        for (f, t, _x, _r) in lineas_activas:
            x1, y1 = posiciones[f]; x2, y2 = posiciones[t]
            ax.plot([x1, x2], [y1, y2], color="#999",
                    linewidth=1.5, zorder=2)

    # --- Dibujar los buses ---
    for bus, (x, y) in posiciones.items():
        es_gen = bus in generadores_pmax
        # tamano segun gen o carga
        if es_gen:
            tam = 200 + generadores_pmax[bus] * 0.25
        else:
            tam = 200 + cargas_mw[bus-1] * 0.25
        # color del relleno y borde
        relleno = "#cce5ff" if es_gen else "#ffffff"
        borde = "red" if bus in aislados else "black"
        ancho_borde = 3 if bus in aislados else 1.2
        marker = "s" if es_gen else "o"
        ax.scatter([x], [y], s=tam, c=relleno, marker=marker,
                   edgecolors=borde, linewidths=ancho_borde, zorder=3)
        ax.text(x, y, str(bus), ha="center", va="center",
                fontsize=8, fontweight="bold", zorder=4)

    # --- Titulo y resumen ---
    if aislados:
        subt = f"  >>> ISLA: bus(es) aislado(s) {sorted(aislados)}"
    else:
        subt = f"  sobrecargas: {sobrecargas_count}"
    ax.set_title(titulo + subt, fontsize=10)
    ax.set_xlim(-0.5, 7.5)
    ax.set_ylim(0.5, 12)
    ax.set_aspect("equal")
    ax.axis("off")


# -----------------------------------------------------------------------------
# Construir la figura con los 4 paneles
# -----------------------------------------------------------------------------

fig, axes = plt.subplots(2, 2, figsize=(14, 16))
fig.suptitle("IEEE 24-bus  -  Flujo de potencia DC bajo contingencias N-1",
             fontsize=14, fontweight="bold")

# Panel 1: caso base
dibujar_red(axes[0,0], lineas_datos, None, "CASO BASE  (sin contingencias)")

# Panel 2,3,4: contingencias 5, 10, 22
for ax, num in zip([axes[0,1], axes[1,0], axes[1,1]], [5, 10, 22]):
    indice = num - 1
    activas = [l for i, l in enumerate(lineas_datos) if i != indice]
    f, t, _, _ = lineas_datos[indice]
    dibujar_red(ax, activas, indice,
                f"CONTINGENCIA: cae linea {num} ({f}-{t})")

# Leyenda
leg_items = [
    Line2D([], [], color="#2ca02c", lw=3, label="< 80% carga  (OK)"),
    Line2D([], [], color="#ffdd00", lw=3, label="80-100% (al limite)"),
    Line2D([], [], color="#ff8c00", lw=3, label="100-130% (sobrecarga)"),
    Line2D([], [], color="#d62728", lw=3, label="> 130% (sobrecarga severa)"),
    Line2D([], [], color="gray", lw=2, ls="--", label="linea caida"),
    Line2D([], [], marker="s", color="w", markerfacecolor="#cce5ff",
           markeredgecolor="black", markersize=10, label="bus con generador"),
    Line2D([], [], marker="o", color="w", markerfacecolor="white",
           markeredgecolor="black", markersize=10, label="bus de carga"),
]
fig.legend(handles=leg_items, loc="lower center", ncol=4,
           bbox_to_anchor=(0.5, 0.01), frameon=False, fontsize=9)

plt.tight_layout(rect=[0, 0.04, 1, 0.97])
plt.savefig("diagrama_red.png", dpi=130, bbox_inches="tight")
print("Imagen guardada como diagrama_red.png")
