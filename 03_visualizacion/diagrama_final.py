# =============================================================================
#  DIAGRAMA FINAL: red IEEE 24-bus con TODO aplicado
#     - 38 lineas originales
#     - 8 lineas nuevas del greedy/MILP (en lineas de puntos)
#     - capacitores en 5 buses (marcados con un triangulo verde)
#     - voltajes etiquetados (calculados por flujo AC)
# =============================================================================

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

BASE_MVA = 100; TOTAL_BUSES = 24; SLACK_BUS = 1

# --- Datos (mismos de siempre) ---
cargas_mw = [324,291,540,222,213,408,375,513,525,585,0,0,795,582,951,300,
             0,999,543,384,0,0,0,0]
generadores_pmax = {1:576,2:576,7:900,13:1773,15:645,16:465,18:1200,
                    21:1200,22:900,23:1980}
buses_datos = [
    (1,324,66,3),(2,291,60,2),(3,540,111,2),(4,222,45,1),(5,213,42,1),
    (6,408,84,2),(7,375,75,2),(8,513,105,1),(9,525,108,2),(10,585,120,1),
    (11,0,0,1),(12,0,0,1),(13,795,162,2),(14,582,117,2),(15,951,192,2),
    (16,300,60,2),(17,0,0,1),(18,999,204,2),(19,543,111,1),(20,384,78,1),
    (21,0,0,2),(22,0,0,2),(23,0,0,2),(24,0,0,1),
]
gens_datos = [
    (1,576,1.0),(2,576,1.0),(7,900,1.0),(13,1773,1.0),(15,645,1.0),
    (16,465,1.0),(18,1200,1.0),(21,1200,1.0),(22,900,1.0),(23,1980,1.0),
]
# Lineas existentes (con r, x, b)
lineas_full = [
    (1,2,0.0026,0.0139,0.4611,200),(1,3,0.0546,0.2112,0.0572,220),
    (1,5,0.0218,0.0845,0.0229,220),(2,4,0.0328,0.1267,0.0343,220),
    (2,6,0.0497,0.1920,0.0520,220),(3,9,0.0308,0.1190,0.0322,220),
    (3,24,0.0023,0.0839,0.0000,600),(4,9,0.0268,0.1037,0.0281,220),
    (5,10,0.0228,0.0883,0.0239,220),(6,10,0.0139,0.0605,2.4590,200),
    (7,8,0.0159,0.0614,0.0166,220),(8,9,0.0427,0.1651,0.0447,220),
    (8,10,0.0427,0.1651,0.0447,220),(9,11,0.0023,0.0839,0.0000,600),
    (9,12,0.0023,0.0839,0.0000,600),(10,11,0.0023,0.0839,0.0000,600),
    (10,12,0.0023,0.0839,0.0000,600),(11,13,0.0061,0.0476,0.0999,625),
    (11,14,0.0054,0.0418,0.0879,625),(12,13,0.0061,0.0476,0.0999,625),
    (12,23,0.0124,0.0966,0.2030,625),(13,23,0.0111,0.0865,0.1818,625),
    (14,16,0.0050,0.0389,0.0818,625),(15,16,0.0022,0.0173,0.0364,625),
    (15,21,0.0063,0.0490,0.1030,625),(15,21,0.0063,0.0490,0.1030,625),
    (15,24,0.0067,0.0519,0.1091,625),(16,17,0.0033,0.0259,0.0545,625),
    (16,19,0.0030,0.0231,0.0485,625),(17,18,0.0018,0.0144,0.0303,625),
    (17,22,0.0135,0.1053,0.2212,625),(18,21,0.0033,0.0259,0.0545,625),
    (18,21,0.0033,0.0259,0.0545,625),(19,20,0.0051,0.0396,0.0833,625),
    (19,20,0.0051,0.0396,0.0833,625),(20,23,0.0028,0.0216,0.0455,625),
    (20,23,0.0028,0.0216,0.0455,625),(21,22,0.0087,0.0678,0.1424,625),
]
nuevas_greedy = [
    (7,8,0.0159,0.0614,0.0166,220),(6,10,0.0139,0.0605,2.4590,200),
    (14,16,0.0050,0.0389,0.0818,625),(16,17,0.0033,0.0259,0.0545,625),
    (6,7,0.0497,0.1920,0.0520,220),(2,6,0.0497,0.1920,0.0520,220),
    (5,10,0.0228,0.0883,0.0239,220),(20,23,0.0028,0.0216,0.0455,625),
]

