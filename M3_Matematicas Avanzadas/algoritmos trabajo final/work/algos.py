"""Ejecuta DE, PBIL, ACO, PSO sobre el TSP de 7 ciudades (Hillier Fig 13.4)
y sobre f(x)=12x^5-975x^4+28000x^3-345000x^2+1800000x, 0<=x<=31.
Genera figuras y resultados JSON por algoritmo."""
import sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------- Datos TSP ----------------
EDGES = [(1,2,12),(1,3,10),(1,7,12),(2,3,8),(2,4,12),(3,4,11),(3,5,3),
         (3,7,9),(4,5,11),(4,6,10),(5,6,6),(5,7,7),(6,7,9)]
N_CITY = 7
INF = 1e9
Dg = np.full((N_CITY,N_CITY), INF); np.fill_diagonal(Dg,0)
for a,b,w in EDGES: Dg[a-1,b-1]=w; Dg[b-1,a-1]=w
D = Dg.copy()
for k in range(N_CITY):
    for i in range(N_CITY):
        for j in range(N_CITY):
            if D[i,k]+D[k,j] < D[i,j]: D[i,j]=D[i,k]+D[k,j]
OPT_TSP = 63.0
COORDS = {1:(-3.5,0.0),2:(0.45,3.5),3:(0.3,0.3),4:(3.8,2.5),
          5:(1.8,-0.5),6:(3.8,-1.5),7:(0.4,-3.2)}
DIRECT = {(min(a,b),max(a,b)) for a,b,_ in EDGES}

def tour_cost(t):
    return sum(D[t[i],t[(i+1)%N_CITY]] for i in range(N_CITY))

# ---------------- Función continua ----------------
LO, HI = 0.0, 31.0
def f(x): return 12*x**5 - 975*x**4 + 28000*x**3 - 345000*x**2 + 1800000*x
X_OPT, F_OPT = 20.0, 4_400_000.0

# =====================================================================
# DE
# =====================================================================
def de_tsp(seed, N=40, G=200, F_=0.8, CR=0.9):
    rng = np.random.default_rng(seed)
    pop = rng.random((N, N_CITY))
    def dec(v): return np.argsort(v)
    cost = np.array([tour_cost(dec(v)) for v in pop])
    best_hist, mean_hist = [], []
    for g in range(G):
        for i in range(N):
            a,b,c = rng.choice([j for j in range(N) if j!=i], 3, replace=False)
            v = pop[a] + F_*(pop[b]-pop[c])
            jr = rng.integers(N_CITY)
            u = np.where((rng.random(N_CITY)<CR)|(np.arange(N_CITY)==jr), v, pop[i])
            cu = tour_cost(dec(u))
            if cu <= cost[i]: pop[i], cost[i] = u, cu
        best_hist.append(cost.min()); mean_hist.append(cost.mean())
    ib = cost.argmin()
    return dec(pop[ib]), cost[ib], best_hist, mean_hist

def de_cont(seed, N=20, G=100, F_=0.8, CR=0.9):
    rng = np.random.default_rng(seed)
    pop = rng.uniform(LO,HI,N); fit = f(pop)
    bh, mh = [], []
    for g in range(G):
        for i in range(N):
            a,b,c = rng.choice([j for j in range(N) if j!=i],3,replace=False)
            u = pop[a]+F_*(pop[b]-pop[c])
            if rng.random() >= CR: u = pop[i]
            u = min(max(u,LO),HI)
            fu = f(u)
            if fu >= fit[i]: pop[i],fit[i]=u,fu
        bh.append(fit.max()); mh.append(fit.mean())
    ib = fit.argmax()
    return pop[ib], fit[ib], bh, mh

