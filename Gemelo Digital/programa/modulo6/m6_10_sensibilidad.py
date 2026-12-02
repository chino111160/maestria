# Analisis de sensibilidad: cambios en demanda, costos y recursos; variables de mayor efecto; estabilidad de las alternativas
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, evaluar, modificar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
N = 10
def utilidad(params=p, prod=pr, cost=c, ia=2.2):
    return evaluar(params, prod, cost, n=N, semilla0=800, ia_min=ia, plazo_min=60).utilidad.mean()

base = utilidad()
print(f"Utilidad base: {base:.1f} USD/turno\n")
def escala(df, col, f): d = df.copy(); d[col] = d[col] * f; return d
casos = {
    "Demanda (ritmo de pedidos)":  lambda f: utilidad(ia=2.2 / f),
    "Margen de los productos":     lambda f: utilidad(prod=escala(pr, "margen_usd", f)),
    "Tiempo de Etiquetado":        lambda f: utilidad(params=modificar(p, {("Etiquetado", "tiempo_proceso_min"): 2.4 * f})),
    "Tiempo de Llenado":           lambda f: utilidad(params=modificar(p, {("Llenado", "tiempo_proceso_min"): 1.8 * f})),
    "MTTR de todas las maquinas":  lambda f: utilidad(params=p.assign(mttr_min=p.mttr_min * f)),
    "Costo hora-maquina":          lambda f: utilidad(cost=escala(c, "costo_maquina_h", f)),
    "Costo de mano de obra":       lambda f: utilidad(cost=escala(c, "costo_operario_h", f)),
}
filas = []
for n, fn in casos.items():
    lo, hi = fn(0.8), fn(1.2)
    filas.append({"parametro": n, "utilidad_-20%": lo, "utilidad_+20%": hi, "rango": abs(hi - lo)})
t = pd.DataFrame(filas).sort_values("rango", ascending=False).set_index("parametro")
print(t.round(1).to_string())
print("\nVariables con mayor efecto:", list(t.index[:3]))

ax = plt.figure(figsize=(7, 3.2)).gca()
for k, (n, r) in enumerate(t[::-1].iterrows()):
    ax.barh(k, r["utilidad_+20%"] - base, left=base, color="#4c78a8"); ax.barh(k, r["utilidad_-20%"] - base, left=base, color="#e45756")
ax.set_yticks(range(len(t))); ax.set_yticklabels(t.index[::-1]); ax.axvline(base, c="k", lw=.8); ax.set_xlabel("utilidad USD/turno (azul: +20 %, rojo: -20 %)")
plt.tight_layout(); plt.savefig("figs/m6_tornado.png", dpi=130)

print("\nESTABILIDAD DE LAS ALTERNATIVAS (utilidad USD/turno) segun demanda y mantenimiento:")
alt = {"2a etiquetadora": modificar(p, {("Etiquetado", "recursos"): 2}), "Etiquetado -15 % tiempo": modificar(p, {("Etiquetado", "tiempo_proceso_min"): 2.04})}
filas = []
for dem in (0.8, 1.0, 1.2):
    for mt in (0.5, 1.0, 2.0):
        fila = {"demanda": f"x{dem}", "MTTR": f"x{mt}", "base": utilidad(params=p.assign(mttr_min=p.mttr_min * mt), ia=2.2 / dem)}
        for n, q in alt.items(): fila[n] = utilidad(params=q.assign(mttr_min=q.mttr_min * mt), ia=2.2 / dem)
        fila["ganadora"] = max(("base", *alt), key=lambda k: fila[k])
        filas.append(fila)
print(pd.DataFrame(filas).round(0).to_string(index=False))
