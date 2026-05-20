# =============================================================================
#  COMPARACION VISUAL: red ORIGINAL vs red EXPANDIDA
#  Muestra lado a lado:
#     - la red original con las sobrecargas en el caso base
#     - la red expandida (con las 8 lineas nuevas del greedy) ya sin sobrecargas
# =============================================================================

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

BASE_MVA = 100
TOTAL_BUSES = 24
SLACK_BUS = 1

cargas_mw = [324,291,540,222,213,408,375,513,525,585,0,0,795,582,951,300,
             0,999,543,384,0,0,0,0]
generadores_pmax = {1:576,2:576,7:900,13:1773,15:645,16:465,18:1200,21:1200,
                    22:900,23:1980}

lineas_datos = [
    (1,2,0.0139,200),(1,3,0.2112,220),(1,5,0.0845,220),(2,4,0.1267,220),
    (2,6,0.1920,220),(3,9,0.1190,220),(3,24,0.0839,600),(4,9,0.1037,220),
    (5,10,0.0883,220),(6,10,0.0605,200),(7,8,0.0614,220),(8,9,0.1651,220),
    (8,10,0.1651,220),(9,11,0.0839,600),(9,12,0.0839,600),(10,11,0.0839,600),
    (10,12,0.0839,600),(11,13,0.0476,625),(11,14,0.0418,625),(12,13,0.0476,625),
    (12,23,0.0966,625),(13,23,0.0865,625),(14,16,0.0389,625),(15,16,0.0173,625),
    (15,21,0.0490,625),(15,21,0.0490,625),(15,24,0.0519,625),(16,17,0.0259,625),
    (16,19,0.0231,625),(17,18,0.0144,625),(17,22,0.1053,625),(18,21,0.0259,625),
    (18,21,0.0259,625),(19,20,0.0396,625),(19,20,0.0396,625),(20,23,0.0216,625),
    (20,23,0.0216,625),(21,22,0.0678,625),
]

# Las 8 lineas que el greedy decidio construir
nuevas = [
    (7, 8,  0.0614, 220),  # cand 14
    (6,10,  0.0605, 200),  # cand 13
    (14,16, 0.0389, 625),  # cand 27
    (16,17, 0.0259, 625),  # cand 32
    (6, 7,  0.1920, 220),  # cand 12 (conexion nueva)
    (2, 6,  0.1920, 220),  # cand  6
    (5,10,  0.0883, 220),  # cand 11
    (20,23, 0.0216, 625),  # cand 40
]

posiciones = {
     1:(1.0,2.0),  2:(3.0,2.0),  3:(5.0,4.0),  4:(3.0,3.2),  5:(1.0,3.2),
     6:(4.0,2.7),  7:(6.5,2.0),  8:(6.5,3.7),  9:(4.0,4.7), 10:(5.0,5.0),
    11:(3.0,5.7), 12:(5.2,6.0), 13:(4.2,7.0), 14:(2.8,7.4), 15:(3.0,9.0),
    16:(1.8,8.0), 17:(0.8,8.0), 18:(0.8,9.5), 19:(2.8,8.5), 20:(4.5,8.7),
    21:(1.8,9.8), 22:(0.8,11.0),23:(5.0,8.0), 24:(5.5,6.5),
}

factor = sum(cargas_mw) / sum(generadores_pmax.values())
generadores_pg = {b: pmax * factor for b, pmax in generadores_pmax.items()}


def flujo_dc(lineas):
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


def color(pct):
    if pct < 80: return "#2ca02c"
    if pct < 100: return "#ffdd00"
    if pct < 130: return "#ff8c00"
    return "#d62728"


def dibujar(ax, lineas, lineas_nuevas, titulo):
    flujos = flujo_dc(lineas)
    sobrec = sum(1 for (mw, r) in flujos if abs(mw) > r)

    # Lineas (todas en su color de carga)
    set_nuevas = set((min(f,t), max(f,t), x) for (f,t,x,_) in lineas_nuevas)
    for (f,t,x,r), (mw, _) in zip(lineas, flujos):
        pct = abs(mw)/r * 100
        c = color(pct)
        x1,y1 = posiciones[f]; x2,y2 = posiciones[t]
        # Pequeno offset para diferenciar paralelas
        es_nueva = (min(f,t), max(f,t), x) in set_nuevas
        lw = 1.5 + min(pct/40, 3)
        ls = ":" if es_nueva else "-"
        ax.plot([x1,x2],[y1,y2], color=c, linewidth=lw, linestyle=ls, zorder=2)

    # Buses
    for bus, (x,y) in posiciones.items():
        es_gen = bus in generadores_pmax
        tam = 220 + (generadores_pmax[bus] if es_gen else cargas_mw[bus-1])*0.25
        relleno = "#cce5ff" if es_gen else "#ffffff"
        marker = "s" if es_gen else "o"
        ax.scatter([x],[y], s=tam, c=relleno, marker=marker,
                   edgecolors="black", linewidths=1.2, zorder=3)
        ax.text(x,y,str(bus), ha="center",va="center",
                fontsize=8, fontweight="bold", zorder=4)

    ax.set_title(f"{titulo}   ({sobrec} sobrecargas)", fontsize=11,
                 fontweight="bold")
    ax.set_xlim(-0.5, 7.5); ax.set_ylim(0.5, 12)
    ax.set_aspect("equal"); ax.axis("off")


# Figura con 2 paneles
fig, axes = plt.subplots(1, 2, figsize=(14, 9))
fig.suptitle("Comparacion: red ORIGINAL vs red EXPANDIDA  -  IEEE 24-bus",
             fontsize=14, fontweight="bold")

dibujar(axes[0], lineas_datos, [], "ANTES: red original")
dibujar(axes[1], lineas_datos + nuevas, nuevas,
        "DESPUES: red + 8 lineas nuevas (costo 275)")

leg = [
    Line2D([],[],color="#2ca02c",lw=3,label="< 80% carga (OK)"),
    Line2D([],[],color="#ffdd00",lw=3,label="80-100%"),
    Line2D([],[],color="#ff8c00",lw=3,label="100-130%"),
    Line2D([],[],color="#d62728",lw=3,label="> 130%"),
    Line2D([],[],color="black",lw=2,ls=":",label="linea NUEVA construida"),
    Line2D([],[],marker="s",color="w",markerfacecolor="#cce5ff",
           markeredgecolor="black",markersize=12,label="bus con generador"),
    Line2D([],[],marker="o",color="w",markerfacecolor="white",
           markeredgecolor="black",markersize=12,label="bus de carga"),
]
fig.legend(handles=leg, loc="lower center", ncol=4,
           bbox_to_anchor=(0.5,0.01), frameon=False, fontsize=10)

plt.tight_layout(rect=[0, 0.05, 1, 0.96])
plt.savefig("diagrama_expansion.png", dpi=130, bbox_inches="tight")
print("Imagen guardada como diagrama_expansion.png")
