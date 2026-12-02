# Preparacion de escenarios experimentales: escenario base, variables a modificar e indicadores comparables
import pandas as pd
from gd import cargar_parametros, replicar, resumen, modificar

p = cargar_parametros()

con = lambda c: modificar(p, c)          # copia de la tabla con cambios {(estacion, columna): valor}

ESCENARIOS = {
    "E0 base":                  dict(params=p, kw=dict(ia_min=2.2)),
    "E1 demanda +25 %":         dict(params=p, kw=dict(ia_min=1.76)),
    "E2 Etiquetado -15 % t":    dict(params=con({("Etiquetado", "tiempo_proceso_min"): 2.04}), kw=dict(ia_min=2.2)),
    "E3 2a etiquetadora":       dict(params=con({("Etiquetado", "recursos"): 2}), kw=dict(ia_min=2.2)),
    "E4 MTTR Etiquetado 25->12": dict(params=con({("Etiquetado", "mttr_min"): 12}), kw=dict(ia_min=2.2)),
}
print("Definicion de escenarios (una variable por escenario respecto del base):")
for n, e in ESCENARIOS.items():
    cambio = "ninguno" if n == "E0 base" else ("demanda: ia 2.2 -> 1.76" if "demanda" in n else
             " ; ".join(f"{c}: {p.loc[p.estacion==k,c].iloc[0]} -> {e['params'].loc[e['params'].estacion==k,c].iloc[0]}"
                        for k in p.estacion for c in p.columns[1:] if p.loc[p.estacion == k, c].iloc[0] != e["params"].loc[e["params"].estacion == k, c].iloc[0]))
    print(f"  {n:<27} -> {cambio}")
print("\nIndicadores comparables: terminadas, ciclo_medio, espera_media, wip_prom (mismas 20 semillas en todos)\n")
filas = {}
for n, e in ESCENARIOS.items():
    df, _ = replicar(e["params"], 20, semilla0=3000, **e["kw"])
    r = resumen(df)
    filas[n] = {"terminadas": f"{r.media.terminadas:.1f} +/-{r.ic95.terminadas:.1f}", "ciclo": f"{r.media.ciclo_medio:.1f} +/-{r.ic95.ciclo_medio:.1f}",
                "espera": f"{r.media.espera_media:.1f}", "wip": f"{r.media.wip_prom:.1f}"}
print(pd.DataFrame(filas).T.to_string())
