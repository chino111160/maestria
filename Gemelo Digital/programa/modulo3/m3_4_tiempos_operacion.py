# Parametrizacion de tiempos: procesamiento, preparacion (setup) y espera/transferencia
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
print("Efecto del setup al cambiar de producto (mezcla aleatoria 50/30/20, sin fallas, 8 h, 10 semillas)\n")
filas = []
for ia in (6.0, 4.0, 3.0):
    for setup in (False, True):
        for s in range(10):
            r = Linea(p, pr, ia_min=ia, setup=setup, fallas=False, semilla=40 + s).correr()
            filas.append({"ia_min": ia, "setup": setup, "terminadas": r["terminadas"], "ciclo": r["ciclo_medio"], "espera": r["espera_media"]})
print(pd.DataFrame(filas).groupby(["ia_min", "setup"], sort=False).mean().round(1).to_string())

l = Linea(p, pr, ia_min=6.0, setup=True, fallas=False, semilla=7); l.correr()
v, _ = l.tablas()
print("\nDescomposicion del tiempo por estacion (min promedio por visita), ia=6.0 con setup, 1 corrida:")
t = v.groupby("estacion", sort=False)[["t_cola", "t_setup", "t_proceso"]].mean().round(2)
t["bloqueo"] = (v.assign(b=v.t_salida - v.t_fin).groupby("estacion", sort=False).b.mean()).round(2)
print(t.to_string())
e = v[v.estacion == "Etiquetado"]
print(f"\nSetups en Etiquetado: {int((e.t_setup > 0).sum())} de {len(e)} visitas (cada cambio de producto cuesta 8 min)")
print("Con mezcla aleatoria, el setup consume capacidad: por eso se agrupan lotes del mismo producto (campanas).")
