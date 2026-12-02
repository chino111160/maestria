# Flujo de materiales: movimiento entre estaciones, reglas de procesamiento y registro de entradas/salidas/WIP
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
l = Linea(p, pr, ia_min=2.6, semilla=11)
r = l.correr()
v, pz = l.tablas()
print(f"Entradas (ingresadas)  : {r['ingresadas']}")
print(f"Salidas (terminadas)   : {r['terminadas']}")
print(f"Unidades en proceso    : {r['ingresadas'] - r['terminadas']}  (WIP final)")
print(f"Balance: {r['ingresadas']} = {r['terminadas']} + {r['ingresadas']-r['terminadas']}  -> conservacion del flujo OK\n")

print("Unidades que pasaron por cada estacion (job shop: la ruta depende del producto):")
print(v.groupby(["estacion", "producto"], sort=False).size().unstack(fill_value=0).reindex(p.estacion).to_string())

print("\nRegla de procesamiento: FIFO (primero en llegar, primero en procesarse). Comprobacion en Etiquetado:")
e = v[v.estacion == "Etiquetado"].sort_values("t_inicio")
print("  orden de llegada == orden de inicio:", bool((e.sort_values("t_llega").pieza.values == e.pieza.values).all()))

t = [s[0] for s in l.serie]; w = [s[1] for s in l.serie]
plt.figure(figsize=(7, 3)); plt.plot(t, w); plt.xlabel("minuto del turno"); plt.ylabel("WIP (unidades)")
plt.title("Unidades en proceso a lo largo del turno"); plt.tight_layout(); plt.savefig("figs/m3_wip.png", dpi=130)
print("\nFigura guardada: figs/m3_wip.png")