# =====================================================================
# PBIL
# =====================================================================
def pbil_tsp(seed, N=40, G=200, LR=0.1, mut_p=0.02, mut_shift=0.2):
    rng = np.random.default_rng(seed)
    P = np.full((N_CITY,N_CITY), 1.0/N_CITY)
    best_t, best_c = None, INF
    bh, mh = [], []
    for g in range(G):
        tours, costs = [], []
        for _ in range(N):
            t, avail = [], list(range(N_CITY))
            for pos in range(N_CITY):
                p = P[pos, avail]; p = p/p.sum()
                c = rng.choice(avail, p=p)
                t.append(c); avail.remove(c)
            tours.append(t); costs.append(tour_cost(np.array(t)))
        costs = np.array(costs)
        ib = costs.argmin()
        if costs[ib] < best_c: best_c, best_t = costs[ib], tours[ib]
        # actualización hacia el mejor de la generación
        M = np.zeros_like(P)
        for pos,c in enumerate(tours[ib]): M[pos,c]=1.0
        P = (1-LR)*P + LR*M
        # mutación de la matriz de probabilidad
        mask = rng.random(P.shape) < mut_p
        P[mask] = (1-mut_shift)*P[mask] + mut_shift*rng.random(mask.sum())
        P = P/P.sum(axis=1, keepdims=True)
        bh.append(best_c); mh.append(costs.mean())
    return np.array(best_t), best_c, bh, mh

def pbil_cont(seed, N=20, G=100, NB=20, LR=0.1, mut_p=0.02, mut_shift=0.05):
    rng = np.random.default_rng(seed)
    p = np.full(NB, 0.5)
    def dec(bits): return LO + (HI-LO)*bits.dot(2**np.arange(NB)[::-1])/(2**NB-1)
    best_x, best_f = None, -INF
    bh, mh = [], []
    for g in range(G):
        pop = (rng.random((N,NB)) < p).astype(float)
        xs = np.array([dec(b) for b in pop]); fs = f(xs)
        ib = fs.argmax()
        if fs[ib] > best_f: best_f, best_x = fs[ib], xs[ib]
        p = (1-LR)*p + LR*pop[ib]
        mask = rng.random(NB) < mut_p
        p[mask] = (1-mut_shift)*p[mask] + mut_shift*rng.random(mask.sum())
        bh.append(best_f); mh.append(fs.mean())
    return best_x, best_f, bh, mh

# =====================================================================
# ACO
# =====================================================================
def aco_tsp(seed, N=40, G=200, alpha=1.0, beta=2.0, rho=0.5, Q=100.0):
    rng = np.random.default_rng(seed)
    tau = np.ones((N_CITY,N_CITY))
    eta = 1.0/np.where(D>0, D, 1e-9); np.fill_diagonal(eta,0)
    best_t, best_c = None, INF
    bh, mh = [], []
    for g in range(G):
        tours, costs = [], []
        for _ in range(N):
            start = rng.integers(N_CITY)
            t, avail = [start], set(range(N_CITY))-{start}
            while avail:
                i = t[-1]; al = np.array(sorted(avail))
                w = (tau[i,al]**alpha)*(eta[i,al]**beta)
                t.append(rng.choice(al, p=w/w.sum())); avail.discard(t[-1])
            c = tour_cost(np.array(t)); tours.append(t); costs.append(c)
        costs = np.array(costs); ib = costs.argmin()
        if costs[ib] < best_c: best_c, best_t = costs[ib], tours[ib]
        tau *= (1-rho)
        for t,c in zip(tours,costs):
            for i in range(N_CITY):
                a,b = t[i], t[(i+1)%N_CITY]
                tau[a,b] += Q/c; tau[b,a] += Q/c
        # refuerzo elitista del mejor global
        for i in range(N_CITY):
            a,b = best_t[i], best_t[(i+1)%N_CITY]
            tau[a,b] += Q/best_c; tau[b,a] += Q/best_c
        bh.append(best_c); mh.append(costs.mean())
    return np.array(best_t), best_c, bh, mh

def aco_cont(seed, N=20, G=100, K=10, q=0.2, xi=0.85):
    """ACO_R (Socha & Dorigo) para dominio continuo."""
    rng = np.random.default_rng(seed)
    arch_x = rng.uniform(LO,HI,K); arch_f = f(arch_x)
    order = np.argsort(-arch_f); arch_x, arch_f = arch_x[order], arch_f[order]
    ranks = np.arange(1,K+1)
    w = np.exp(-(ranks-1)**2/(2*(q*K)**2))/(q*K*np.sqrt(2*np.pi)); w = w/w.sum()
    bh, mh = [], []
    for g in range(G):
        news = []
        for _ in range(N):
            j = rng.choice(K, p=w)
            sigma = xi*np.abs(arch_x - arch_x[j]).sum()/(K-1)
            news.append(min(max(rng.normal(arch_x[j], max(sigma,1e-6)),LO),HI))
        news = np.array(news); newf = f(news)
        ax = np.concatenate([arch_x,news]); af = np.concatenate([arch_f,newf])
        order = np.argsort(-af)[:K]; arch_x, arch_f = ax[order], af[order]
        bh.append(arch_f[0]); mh.append(newf.mean())
    return arch_x[0], arch_f[0], bh, mh