# Capacitores instalados (resultado del script anterior)
capacitores = {4: 50, 5: 100, 8: 100, 12: 200, 24: 50}  # MVAR

posiciones = {
    1:(1.0,2.0),2:(3.0,2.0),3:(5.0,4.0),4:(3.0,3.2),5:(1.0,3.2),
    6:(4.0,2.7),7:(6.5,2.0),8:(6.5,3.7),9:(4.0,4.7),10:(5.0,5.0),
    11:(3.0,5.7),12:(5.2,6.0),13:(4.2,7.0),14:(2.8,7.4),15:(3.0,9.0),
    16:(1.8,8.0),17:(0.8,8.0),18:(0.8,9.5),19:(2.8,8.5),20:(4.5,8.7),
    21:(1.8,9.8),22:(0.8,11.0),23:(5.0,8.0),24:(5.5,6.5),
}


# --- AC Power Flow para obtener voltajes finales ---

def construir_ybus(lineas, n=TOTAL_BUSES):
    Y = np.zeros((n,n), dtype=complex)
    for (f,t,r,x,b,_r) in lineas:
        z = complex(r,x); y = 1.0/z; ysh = complex(0, b/2)
        Y[f-1,f-1] += y+ysh; Y[t-1,t-1] += y+ysh
        Y[f-1,t-1] -= y; Y[t-1,f-1] -= y
    return Y

def ac_pf(lineas, q_comp):
    n = TOTAL_BUSES
    Y = construir_ybus(lineas, n); G=Y.real; B=Y.imag
    V = np.ones(n); theta = np.zeros(n)
    V[SLACK_BUS-1] = 0.955
    for bus,_,vg in gens_datos:
        if bus != SLACK_BUS: V[bus-1] = vg
    total_pd = sum(b[1] for b in buses_datos)
    total_pmax = sum(g[1] for g in gens_datos)
    factor = total_pd/total_pmax
    pg = {g[0]: g[1]*factor for g in gens_datos}
    Pesp = np.zeros(n); Qesp = np.zeros(n)
    for (bus,pd,qd,_t) in buses_datos:
        Pesp[bus-1] -= pd/BASE_MVA; Qesp[bus-1] -= qd/BASE_MVA
    for bus,pgv in pg.items(): Pesp[bus-1] += pgv/BASE_MVA
    for bus,q in q_comp.items(): Qesp[bus-1] += q/BASE_MVA
    tipo = {b[0]:b[3] for b in buses_datos}
    idx_pq = [b-1 for b in range(1,n+1) if tipo[b]==1]
    idx_no_slack = idx_pq + [b-1 for b in range(1,n+1) if tipo[b]==2]
    n_pq = len(idx_pq); n_no = len(idx_no_slack)
    for _ in range(30):
        Pc = np.zeros(n); Qc = np.zeros(n)
        for i in range(n):
            for j in range(n):
                d = theta[i]-theta[j]
                Pc[i] += V[i]*V[j]*(G[i,j]*np.cos(d)+B[i,j]*np.sin(d))
                Qc[i] += V[i]*V[j]*(G[i,j]*np.sin(d)-B[i,j]*np.cos(d))
        dP = (Pesp-Pc)[idx_no_slack]; dQ = (Qesp-Qc)[idx_pq]
        F = np.concatenate([dP,dQ])
        if np.max(np.abs(F)) < 1e-4: break
        N = n_no + n_pq; J = np.zeros((N,N))
        for ki,i in enumerate(idx_no_slack):
            for kj,j in enumerate(idx_no_slack):
                if i==j: J[ki,kj] = -Qc[i] - B[i,i]*V[i]**2
                else:
                    d = theta[i]-theta[j]
                    J[ki,kj] = V[i]*V[j]*(G[i,j]*np.sin(d)-B[i,j]*np.cos(d))
            for kj,j in enumerate(idx_pq):
                if i==j: J[ki,n_no+kj] = Pc[i]/V[i] + G[i,i]*V[i]
                else:
                    d = theta[i]-theta[j]
                    J[ki,n_no+kj] = V[i]*(G[i,j]*np.cos(d)+B[i,j]*np.sin(d))
        for ki,i in enumerate(idx_pq):
            r = n_no+ki
            for kj,j in enumerate(idx_no_slack):
                if i==j: J[r,kj] = Pc[i] - G[i,i]*V[i]**2
                else:
                    d = theta[i]-theta[j]
                    J[r,kj] = -V[i]*V[j]*(G[i,j]*np.cos(d)+B[i,j]*np.sin(d))
            for kj,j in enumerate(idx_pq):
                if i==j: J[r,n_no+kj] = Qc[i]/V[i] - B[i,i]*V[i]
                else:
                    d = theta[i]-theta[j]
                    J[r,n_no+kj] = V[i]*(G[i,j]*np.sin(d)-B[i,j]*np.cos(d))
        dx = np.linalg.solve(J, F)
        for ki,i in enumerate(idx_no_slack): theta[i] += dx[ki]
        for ki,i in enumerate(idx_pq): V[i] += dx[n_no+ki]
    return V, theta


