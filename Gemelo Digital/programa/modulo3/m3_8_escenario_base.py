# Ejecucion del escenario base: configuracion, ejecucion completa, registro de produccion y tiempos operativos
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos, replicar, resumen

p, pr = cargar_parametros(), cargar_productos()
BASE = dict(ia_min=2.6, t_sim=480, buffer_cap=None, fallas=True, setup=False)
print("Escenario base:", BASE, "| mezcla:", dict(zip(pr.producto, pr.prob)))

r = Linea(p, pr, semilla=100, **BASE).correr()
print("\nUna corrida (semilla 100):")
print({k: round(v, 2) for k, v in r.items() if k != "estaciones"})

df, res = replicar(p, 20, productos=pr, **BASE)
print("\n20 replicas (media +/- IC95):")
print(resumen(df).round(2).to_string())

est = pd.concat([x["estaciones"].set_index("estacion") for x in res]).groupby(level=0, sort=False).mean()
print("\nIndicadores por estacion (promedio de 20 replicas):")
print(est[["piezas", "util", "cola_media", "espera_media", "paro_min"]].round(2).to_string())
df.round(2).to_csv("datos/resultados_escenario_base.csv", index=False)
