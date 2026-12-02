# TALLER: ejecutar tres escenarios operativos, comparar indicadores, elegir una alternativa y concluir tecnicamente
import pandas as pd
from gd import cargar_parametros, replicar, modificar

p = cargar_parametros()
def con(*cambios):
    return modificar(p, {(e, col): v for e, col, v in cambios})
escenarios = {
    "Operativo 1 - Situacion actual":          dict(q=p, ia=2.0),
    "Operativo 2 - 2a etiquetadora":           dict(q=con(("Etiquetado", "recursos", 2)), ia=2.0),
    "Operativo 3 - 2a etiq. + 2a llenadora":   dict(q=con(("Etiquetado", "recursos", 2), ("Llenado", "recursos", 2)), ia=2.0),
}
filas = []
for n, e in escenarios.items():
    df, res = replicar(e["q"], 20, semilla0=9900, ia_min=e["ia"])
    u = pd.concat([r["estaciones"].set_index("estacion").util for r in res], axis=1).mean(axis=1)
    ing = sum(r["ingresadas"] for r in res) / 20
    filas.append({"escenario": n, "pedidas": ing, "terminadas": df.terminadas.mean(), "cumple_%": df.terminadas.mean() / ing * 100,
                  "ciclo": df.ciclo_medio.mean(), "wip": df.wip_prom.mean(), "util_max": u.max(), "estacion_critica": u.idxmax()})
d = pd.DataFrame(filas).set_index("escenario")
print(d.round(1).to_string())

ok = d[(d["cumple_%"] >= 90) & (d.ciclo <= 30)]
print("\nCriterio tecnico: cumplimiento >= 90 % y ciclo <= 30 min ->", list(ok.index) or "ninguno")
sel = ok.index[0] if len(ok) else d.terminadas.idxmax()
print(f"Alternativa seleccionada: {sel}")
a, b, c = d.index
print(f"Conclusion tecnica: con la situacion actual solo se cumple el {d.loc[a,'cumple_%']:.0f} % de los pedidos y el ciclo es {d.loc[a,'ciclo']:.0f} min (Etiquetado saturado).")
print(f"Duplicar Etiquetado sube el cumplimiento a {d.loc[b,'cumple_%']:.0f} % y baja el ciclo a {d.loc[b,'ciclo']:.0f} min; el cuello pasa a {d.loc[b,'estacion_critica']}.")
print(f"Sumar una segunda llenadora llega a {d.loc[c,'cumple_%']:.0f} % con ciclo {d.loc[c,'ciclo']:.0f} min, pero con una maquina mas: decidir con costos (modulo 6).")
