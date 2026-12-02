# Construccion de escenarios de demanda: baja, media y alta; cambio de cantidades por producto; efectos sobre el proceso
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
ESC = {"Baja (140 u/dia)": 140, "Media (175 u/dia)": 175, "Alta (220 u/dia)": 220}
MIX = {"mezcla actual 50/30/20": [0.5, 0.3, 0.2], "mas B (30/50/20)": [0.3, 0.5, 0.2], "mas C (30/20/50)": [0.3, 0.2, 0.5]}
filas = []
for mn, pesos in MIX.items():
    q = pr.copy(); q["prob"] = pesos
    for en, dia in ESC.items():
        d = evaluar(p, q, c, n=10, semilla0=300, ia_min=480 / dia, plazo_min=60)
        filas.append({"mezcla": mn, "demanda": en, "pedidas": d.ingresadas.mean(), "terminadas": d.terminadas.mean(),
                      "cumple_%": d.terminadas.mean() / d.ingresadas.mean() * 100, "ciclo": d.ciclo_medio.mean(), "utilidad": d.utilidad.mean()})
t = pd.DataFrame(filas)
print(t.round(1).to_string(index=False))
print("\nEfecto de la mezcla a demanda alta (utilidad USD/turno):")
print(t[t.demanda.str.startswith("Alta")].set_index("mezcla").utilidad.round(0).to_dict())
print("Mas producto B (mayor margen) mejora la utilidad, pero B consume mas minutos de cuello: el cumplimiento cae.")
