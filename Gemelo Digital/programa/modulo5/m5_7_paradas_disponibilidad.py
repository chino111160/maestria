# Evaluacion de paradas y disponibilidad de equipos: escenarios con interrupciones y comparacion de condiciones de disponibilidad
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
filas = []
for A in (0.99, 0.95, 0.90, 0.85, 0.80, 0.70):
    q = p.astype({"mtbf_min": float, "mttr_min": float}); i = q.estacion == "Etiquetado"
    q.loc[i, "mttr_min"] = 30                                # reparacion fija de 30 min
    q.loc[i, "mtbf_min"] = 30 * A / (1 - A)                  # MTBF que produce esa disponibilidad
    df, res = replicar(q, 15, semilla0=7000, ia_min=2.6)
    paro = sum(r["estaciones"].set_index("estacion").paro_min["Etiquetado"] for r in res) / 15
    filas.append({"A_objetivo": A, "mtbf": round(q.loc[i, "mtbf_min"].iloc[0]), "paro_min_turno": paro, "terminadas": df.terminadas.mean(),
                  "ciclo": df.ciclo_medio.mean(), "espera": df.espera_media.mean()})
d = pd.DataFrame(filas)
print(d.round({"A_objetivo": 2, "mtbf": 0, "paro_min_turno": 1, "terminadas": 1, "ciclo": 1, "espera": 1}).to_string(index=False))
print(f"\nPerder 10 puntos de disponibilidad (0.99 -> 0.90) cuesta {d.terminadas.iloc[0]-d.terminadas.iloc[2]:.0f} u/turno y sube el ciclo {d.ciclo.iloc[2]/d.ciclo.iloc[0]-1:+.0%}")
fig, ax = plt.subplots(1, 2, figsize=(8, 3))
ax[0].plot(d.A_objetivo, d.terminadas, "o-"); ax[0].set_xlabel("disponibilidad Etiquetado"); ax[0].set_ylabel("terminadas")
ax[1].plot(d.A_objetivo, d.ciclo, "o-", c="#e45756"); ax[1].set_xlabel("disponibilidad Etiquetado"); ax[1].set_ylabel("ciclo medio (min)")
plt.tight_layout(); plt.savefig("figs/m5_disponibilidad.png", dpi=130)
