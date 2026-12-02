# Analisis de resultados: produccion total, tiempos de ciclo y espera, utilizacion de recursos
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
l = Linea(p, pr, ia_min=2.6, semilla=100); r = l.correr()
v, pz = l.tablas()
term = pz[pz.t_sal.notna()].copy(); term["ciclo"] = term.t_sal - term.t_ent

print(f"Produccion total: {r['terminadas']} u terminadas ({r['buenas']} buenas, {r['terminadas']-r['buenas']} defectuosas)")
print("\nTiempos de ciclo por producto (min):")
print(term.groupby("producto").ciclo.agg(["count", "mean", "median", "max"]).round(1).to_string())
q = term.ciclo.quantile([.5, .9, .95]).round(1)
print(f"\nPercentiles del ciclo: P50={q[.5]}  P90={q[.9]}  P95={q[.95]}")

esp = v.groupby("estacion", sort=False).t_cola.mean().round(2)
print("\nEspera media antes de cada estacion (min):", esp.to_dict())
print("\nUtilizacion de recursos:")
u = r["estaciones"].set_index("estacion").util.round(3)
print(u.to_string())
print(f"\nMayor utilizacion: {u.idxmax()} ({u.max():.1%})  | menor: {u.idxmin()} ({u.min():.1%})")

fig, ax = plt.subplots(1, 2, figsize=(9, 3))
term.ciclo.plot.hist(bins=20, ax=ax[0]); ax[0].set_xlabel("ciclo (min)"); ax[0].set_title("Distribucion del ciclo")
u.plot.bar(ax=ax[1], rot=30); ax[1].set_ylim(0, 1); ax[1].set_title("Utilizacion")
plt.tight_layout(); plt.savefig("figs/m3_resultados.png", dpi=130)
