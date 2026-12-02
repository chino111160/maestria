# Simulacion de cambios en la demanda: efectos sobre produccion y tiempos; brechas entre demanda y capacidad
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
base_ia = 2.6
filas = []
for delta in (-20, 0, 20, 40, 60):
    ia = base_ia / (1 + delta / 100)
    df, res = replicar(p, 20, semilla0=4000, ia_min=ia)
    ing = sum(r["ingresadas"] for r in res) / 20
    filas.append({"demanda": f"{delta:+d}%", "ia_min": round(ia, 2), "pedidas": ing, "terminadas": df.terminadas.mean(),
                  "brecha_u": ing - df.terminadas.mean(), "cumplimiento_%": df.terminadas.mean() / ing * 100,
                  "ciclo": df.ciclo_medio.mean(), "wip": df.wip_prom.mean()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
cap = 60 / 2.4 * 0.935 * 0.96 * 8
print(f"\nCapacidad efectiva del cuello (Etiquetado) ~ {cap:.0f} u/turno (modulo 1).")
print("Mientras la demanda esta por debajo de la capacidad, cumple; al superarla la produccion se aplana y la brecha y el ciclo crecen.")
