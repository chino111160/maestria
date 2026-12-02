# Preparacion de datos: faltantes, inconsistencias sencillas y archivo CSV limpio
import numpy as np
import pandas as pd

df = pd.read_csv("datos/registro_turnos.csv")
print(f"Filas leidas: {len(df)}\n")
print("Valores faltantes por columna:\n", df.isna().sum().to_string(), sep="")
print("\nFilas duplicadas:", df.duplicated().sum())
print("Tiempos de turno no positivos:", (df.tiempo_turno_min <= 0).sum())
print("Paradas mayores que el turno:", (df.parada_min > df.tiempo_turno_min.abs()).sum())
print("Nombres de estacion distintos:", sorted(df.estacion.unique()))

# Limpieza
c = df.drop_duplicates().copy()
c["estacion"] = c.estacion.str.strip().str.capitalize()
c.loc[c.tiempo_turno_min <= 0, "tiempo_turno_min"] = np.nan
mal = c.parada_min > 480
c.loc[mal, "parada_min"] = np.nan
c["tiempo_turno_min"] = c.tiempo_turno_min.fillna(c.tiempo_turno_min.median())
c["parada_min"] = c.parada_min.fillna(c.parada_min.median())
antes = len(c); c = c.dropna(subset=["cantidad"])          # sin cantidad no hay registro util
c["cantidad"] = c.cantidad.astype(int)
print(f"\nSe descartaron {antes-len(c)} filas sin cantidad; quedan {len(c)} de {len(df)}")
print("Nombres de estacion tras limpiar:", sorted(c.estacion.unique()))
print("Imputaciones: tiempo_turno (mediana) y parada (mediana), documentadas aqui.")
c.to_csv("datos/registro_turnos_limpio.csv", index=False)
print("\nGuardado datos/registro_turnos_limpio.csv")
print(c.describe().loc[["mean", "min", "max"]].round(1).to_string())
