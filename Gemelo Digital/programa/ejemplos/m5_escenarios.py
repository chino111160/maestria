"""Modulo 5 - Experimentos: barrido de escenarios con replicas y tabla comparativa (Pandas)."""
import pandas as pd
from m3_linea import construir_y_correr

base = pd.read_csv("datos/linea_botellas.csv")
def escenario(nombre, demanda, mod=None):
    p = base.copy()
    if mod: mod(p)
    filas = [construir_y_correr(p, demanda_min=demanda, semilla=s) for s in range(10)]
    return {"escenario": nombre,
            "terminadas": sum(f["terminadas"] for f in filas)/10,
            "ciclo_min": sum(sum(f["ciclo"])/len(f["ciclo"]) for f in filas)/10,
            "wip_max": sum(f["wip_max"] for f in filas)/10}

def mas_etiquetadoras(p): p.loc[p.estacion == "Etiquetado", "recursos"] = 2
def etiquetado_rapido(p): p.loc[p.estacion == "Etiquetado", "tiempo_proceso_min"] = 1.8

res = pd.DataFrame([
    escenario("Base (demanda 2.0 min)", 2.0),
    escenario("Demanda alta (1.6 min)", 1.6),
    escenario("Alta + 2do etiquetador", 1.6, mas_etiquetadoras),
    escenario("Alta + etiquetado -25% t", 1.6, etiquetado_rapido),
])
print(res.round(1).to_string(index=False))
