# Tiempos de produccion: procesamiento, espera entre estaciones y tiempo total aproximado
import pandas as pd

df = pd.DataFrame({
    "estacion": ["Lavado", "Llenado", "Tapado", "Etiquetado", "Empaque"],
    "t_proceso": [1.2, 1.8, 1.5, 2.4, 1.4],
    "espera_antes": [0.0, 0.6, 0.3, 4.5, 0.4],      # promedio medido en piso (min)
    "transporte": [0.0, 0.2, 0.2, 0.2, 0.3],
})
df["t_total_etapa"] = df.t_proceso + df.espera_antes + df.transporte
print(df.to_string(index=False))

va = df.t_proceso.sum(); total = df.t_total_etapa.sum()
print(f"\nTiempo de procesamiento (valor agregado): {va:.1f} min")
print(f"Tiempo total aproximado (flujo): {total:.1f} min")
print(f"Eficiencia del flujo = {va/total:.1%}  (el resto es espera y transporte)")
print(f"Mayor espera: {df.loc[df.espera_antes.idxmax(), 'estacion']} ({df.espera_antes.max()} min) -> sintoma de cuello de botella")

# Ley de Little: WIP = tasa de salida x tiempo en el sistema
tasa = 60 / 2.4 / 60                      # u/min (limitada por la etapa mas lenta)
print(f"\nLey de Little: WIP = {tasa:.3f} u/min x {total:.1f} min = {tasa*total:.1f} unidades en proceso")

# Ejercicio sencillo con datos proporcionados: orden de 120 unidades
n = 120
t_orden = df.t_proceso.sum() + (n - 1) * df.t_proceso.max()
print(f"\nOrden de {n} unidades sin esperas: {df.t_proceso.sum():.1f} + {n-1}*{df.t_proceso.max()} = {t_orden:.1f} min = {t_orden/60:.2f} h")
