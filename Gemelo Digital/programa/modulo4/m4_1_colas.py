# Modelamiento de colas y acumulacion de productos entre estaciones
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import Linea, cargar_parametros, replicar

p = cargar_parametros()
l = Linea(p, ia_min=2.2, semilla=3)
l.correr()
t = [s[0] for s in l.serie]
colas = pd.DataFrame([s[2] for s in l.serie], index=t)
print("Cola (unidades esperando) en un instante de la corrida - minutos 60, 180, 300, 420:")
print(colas.loc[[60, 180, 300, 420]].to_string())
print("\nCola maxima por estacion:", colas.max().to_dict())

colas.plot(figsize=(8, 3.2)); plt.xlabel("minuto"); plt.ylabel("unidades en cola"); plt.tight_layout()
plt.savefig("figs/m4_colas.png", dpi=130)

print("\nEfecto de la acumulacion sobre el flujo al subir la demanda (10 replicas, sin importar fallas):")
filas = []
for ia in (3.2, 2.8, 2.6, 2.4, 2.2, 2.0):
    df, res = replicar(p, 10, ia_min=ia)
    cola_et = sum(r["estaciones"].set_index("estacion").cola_media["Etiquetado"] for r in res) / 10
    filas.append({"ia_min": ia, "terminadas": df.terminadas.mean(), "ciclo_medio": df.ciclo_medio.mean(),
                  "wip_prom": df.wip_prom.mean(), "cola_Etiquetado": cola_et})
print(pd.DataFrame(filas).round(1).to_string(index=False))
print("\nCuando la llegada se acerca al ritmo del cuello (2.4 min) la cola crece de forma no lineal; por debajo, la produccion se estanca.")
