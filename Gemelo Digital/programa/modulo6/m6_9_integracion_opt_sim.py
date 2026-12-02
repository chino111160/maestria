# Integracion de resultados de optimizacion y simulacion: evaluar el plan recomendado y comparar solucion matematica vs comportamiento simulado
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from gd import cargar_parametros, cargar_productos, cargar_costos, Linea, economia

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
est = list(p.estacion)
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
A = np.array([[p.tiempo_proceso_min[i] * r.factor_tiempo if est[i] in r.ruta else 0.0 for r in pr.itertuples()] for i in range(len(est))])
cap = 480 * disp * p.recursos.values
m = pr.margen_usd.values
def plan(factor):
    r = linprog(-m, A_ub=A, b_ub=cap * factor, bounds=list(zip([0] * 3, pr.demanda_dia)), method="highs")
    return r.x
planes = {"PL optimo (100 % de capacidad)": plan(1.0), "PL con holgura (90 %)": plan(0.9), "Producir todo lo pedido": pr.demanda_dia.values.astype(float)}

filas = []
for nombre, x in planes.items():
    q = pr.copy(); q["prob"] = x / x.sum()
    res = []
    for s in range(15):
        l = Linea(p, q, ia_min=480 / x.sum(), semilla=600 + s, plazo_min=60); r = l.correr()
        pz = pd.DataFrame(l.piezas); b = pz[pz.t_sal.notna() & ~pz.defecto]
        por_prod = b.producto.value_counts().reindex(pr.producto, fill_value=0).values
        e = economia(l, r, c, pr)
        res.append([*por_prod, e["ingreso"], e["utilidad"], r["ciclo_medio"], r["wip_prom"]])
    mu = np.mean(res, axis=0)
    filas.append({"plan": nombre, "planeadas": x.sum(), "entregadas_buenas": mu[:3].sum(),
                  "margen_modelo": m @ x, "ingreso_simulado": mu[3], "brecha_%": (mu[3] / (m @ x) - 1) * 100,
                  "utilidad_sim": mu[4], "ciclo": mu[5], "wip": mu[6]})
d = pd.DataFrame(filas).set_index("plan")
print(d.round(1).to_string())
print("\nPlan optimo del modelo:", dict(zip(pr.producto, planes["PL optimo (100 % de capacidad)"].round(1).tolist())))
print("La solucion matematica asume tiempos fijos y 100 % de calidad; el gemelo agrega variabilidad, fallas y defectos: el ingreso simulado queda por debajo del modelo.")
mejor = d.utilidad_sim.idxmax()
print(f"Mayor utilidad simulada: '{mejor}'")
