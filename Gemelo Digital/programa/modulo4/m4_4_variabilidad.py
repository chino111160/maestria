# Variabilidad de tiempos de procesamiento: tiempos constantes vs variables y su efecto en los resultados
import pandas as pd
from gd import cargar_parametros, replicar, resumen

p = cargar_parametros()
print("Mismo promedio de tiempos, distinta variabilidad (factor sobre la desviacion del CSV); sin fallas; ia = 2.8 min; 20 replicas\n")
filas = []
for f in (0.0, 1.0, 2.0, 3.0):
    df, _ = replicar(p, 20, ia_min=2.8, fallas=False, factor_desv=f, llegadas="fija" if f == 0 else "exp")
    r = resumen(df)
    filas.append({"factor_desv": f, "cv_Etiquetado": round(0.40 * f / 2.4, 2),
                  "terminadas": f"{r.media.terminadas:.1f} +/- {r.ic95.terminadas:.1f}",
                  "ciclo": f"{r.media.ciclo_medio:.1f} +/- {r.ic95.ciclo_medio:.1f}",
                  "espera": f"{r.media.espera_media:.1f} +/- {r.ic95.espera_media:.1f}",
                  "wip": f"{r.media.wip_prom:.1f} +/- {r.ic95.wip_prom:.1f}"})
print(pd.DataFrame(filas).to_string(index=False))
print("\nNota: con factor 0 las llegadas tambien se fijan (D/D/1): no hay ninguna aleatoriedad y no se forma cola.")

print("\nSolo variabilidad de los tiempos (llegadas aleatorias siempre):")
for f in (0.0, 2.0, 4.0):
    df, _ = replicar(p, 20, ia_min=2.8, fallas=False, factor_desv=f)
    print(f"  factor {f}: espera media {df.espera_media.mean():5.2f} min | ciclo {df.ciclo_medio.mean():5.2f} min")
