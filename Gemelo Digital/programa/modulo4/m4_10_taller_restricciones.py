# TALLER: incorporar una parada, simular el cuello de botella, evaluar una alternativa de mejora e interpretar
import pandas as pd
from gd import cargar_parametros, replicar

p = cargar_parametros()
parada = p.copy()
parada.loc[parada.estacion == "Etiquetado", ["mtbf_min", "mttr_min"]] = [150, 40]       # etiquetadora poco confiable
alt1 = parada.copy(); alt1.loc[alt1.estacion == "Etiquetado", "recursos"] = 2            # 2a etiquetadora
alt2 = parada.copy(); alt2.loc[alt2.estacion == "Etiquetado", ["tiempo_proceso_min", "mttr_min"]] = [2.0, 15]   # modernizar/mantener
casos = {"Base": p, "Con parada (MTBF 150, MTTR 40)": parada, "Alt 1: 2a etiquetadora": alt1, "Alt 2: acelerar + mantenimiento": alt2}
filas = []
for nombre, q in casos.items():
    df, res = replicar(q, 20, semilla0=700, ia_min=2.0)
    e = pd.concat([r["estaciones"].set_index("estacion") for r in res]).groupby(level=0).mean().loc["Etiquetado"]
    filas.append({"escenario": nombre, "terminadas": df.terminadas.mean(), "ciclo": df.ciclo_medio.mean(),
                  "cola_Etiq": e.cola_media, "disp_Etiq": e.disp, "oee_Etiq": e.oee})
d = pd.DataFrame(filas).set_index("escenario")
print(d.round(2).to_string())
b, c = d.loc["Base", "terminadas"], d.loc["Con parada (MTBF 150, MTTR 40)", "terminadas"]
print(f"\nLa parada cuesta {b-c:.0f} u/turno ({(b-c)/b:.1%}).")
for k in ("Alt 1: 2a etiquetadora", "Alt 2: acelerar + mantenimiento"):
    print(f"{k}: recupera {d.loc[k,'terminadas']-c:+.0f} u/turno frente a la situacion con parada")
print("Interpretacion: la alternativa que mas sube la produccion no siempre es la mas barata; el costo se evalua en el modulo 6.")
