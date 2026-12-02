# Arquitectura logica del gemelo: entradas -> parametros -> modelo -> resultados; flow shop vs job shop
import pandas as pd

est = pd.read_csv("datos/linea_botellas.csv")
prod = pd.read_csv("datos/productos.csv")
print("ENTRADAS      : llegadas (ritmo de pedidos), mezcla de productos, turno (480 min)")
print("PARAMETROS    : tabla de estaciones (tiempos, desv., setup, MTBF/MTTR, recursos, calidad)")
print("MODELO        : estaciones = Resource, piezas = procesos, rutas por producto")
print("RESULTADOS    : produccion, ciclo, esperas, WIP, utilizacion, OEE\n")

print("Rutas por producto:")
for r in prod.itertuples():
    print(f"  {r.producto:<15} {r.ruta}   (factor de tiempo {r.factor_tiempo}, mezcla {r.prob:.0%})")

orden = list(est.estacion)
tipo = "FLOW SHOP (todos siguen la misma ruta)" if prod.ruta.nunique() == 1 else "JOB SHOP (rutas distintas segun el producto)"
print("\nClasificacion:", tipo)

# Matriz producto x estacion: 1 si la ruta pasa por la estacion
M = pd.DataFrame({r.producto: [int(e in r.ruta.split(">")) for e in orden] for r in prod.itertuples()}, index=orden).T
print("\nMatriz de rutas (1 = visita la estacion):\n", M.to_string())

# Carga esperada por estacion para 200 piezas: visitas esperadas x tiempo
carga = pd.Series(0.0, index=orden)
for r in prod.itertuples():
    for e in r.ruta.split(">"):
        carga[e] += 200 * r.prob * est.set_index("estacion").tiempo_proceso_min[e] * r.factor_tiempo
cap = est.set_index("estacion").recursos * 480
print("\nCarga de trabajo esperada para 200 piezas/turno (min) vs capacidad (min):")
print(pd.DataFrame({"carga_min": carga.round(0), "capacidad_min": cap, "ocupacion": (carga / cap).round(2)}).to_string())
