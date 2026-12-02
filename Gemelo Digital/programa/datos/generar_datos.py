"""Genera los datos SINTETICOS del programa (semilla fija; no son datos de una planta real).
Ejecutar desde programa/:  PYTHONPATH=. python datos/generar_datos.py"""
import numpy as np, pandas as pd
from gd import Linea, cargar_parametros

rng = np.random.default_rng(11)
p = cargar_parametros()

# 1) Tiempos cronometrados (40 mediciones por estacion)
filas = []
for r in p.itertuples():
    t = np.clip(rng.normal(r.tiempo_proceso_min, r.desv_min, 40), 0.3, None)
    filas += [(r.estacion, k + 1, round(float(x), 2)) for k, x in enumerate(t)]
pd.DataFrame(filas, columns=["estacion", "medicion", "tiempo_min"]).to_csv("datos/tiempos_observados.csv", index=False)

# 2) Registro de turnos "sucio" (faltantes, negativos, mayusculas/espacios, duplicado)
est = list(p.estacion); prod = ["A_500ml", "B_1L", "C_sin_etiqueta"]
reg = []
for d in range(1, 9):
    for turno in ("T1", "T2"):
        e = est[(d + (turno == "T2")) % 5]
        reg.append([f"2026-11-{d:02d}", turno, e, prod[(d + len(reg)) % 3],
                    int(rng.integers(150, 260)), round(float(rng.normal(480, 6)), 1), int(rng.integers(0, 45))])
df = pd.DataFrame(reg, columns=["fecha", "turno", "estacion", "producto", "cantidad", "tiempo_turno_min", "parada_min"])
df.loc[2, "cantidad"] = np.nan; df.loc[7, "cantidad"] = np.nan
df.loc[4, "tiempo_turno_min"] = -480.0
df.loc[9, "estacion"] = " llenado "; df.loc[12, "estacion"] = "ETIQUETADO"
df.loc[14, "parada_min"] = 700
df = pd.concat([df, df.iloc[[5]]], ignore_index=True)
df.to_csv("datos/registro_turnos.csv", index=False)

# 3) Demanda historica semanal (52 semanas, tendencia + estacionalidad + ruido)
sem = np.arange(1, 53)
dem = 720 + 4 * sem + 110 * np.cos(2 * np.pi * sem / 52) + rng.normal(0, 30, 52)
pd.DataFrame({"semana": sem, "demanda_u": dem.round().astype(int)}).to_csv("datos/demanda_historica.csv", index=False)

# 4) "Planta real": 20 turnos de la linea con parametros ligeramente distintos a los del modelo
real = p.copy()
real.loc[real.estacion == "Etiquetado", "tiempo_proceso_min"] = 2.5
real.loc[real.estacion == "Llenado", "mtbf_min"] = 270
filas = []
for k in range(20):
    r = Linea(real, ia_min=2.0, semilla=9000 + k).correr()
    filas.append([k + 1, r["terminadas"], round(r["ciclo_medio"], 1), round(r["wip_prom"], 1)])
pd.DataFrame(filas, columns=["turno", "terminadas", "ciclo_medio_min", "wip_prom"]).to_csv("datos/produccion_real.csv", index=False)
print("datos generados")