# =====================================================================
# PSO
# =====================================================================
def pso_tsp(seed, N=40, G=200, w=0.7, c1=1.5, c2=1.5, p_reinit=0.05):
    rng = np.random.default_rng(seed)
    X = rng.random((N,N_CITY)); V = rng.uniform(-0.2,0.2,(N,N_CITY))
    def dec(v): return np.argsort(v)
    cost = np.array([tour_cost(dec(x)) for x in X])
    Pb, Pc = X.copy(), cost.copy()
    ig = cost.argmin(); Gb, Gc = X[ig].copy(), cost[ig]
    bh, mh = [], []
    for g in range(G):
        r1, r2 = rng.random((N,N_CITY)), rng.random((N,N_CITY))
        V = w*V + c1*r1*(Pb-X) + c2*r2*(Gb-X)
        X = X + V
        # operador de turbulencia: reinicializa partículas con prob. pequeña
        for i in range(N):
            if rng.random() < p_reinit:
                X[i] = rng.random(N_CITY); V[i] = rng.uniform(-0.2,0.2,N_CITY)
        cost = np.array([tour_cost(dec(x)) for x in X])
        imp = cost < Pc; Pb[imp], Pc[imp] = X[imp], cost[imp]
        ig = Pc.argmin()
        if Pc[ig] < Gc: Gb, Gc = Pb[ig].copy(), Pc[ig]
        bh.append(Gc); mh.append(cost.mean())
    return dec(Gb), Gc, bh, mh

def pso_cont(seed, N=20, G=100, w=0.7, c1=1.5, c2=1.5):
    rng = np.random.default_rng(seed)
    X = rng.uniform(LO,HI,N); V = rng.uniform(-3,3,N)
    fit = f(X); Pb, Pf = X.copy(), fit.copy()
    ig = fit.argmax(); Gb, Gf = X[ig], fit[ig]
    bh, mh = [], []
    for g in range(G):
        r1,r2 = rng.random(N), rng.random(N)
        V = w*V + c1*r1*(Pb-X) + c2*r2*(Gb-X)
        X = np.clip(X+V, LO, HI)
        fit = f(X)
        imp = fit > Pf; Pb[imp], Pf[imp] = X[imp], fit[imp]
        ig = Pf.argmax()
        if Pf[ig] > Gf: Gb, Gf = Pb[ig], Pf[ig]
        bh.append(Gf); mh.append(fit.mean())
    return Gb, Gf, bh, mh

ALGOS = {
 "de":   (de_tsp,  de_cont,  "DE",   "Differential Evolution"),
 "pbil": (pbil_tsp,pbil_cont,"PBIL", "Population-Based Incremental Learning"),
 "aco":  (aco_tsp, aco_cont, "ACO",  "Ant Colony Optimization"),
 "pso":  (pso_tsp, pso_cont, "PSO",  "Particle Swarm Optimization"),
}

# ---------------- Figuras ----------------
def fig_tour(tour, cost, tag, name):
    fig, ax = plt.subplots(figsize=(8,6.5))
    for a,b,wt in EDGES:
        xa,ya = COORDS[a]; xb,yb = COORDS[b]
        ax.plot([xa,xb],[ya,yb], color="lightgray", lw=1.5, zorder=1)
        ax.text((xa+xb)/2,(ya+yb)/2, str(wt), color="gray", fontsize=8, zorder=1)
    t = [c+1 for c in tour]
    for i in range(N_CITY):
        a,b = t[i], t[(i+1)%N_CITY]
        xa,ya = COORDS[a]; xb,yb = COORDS[b]
        ls = "-" if (min(a,b),max(a,b)) in DIRECT else "--"
        ax.annotate("", xy=(xb,yb), xytext=(xa,ya),
            arrowprops=dict(arrowstyle="-|>", color="red", lw=2, linestyle=ls), zorder=2)
    for c,(x,y) in COORDS.items():
        ax.scatter([x],[y], s=450, c="gold", edgecolors="black", lw=2, zorder=3)
        ax.text(x,y,str(c), ha="center", va="center", fontsize=12, zorder=4)
    ax.set_title(f"Tour óptimo {name} (costo={cost})")
    ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_xlim(-5,5); ax.set_ylim(-4.5,4.5)
    ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(f"{tag}_fig1_tour.png", dpi=130); plt.close(fig)