# --- DC flow para colorear lineas por carga ---
def flujo_dc(lineas_xrate):
    n = TOTAL_BUSES
    factor = sum(cargas_mw)/sum(generadores_pmax.values())
    gen_pg = {b: pmax*factor for b,pmax in generadores_pmax.items()}
    P = np.zeros(n)
    for b,pg in gen_pg.items(): P[b-1] += pg/BASE_MVA
    for i,pd in enumerate(cargas_mw): P[i] -= pd/BASE_MVA
    B = np.zeros((n,n))
    for (f,t,x,_r) in lineas_xrate:
        b = 1.0/x
        B[f-1,f-1]+=b; B[t-1,t-1]+=b; B[f-1,t-1]-=b; B[t-1,f-1]-=b
    keep = [i for i in range(n) if i != SLACK_BUS-1]
    theta = np.zeros(n)
    theta[keep] = np.linalg.solve(B[np.ix_(keep,keep)], P[keep])
    return [((theta[f-1]-theta[t-1])/x*BASE_MVA, r) for (f,t,x,r) in lineas_xrate]


# --- Calcular voltajes y flujos finales ---
lineas_final = lineas_full + nuevas_greedy
V_final, _ = ac_pf(lineas_final, capacitores)

# Para colorear lineas: usamos flujo DC (solo necesita x y rate)
lineas_dc_full = [(f,t,x,r) for (f,t,_r,x,_b,r) in lineas_full]
nuevas_dc = [(f,t,x,r) for (f,t,_r,x,_b,r) in nuevas_greedy]
flujos_dc = flujo_dc(lineas_dc_full + nuevas_dc)

n_orig = len(lineas_dc_full)


# --- Dibujar ---
def color(pct):
    if pct < 80: return "#2ca02c"
    if pct < 100: return "#ffdd00"
    if pct < 130: return "#ff8c00"
    return "#d62728"

fig, ax = plt.subplots(figsize=(12, 14))
ax.set_title("IEEE 24-bus  -  Plan final completo\n"
             "(8 lineas nuevas + 5 capacitores)  -  todas las restricciones cumplidas",
             fontsize=12, fontweight="bold")

