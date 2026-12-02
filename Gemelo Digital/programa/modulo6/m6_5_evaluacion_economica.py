# Evaluacion economica de escenarios: costos entre alternativas, recursos adicionales y costo de incumplir la demanda
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, modificar, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
margen_prom = (pr.margen_usd * pr.prob).sum()
print(f"Margen promedio por unidad = {margen_prom:.2f} USD -> cada unidad NO entregada pierde ese margen")
ALT = {"Base": (p, 0),
       "2a etiquetadora": (modificar(p, {("Etiquetado", "recursos"): 2}), 18000),
       "2a llenadora": (modificar(p, {("Llenado", "recursos"): 2}), 15000),
       "Llenado -15 % tiempo": (modificar(p, {("Llenado", "tiempo_proceso_min"): 1.53}), 9000),
       "2a etiq. + 2a llenadora": (modificar(p, {("Etiquetado", "recursos"): 2, ("Llenado", "recursos"): 2}), 33000)}
print("Inversion (supuesto): 2a etiquetadora 18 000 USD, 2a llenadora 15 000, modernizar Llenado 9 000; 250 turnos/ano; demanda alta (ia = 1.8)\n")
filas, base_u = [], None
for n, (q, inv) in ALT.items():
    d = evaluar(q, pr, c, n=15, semilla0=400, ia_min=1.8, plazo_min=60)
    perdida = (d.ingresadas.mean() - d.terminadas.mean()) * margen_prom       # margen que NO se capturo
    f = {"alternativa": n, "buenas": d.buenas.mean(), "ingreso": d.ingreso.mean(), "costo": d.costo_total.mean(),
         "utilidad": d.utilidad.mean(), "costo_unit": d.costo_unitario.mean(), "margen_perdido": perdida}
    base_u = f["utilidad"] if base_u is None else base_u
    f["d_utilidad"] = f["utilidad"] - base_u
    f["retorno_anos"] = inv / (f["d_utilidad"] * 250) if f["d_utilidad"] > 0 else float("nan")
    filas.append(f)
t = pd.DataFrame(filas).set_index("alternativa")
print(t.round(2).to_string())
mejor = t.utilidad.idxmax()
print(f"\nMayor utilidad: '{mejor}' ({t.d_utilidad[mejor]:+.0f} USD/turno frente al base).")
print(f"Menor costo unitario: '{t.costo_unit.idxmin()}' ({t.costo_unit.min():.2f} USD/u). Menor costo total: '{t.costo.idxmin()}' ({t.costo.min():.0f} USD).")
print("Una alternativa mas cara puede NO rendir si el margen que captura no compensa su costo: se decide por utilidad, no por produccion.")
