"""Modulo 1 - Capacidad por estacion y cuello de botella (datos -> pandas)."""
import pandas as pd

df = pd.read_csv("datos/linea_botellas.csv")
df["disponibilidad"] = df.mtbf_min / (df.mtbf_min + df.mttr_min)
df["cap_nominal_h"] = 60 / df.tiempo_proceso_min * df.recursos
df["cap_efectiva_h"] = df.cap_nominal_h * df.disponibilidad * df.calidad
cuello = df.loc[df.cap_efectiva_h.idxmin(), "estacion"]
print(df[["estacion", "cap_nominal_h", "disponibilidad", "cap_efectiva_h"]].round(2))
print(f"\nCuello de botella: {cuello} ({df.cap_efectiva_h.min():.1f} u/h)")
print(f"Tiempo de ciclo de la linea (takt posible): {3600/df.cap_efectiva_h.min():.1f} s/unidad")
