# Configuracion de parametros de entrada: importar CSV, preparar con Pandas, cantidades, tiempos y condiciones iniciales
import pandas as pd
from gd import Linea

p = pd.read_csv("datos/linea_botellas.csv")
print("Tipos de datos leidos:\n", p.dtypes.to_string())

# Validacion de la tabla antes de simular
errores = []
if (p.tiempo_proceso_min <= 0).any(): errores.append("tiempos <= 0")
if (p.desv_min < 0).any(): errores.append("desviaciones negativas")
if not p.calidad.between(0, 1).all(): errores.append("calidad fuera de [0,1]")
if p.isna().any().any(): errores.append("valores faltantes")
print("\nValidacion:", "sin errores" if not errores else errores)

# Parametros derivados con Pandas
p["cv"] = p.desv_min / p.tiempo_proceso_min
print("\nCoeficiente de variacion por estacion:", p.set_index("estacion").cv.round(2).to_dict())

# Cantidades, tiempos y condiciones iniciales
cond = {"ia_min": 2.6, "t_sim": 480, "wip_inicial": 0}
print("\nCondiciones iniciales y efecto del WIP inicial (media de 8 semillas):")
for w in (0, 10, 25):
    v = [Linea(p, **{**cond, "wip_inicial": w}, semilla=80 + s).correr() for s in range(8)]
    print(f"  WIP inicial {w:2d}: terminadas {sum(r['terminadas'] for r in v)/8:6.1f} | ciclo medio {sum(r['ciclo_medio'] for r in v)/8:6.1f} min")
print("\nEl arranque con la linea llena (WIP) altera el ciclo medio: por eso se define la condicion inicial explicitamente.")