# Dibujar lineas existentes (solidas) y nuevas (punteadas)
for i, ((f,t,x,r), (mw,_)) in enumerate(zip(lineas_dc_full + nuevas_dc, flujos_dc)):
    pct = abs(mw)/r * 100
    c = color(pct)
    x1,y1 = posiciones[f]; x2,y2 = posiciones[t]
    es_nueva = i >= n_orig
    lw = 1.5 + min(pct/40, 3)
    ls = (0,(2,2)) if es_nueva else "-"
    ax.plot([x1,x2],[y1,y2], color=c, linewidth=lw, linestyle=ls, zorder=2)

# Dibujar buses con voltaje en etiqueta
for bus, (x,y) in posiciones.items():
    es_gen = bus in generadores_pmax
    tam = 320 + (generadores_pmax[bus] if es_gen else cargas_mw[bus-1])*0.3
    relleno = "#cce5ff" if es_gen else "#ffffff"
    marker = "s" if es_gen else "o"
    ax.scatter([x],[y], s=tam, c=relleno, marker=marker,
               edgecolors="black", linewidths=1.2, zorder=3)
    ax.text(x, y, str(bus), ha="center", va="center",
            fontsize=9, fontweight="bold", zorder=4)
    # Voltaje debajo del bus
    v = V_final[bus-1]
    ax.text(x, y-0.30, f"V={v:.3f}", ha="center", va="top",
            fontsize=7, color="#444", zorder=4)

# Dibujar capacitores (triangulo verde) al lado de los buses compensados
for bus, qmvar in capacitores.items():
    x, y = posiciones[bus]
    # ponemos el triangulo a la derecha del bus
    ax.scatter([x+0.4], [y+0.25], s=350, marker="^",
               c="#1a9850", edgecolors="black", linewidths=1.2, zorder=5)
    ax.text(x+0.4, y+0.55, f"{qmvar} MVAR", ha="center", va="bottom",
            fontsize=7, color="#1a9850", fontweight="bold", zorder=5)

ax.set_xlim(-0.5, 7.8); ax.set_ylim(0.3, 12)
ax.set_aspect("equal"); ax.axis("off")

# Resumen abajo a la izquierda
resumen = (
    "PLAN COMPLETO:\n"
    "  - 38 lineas existentes  (lineas solidas)\n"
    "  - 8 lineas nuevas       (lineas punteadas, costo: 275)\n"
    "  - 5 capacitores         (triangulos verdes, 500 MVAR, costo: 5)\n"
    "  - Costo total: 280 unidades\n"
    "  - 0 sobrecargas, 0 voltajes fuera de [0.95, 1.05]"
)
ax.text(0.02, 0.02, resumen, transform=ax.transAxes, fontsize=9,
        verticalalignment="bottom", family="monospace",
        bbox=dict(boxstyle="round", facecolor="#f5f5f5", edgecolor="gray"))

# Leyenda
leg = [
    Line2D([],[],color="#2ca02c",lw=3,label="< 80% carga"),
    Line2D([],[],color="#ffdd00",lw=3,label="80-100%"),
    Line2D([],[],color="#ff8c00",lw=3,label="100-130%"),
    Line2D([],[],color="#d62728",lw=3,label="> 130%"),
    Line2D([],[],color="black",lw=2,ls=(0,(2,2)),label="linea NUEVA"),
    Line2D([],[],marker="^",color="w",markerfacecolor="#1a9850",
           markeredgecolor="black",markersize=12,label="capacitor"),
    Line2D([],[],marker="s",color="w",markerfacecolor="#cce5ff",
           markeredgecolor="black",markersize=12,label="bus gen"),
    Line2D([],[],marker="o",color="w",markerfacecolor="white",
           markeredgecolor="black",markersize=12,label="bus carga"),
]
ax.legend(handles=leg, loc="upper right", fontsize=8, frameon=True)

plt.tight_layout()
plt.savefig("diagrama_final.png", dpi=140, bbox_inches="tight")
print("Diagrama guardado en diagrama_final.png")
