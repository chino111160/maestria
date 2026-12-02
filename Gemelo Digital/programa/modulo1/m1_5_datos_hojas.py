# Organizacion de datos industriales como en una hoja de calculo (filas = registros, columnas = variables)
import pandas as pd

h = pd.DataFrame({
    "fecha": ["2026-11-02"] * 3 + ["2026-11-03"] * 3,
    "producto": ["A_500ml", "B_1L", "C_sin_etiqueta"] * 2,
    "cantidad": [320, 210, 140, 300, 190, 160],
    "minutos": [155, 128, 80, 148, 118, 91],
})
print(h.to_string(index=False))

# Equivalentes a formulas de Excel
h["min_por_unidad"] = h.minutos / h.cantidad                      # =D2/C2
print("\n=SUMA(C:C)       ->", h.cantidad.sum())
print("=PROMEDIO(D:D)   ->", round(h.minutos.mean(), 1))
print("=SUMAR.SI(B:B,\"A_500ml\",C:C) ->", h.loc[h.producto == "A_500ml", "cantidad"].sum())
print("=MAX(E:E) / =MIN(E:E) ->", round(h.min_por_unidad.max(), 3), "/", round(h.min_por_unidad.min(), 3))

print("\nTabla dinamica (cantidad y tiempo por producto):")
tp = h.groupby("producto").agg(cantidad=("cantidad", "sum"), minutos=("minutos", "sum"), dias=("fecha", "nunique"))
tp["min_por_unidad"] = (tp.minutos / tp.cantidad).round(3)
print(tp)

params = pd.read_csv("datos/linea_botellas.csv")[["estacion", "tiempo_proceso_min", "desv_min", "setup_min", "recursos"]]
print("\nTabla de parametros del proceso (lista para simular):")
print(params.to_string(index=False))