def fig_conv(bh, mh, title, ylab, path, maximize=False):
    fig, ax = plt.subplots(figsize=(9,5))
    ax.plot(range(1,len(bh)+1), bh, color="steelblue", lw=2, label="Mejor "+("fitness" if maximize else "costo"))
    ax.plot(range(1,len(mh)+1), mh, color="tomato", lw=1.2, ls="--", label=("Fitness" if maximize else "Costo")+" promedio")
    ax.set_title(title); ax.set_xlabel("Generación"); ax.set_ylabel(ylab)
    ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

def fig_func(xb, fb, tag, name):
    xs = np.linspace(LO,HI,800)
    fig, ax = plt.subplots(figsize=(9,5))
    ax.plot(xs, f(xs), color="steelblue", lw=2)
    ax.scatter([xb],[fb], marker="*", s=350, c="red", zorder=3,
               label=f"Máximo {name}: x*={xb:.4f}")
    ax.set_title(f"f(x) en [0, 31] — máximo encontrado por {name}")
    ax.set_xlabel("x"); ax.set_ylabel("f(x)"); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(f"{tag}_fig3_funcion.png", dpi=130); plt.close(fig)

# ---------------- Main ----------------
def run(tag):
    ftsp, fcont, name, longname = ALGOS[tag]
    res = {"tag":tag, "name":name}
    # corrida principal (semilla 42)
    tour, cost, bh, mh = ftsp(42)
    res["tsp_tour"] = [int(c)+1 for c in tour]; res["tsp_cost"] = float(cost)
    res["tsp_conv_gen"] = int(np.argmax(np.array(bh)<=OPT_TSP)+1) if min(bh)<=OPT_TSP else None
    fig_tour(tour, cost, tag, name)
    fig_conv(bh, mh, f"{name} para TSP (Figura 13.4) — convergencia",
             "Distancia del tour", f"{tag}_fig2_conv_tsp.png")
    xb, fb, bh2, mh2 = fcont(42)
    res["cont_x"] = float(xb); res["cont_f"] = float(fb)
    fig_func(xb, fb, tag, name)
    fig_conv(bh2, mh2, f"{name} para maximización de f(x) — convergencia",
             "f(x)", f"{tag}_fig4_conv_cont.png", maximize=True)
    # robustez TSP
    finals, convgen = [], []
    for s in range(1,31):
        _, c, bh_, _ = ftsp(s)
        finals.append(float(c))
        if c <= OPT_TSP: convgen.append(int(np.argmax(np.array(bh_)<=OPT_TSP)+1))
    finals = np.array(finals)
    res["tsp_rob"] = {"hits": int((finals<=OPT_TSP).sum()), "min": float(finals.min()),
        "mean": float(finals.mean()), "max": float(finals.max()),
        "conv_mean": float(np.mean(convgen)) if convgen else None}
    # robustez continua
    xs_, fs_ = [], []
    for s in range(1,31):
        x_, f_, _, _ = fcont(s)
        xs_.append(float(x_)); fs_.append(float(f_))
    xs_, fs_ = np.array(xs_), np.array(fs_)
    hits = int(((F_OPT-fs_)/F_OPT < 0.001).sum())
    res["cont_rob"] = {"hits": hits, "x_min": float(xs_.min()), "x_mean": float(xs_.mean()),
        "x_max": float(xs_.max()), "f_min": float(fs_.min()), "f_mean": float(fs_.mean()),
        "f_max": float(fs_.max())}
    with open(f"{tag}_res.json","w") as fh: json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    run(sys.argv[1])
