# Analisis de alternativas de produccion: asignacion de cantidades por producto, comparacion de turnos y recursos, restricciones operativas
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, modificar, Linea, economia, evaluar

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
DEMANDA = 300                                              # unidades a entregar en el dia
print(f"Pedido del dia: {DEMANDA} unidades (mezcla 50/30/20). Alternativas:\n")
alts = [("1 turno (8 h)", p, 480), ("1 turno + 2a llenadora", modificar(p, {("Llenado", "recursos"): 2}), 480),
        ("2 turnos (16 h), 1 maquina", p, 960),
        ("1 turno + 2a etiq. + 2a llen.", modificar(p, {("Etiquetado", "recursos"): 2, ("Llenado", "recursos"): 2}), 480)]
RECARGO_2T = 1.125          # con 2 turnos la mano de obra del dia cuesta 12.5 % mas (el 2o turno paga +25 %)
filas = []
for n, q, T in alts:
    cc = c.copy(); cc["costo_operario_h"] = cc.costo_operario_h * (RECARGO_2T if T > 480 else 1.0)
    d = evaluar(q, pr, cc, n=12, semilla0=500, ia_min=T / DEMANDA, t_sim=T, plazo_min=90)
    est = Linea(q, pr, ia_min=T / DEMANDA, t_sim=T, semilla=500).correr()["estaciones"].set_index("estacion")
    filas.append({"alternativa": n, "entregadas": d.terminadas.mean(), "cumple_%": d.terminadas.mean() / d.ingresadas.mean() * 100,
                  "ciclo": d.ciclo_medio.mean(), "utilidad_dia": d.utilidad.mean(), "restriccion": est.util.idxmax(), "util_max": est.util.max()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
t = pd.DataFrame(filas).set_index("alternativa")
print(f"\nRestriccion operativa: {t.restriccion.to_dict()}")
print(f"Mayor cumplimiento: '{t['cumple_%'].idxmax()}' ({t['cumple_%'].max():.0f} %) | mayor utilidad diaria: '{t.utilidad_dia.idxmax()}' ({t.utilidad_dia.max():.0f} USD).")
print("La estacion con mayor utilizacion limita cada alternativa; al aliviarla, la restriccion se traslada a otra estacion.")
