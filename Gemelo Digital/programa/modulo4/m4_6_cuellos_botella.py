# Identificacion de cuellos de botella: comparacion de capacidades, etapas restrictivas, acumulaciones y retrasos
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
df, res = replicar(p, 20, ia_min=2.2)
est = pd.concat([r["estaciones"].set_index("estacion") for r in res]).groupby(level=0, sort=False).mean()
cap = (60 / p.set_index("estacion").tiempo_proceso_min * p.set_index("estacion").recursos)
est["cap_nominal_h"] = cap
tabla = est[["cap_nominal_h", "util", "cola_media", "espera_media", "disp"]].round(2)
print(tabla.to_string())

print("\nCriterios de deteccion:")
print("  1) menor capacidad nominal      :", tabla.cap_nominal_h.idxmin())
print("  2) mayor utilizacion            :", tabla.util.idxmax())
print("  3) mayor cola antes de la etapa :", tabla.cola_media.idxmax())
print("  4) mayor espera                 :", tabla.espera_media.idxmax())

print("\nDonde se acumula el WIP (cola media, unidades):", tabla.cola_media.round(1).to_dict())

# El cuello se desplaza al mejorar la primera restriccion
q = p.copy(); q.loc[q.estacion == "Etiquetado", "tiempo_proceso_min"] = 1.5
df2, res2 = replicar(q, 20, ia_min=2.2)
est2 = pd.concat([r["estaciones"].set_index("estacion") for r in res2]).groupby(level=0, sort=False).mean()
print("\nTras acelerar Etiquetado a 1.5 min:")
print(est2[["util", "cola_media"]].round(2).to_string())
print(f"Nuevo cuello (mayor utilizacion y cola): {est2.cola_media.idxmax()} | produccion {df.terminadas.mean():.0f} -> {df2.terminadas.mean():.0f}")

fig, ax = plt.subplots(1, 2, figsize=(9, 3))
tabla.util.plot.bar(ax=ax[0], rot=30, color="#4c78a8"); ax[0].set_title("Utilizacion"); ax[0].set_ylim(0, 1)
tabla.cola_media.plot.bar(ax=ax[1], rot=30, color="#e45756"); ax[1].set_title("Cola media (u)")
plt.tight_layout(); plt.savefig("figs/m4_cuello.png", dpi=130)
