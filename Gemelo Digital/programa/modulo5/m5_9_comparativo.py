# Analisis comparativo de escenarios: produccion, esperas y utilizacion frente al escenario base (semillas comunes y t pareada)
import pandas as pd
from scipy import stats
from gd import cargar_parametros, replicar, modificar

p = cargar_parametros()
con = lambda c: modificar(p, c)
esc = {"Base": p,
       "A: 2a etiquetadora": con({("Etiquetado", "recursos"): 2}),
       "B: etiquetado 2.0 min": con({("Etiquetado", "tiempo_proceso_min"): 2.0}),
       "C: MTTR 12 en todas": p.assign(mttr_min=p.mttr_min / 2.0)}
N = 25
datos, res = {}, {}
for n, q in esc.items():
    datos[n], res[n] = replicar(q, N, semilla0=9000, ia_min=2.0)        # MISMAS semillas en todos los escenarios

base = datos["Base"]
filas = []
for n in list(esc)[1:]:
    d = datos[n].terminadas - base.terminadas
    t, pv = stats.ttest_rel(datos[n].terminadas, base.terminadas)
    ic = stats.t.ppf(.975, N - 1) * d.std(ddof=1) / N ** .5
    u = pd.concat([r["estaciones"].set_index("estacion").util for r in res[n]], axis=1).mean(axis=1)
    filas.append({"escenario": n, "d_terminadas": d.mean(), "ic95": ic, "p_valor": pv,
                  "d_ciclo": (datos[n].ciclo_medio - base.ciclo_medio).mean(), "d_espera": (datos[n].espera_media - base.espera_media).mean(),
                  "util_max": u.max()})
print(f"Base: terminadas {base.terminadas.mean():.1f}, ciclo {base.ciclo_medio.mean():.1f} min, espera {base.espera_media.mean():.1f} min\n")
t = pd.DataFrame(filas); t["p_valor"] = t.p_valor.map("{:.1e}".format)
print(t.round(2).to_string(index=False))
print("\nLectura: d_* = diferencia contra el base (pareada por semilla). p < 0.05 -> la mejora no es producto del azar.")
print("Limitacion: la mejora de un cuello lo desplaza al siguiente (ver util_max): evaluar siempre el sistema completo.")
