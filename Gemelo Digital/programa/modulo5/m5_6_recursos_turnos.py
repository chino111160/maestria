# Simulacion de cambios en recursos y turnos: recursos adicionales, variacion de disponibilidad y alternativas de asignacion
import pandas as pd
from gd import cargar_parametros, replicar, modificar

p = cargar_parametros()
def con(q, e, col, v): return modificar(q, {(e, col): v})

alts = {
    "Base (1 turno de 8 h)":                (p, dict(t_sim=480)),
    "2a etiquetadora":                      (con(p, "Etiquetado", "recursos", 2), dict(t_sim=480)),
    "2a llenadora":                         (con(p, "Llenado", "recursos", 2), dict(t_sim=480)),
    "2a etiquetadora + 2a llenadora":       (con(con(p, "Etiquetado", "recursos", 2), "Llenado", "recursos", 2), dict(t_sim=480)),
    "Turno extendido (10 h)":               (p, dict(t_sim=600)),
    "Dos turnos (16 h)":                    (p, dict(t_sim=960)),
}
filas = []
for n, (q, kw) in alts.items():
    df, res = replicar(q, 12, semilla0=6000, ia_min=1.9, **kw)
    horas = kw["t_sim"] / 60
    u = pd.concat([r["estaciones"].set_index("estacion").util for r in res], axis=1).mean(axis=1)
    filas.append({"alternativa": n, "terminadas": df.terminadas.mean(), "u_por_hora": df.terminadas.mean() / horas,
                  "ciclo": df.ciclo_medio.mean(), "util_max": u.max(), "util_Etiq": u["Etiquetado"], "util_Llen": u["Llenado"]})
print("Demanda alta (ia=1.9), 12 replicas\n")
print(pd.DataFrame(filas).round(2).to_string(index=False))

print("\nVariacion de la disponibilidad operativa: MTBF de Etiquetado")
for mtbf in (720, 360, 180, 90):
    q = con(p, "Etiquetado", "mtbf_min", mtbf)
    df, _ = replicar(q, 12, semilla0=6000, ia_min=2.4)
    print(f"  MTBF {mtbf:4d} (A teorica {mtbf/(mtbf+25):.3f}): terminadas {df.terminadas.mean():6.1f} | ciclo {df.ciclo_medio.mean():6.1f}")
print("\nUn turno mas largo no reduce el ciclo (solo suma produccion); un recurso extra en el cuello si lo reduce.")
