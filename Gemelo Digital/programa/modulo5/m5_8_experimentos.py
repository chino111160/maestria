# Ejecucion de experimentos con Python y SimPy: automatizar corridas, registrar resultados por escenario y organizarlos con Pandas
import itertools
import pandas as pd
from gd import Linea, cargar_parametros

p = cargar_parametros()
factores = {"ia_min": [2.4, 2.0, 1.8], "recursos_etiq": [1, 2], "mttr_mult": [1.0, 0.5]}
REPS = 5
filas = []
for ia, rec, mm in itertools.product(*factores.values()):
    q = p.astype({"recursos": float, "mttr_min": float}); i = q.estacion == "Etiquetado"
    q.loc[i, "recursos"] = rec; q.loc[:, "mttr_min"] = q.mttr_min * mm
    for s in range(REPS):
        r = Linea(q, ia_min=ia, semilla=8000 + s).correr()
        filas.append({"ia_min": ia, "recursos_etiq": rec, "mttr_mult": mm, "semilla": 8000 + s,
                      **{k: r[k] for k in ("terminadas", "ciclo_medio", "espera_media", "wip_prom")}})
df = pd.DataFrame(filas)
df.round(2).to_csv("datos/experimentos.csv", index=False)
print(f"{len(df)} corridas = {len(factores['ia_min'])}x{len(factores['recursos_etiq'])}x{len(factores['mttr_mult'])} combinaciones x {REPS} replicas -> datos/experimentos.csv\n")
print(df.head(4).round(1).to_string(index=False))

res = df.groupby(["ia_min", "recursos_etiq", "mttr_mult"]).agg(terminadas=("terminadas", "mean"), ciclo=("ciclo_medio", "mean"), wip=("wip_prom", "mean")).round(1)
print("\nResultados por combinacion (media de las replicas):")
print(res.to_string())
print("\nEfecto principal de cada factor sobre 'terminadas':")
for f in factores:
    print(f"  {f}: ", df.groupby(f).terminadas.mean().round(1).to_dict())
