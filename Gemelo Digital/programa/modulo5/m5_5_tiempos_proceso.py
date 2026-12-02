# Cambios en los tiempos de procesamiento: reduccion/incremento por estacion, efectos en el ciclo y operaciones criticas
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
N = 12
base, _ = replicar(p, N, semilla0=5000, ia_min=2.0)
print(f"Base (ia=2.0): terminadas {base.terminadas.mean():.1f} | ciclo {base.ciclo_medio.mean():.1f}\n")
filas = []
for e in p.estacion:
    fila = {"estacion": e}
    for cambio in (-20, +20):
        q = p.copy(); f = 1 + cambio / 100
        q.loc[q.estacion == e, ["tiempo_proceso_min", "desv_min"]] *= f
        df, _ = replicar(q, N, semilla0=5000, ia_min=2.0)
        fila[f"term_{cambio:+d}%"] = df.terminadas.mean() - base.terminadas.mean()
        fila[f"ciclo_{cambio:+d}%"] = df.ciclo_medio.mean() - base.ciclo_medio.mean()
    filas.append(fila)
d = pd.DataFrame(filas).set_index("estacion")
print("Variacion respecto al base (unidades por turno y minutos de ciclo):")
print(d.round(1).to_string())
crit = d["term_-20%"].sort_values(ascending=False)
print("\nOperaciones criticas (mas produccion ganada al reducir 20 % su tiempo):", list(crit.index[:2]))
print("Reducir el tiempo de una estacion que NO es cuello apenas cambia la produccion.")
