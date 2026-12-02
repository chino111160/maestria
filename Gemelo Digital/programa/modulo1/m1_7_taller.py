# TALLER: modelamiento de un proceso industrial -> tabla de parametros estocasticos y capacidad
import pandas as pd
from scipy import stats

obs = pd.read_csv("datos/tiempos_observados.csv")       # 40 cronometrajes por estacion
tabla = obs.groupby("estacion", sort=False).tiempo_min.agg(n="count", media="mean", desv="std", minimo="min", maximo="max")
tabla["ic95"] = [stats.t.ppf(.975, n - 1) * s / n ** .5 for n, s in zip(tabla.n, tabla.desv)]
tabla["cv"] = tabla.desv / tabla.media
tabla["normal_p"] = [stats.shapiro(g.tiempo_min).pvalue for _, g in obs.groupby("estacion", sort=False)]
tabla["cap_h"] = 60 / tabla.media
print(tabla.round(3).to_string())

rec = pd.read_csv("datos/linea_botellas.csv").set_index("estacion").recursos
tabla["recursos"] = rec
tabla["cap_h_aprox"] = tabla.cap_h * tabla.recursos
restr = tabla.cap_h_aprox.idxmin()
print(f"\nCapacidad aproximada de la linea: {tabla.cap_h_aprox.min():.1f} u/h ({tabla.cap_h_aprox.min()*8:.0f} u/turno)")
print(f"Restriccion a analizar en los siguientes modulos: {restr}")
print(f"Segunda restriccion: {tabla.cap_h_aprox.nsmallest(2).index[1]} ({tabla.cap_h_aprox.nsmallest(2).iloc[1]:.1f} u/h)")

out = tabla[["media", "desv", "recursos"]].rename(columns={"media": "tiempo_medio_min", "desv": "desv_min"})
out.to_csv("datos/parametros_estimados.csv")
print("\nGuardado datos/parametros_estimados.csv (entrada para el modulo 2 y 3)")
