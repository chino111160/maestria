# Interpretacion y comunicacion de resultados: tablas y graficos comparativos y recomendaciones
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, replicar, ic95, modificar

p = cargar_parametros()
con = lambda c: modificar(p, c)
esc = {"Base": p, "2a etiquetadora": con({("Etiquetado", "recursos"): 2}),
       "Etiquetado 2.0": con({("Etiquetado", "tiempo_proceso_min"): 2.0}),
       "Etiq. + Llenado rapidos": con({("Etiquetado", "tiempo_proceso_min"): 2.0, ("Llenado", "tiempo_proceso_min"): 1.5})}
filas, serie = [], {}
for n, q in esc.items():
    df, _ = replicar(q, 20, semilla0=9500, ia_min=2.0)
    serie[n] = df
    filas.append({"escenario": n, "terminadas": df.terminadas.mean(), "ic_term": ic95(df.terminadas),
                  "ciclo": df.ciclo_medio.mean(), "ic_ciclo": ic95(df.ciclo_medio), "wip": df.wip_prom.mean()})
t = pd.DataFrame(filas).set_index("escenario")
print("TABLA COMPARATIVA (media +/- IC95, 20 replicas)")
print(t.round(1).to_string())

fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
t.terminadas.plot.bar(yerr=t.ic_term, ax=ax[0], rot=20, capsize=3, color="#4c78a8"); ax[0].set_title("Unidades terminadas por turno")
t.ciclo.plot.bar(yerr=t.ic_ciclo, ax=ax[1], rot=20, capsize=3, color="#e45756"); ax[1].set_title("Tiempo de ciclo medio (min)")
plt.tight_layout(); plt.savefig("figs/m5_comparativo.png", dpi=130)

mejor = t.terminadas.idxmax(); b = t.loc["Base"]
print("\nRECOMENDACIONES (generadas desde los datos):")
for n in t.index[1:]:
    print(f"  - {n}: {t.loc[n,'terminadas']-b.terminadas:+.0f} u/turno ({t.loc[n,'terminadas']/b.terminadas-1:+.1%}), ciclo {t.loc[n,'ciclo']/b.ciclo-1:+.0%}, WIP {t.loc[n,'wip']-b.wip:+.1f}")
print(f"  => Mayor produccion: '{mejor}'. Antes de decidir falta el criterio economico (modulo 6).")
