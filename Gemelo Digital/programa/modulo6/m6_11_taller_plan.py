# TALLER: formular un caso industrial, ejecutar la optimizacion, evaluar el plan en el gemelo y seleccionar una alternativa
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from gd import cargar_parametros, cargar_productos, cargar_costos, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
print("CASO: pedido semanal de la linea de embotellado. Demandas (u/dia): A=110, B=70, C=50. Se puede trabajar 1 turno de 8 h.")
print("Pregunta: que plan diario conviene y si la linea puede cumplirlo?\n")

est = list(p.estacion)
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
A = np.array([[p.tiempo_proceso_min[i] * r.factor_tiempo if est[i] in r.ruta else 0.0 for r in pr.itertuples()] for i in range(len(est))])
cap = 480 * disp * p.recursos.values
m = pr.margen_usd.values
def pl(f): return linprog(-m, A_ub=A, b_ub=cap * f, bounds=list(zip([0] * 3, pr.demanda_dia)), method="highs").x

planes = {"P1 Pedido completo": pr.demanda_dia.values.astype(float), "P2 PL optimo": pl(1.0), "P3 PL con holgura 90 %": pl(0.9)}
print("Planes (unidades por dia):")
for n, x in planes.items(): print(f"  {n:<24} {dict(zip(pr.producto, x.round(0).tolist()))}  total {x.sum():.0f}  | margen del modelo {m@x:.0f} USD")

filas = []
for n, x in planes.items():
    q = pr.copy(); q["prob"] = x / x.sum()
    d = evaluar(p, q, c, n=20, semilla0=1200, ia_min=480 / x.sum(), plazo_min=60)
    filas.append({"plan": n, "planeadas": d.ingresadas.mean(), "buenas": d.buenas.mean(), "tardias": d.tardias.mean(),
                  "ciclo": d.ciclo_medio.mean(), "ingreso": d.ingreso.mean(), "costo": d.costo_total.mean(), "utilidad": d.utilidad.mean(),
                  "ic95_util": 2.09 * d.utilidad.std() / 20 ** .5})
t = pd.DataFrame(filas).set_index("plan")
print("\nEVALUACION EN EL GEMELO DIGITAL (20 replicas):")
print(t.round(1).to_string())
sel = t.utilidad.idxmax()
print(f"\nAlternativa seleccionada: {sel} (utilidad {t.utilidad[sel]:.0f} +/- {t.ic95_util[sel]:.0f} USD/turno)")
print(f"Justificacion: frente al pedido completo mejora {t.utilidad[sel]-t.utilidad.iloc[0]:+.0f} USD/turno y reduce el ciclo de {t.ciclo.iloc[0]:.0f} a {t.ciclo[sel]:.0f} min.")
otro = t.drop(sel).utilidad.idxmax()
dif, ic = t.utilidad[sel] - t.utilidad[otro], t.ic95_util[sel] + t.ic95_util[otro]
print(f"Cuidado: frente a '{otro}' la diferencia es {dif:+.0f} USD y los IC95 suman {ic:.0f}: {'NO es concluyente' if abs(dif) < ic else 'es significativa'}.")
print(f"Desempate por riesgo: tardias {t.tardias[sel]:.0f} (seleccionado) vs {t.tardias[otro]:.0f} ('{otro}'); variabilidad (IC95) {t.ic95_util[sel]:.0f} vs {t.ic95_util[otro]:.0f}.")
