# Modelamiento de problemas de optimizacion con SciPy: datos, objetivos de costo/produccion y restricciones operativas
import numpy as np
import pandas as pd
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from gd import cargar_parametros, cargar_productos, cargar_costos

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
est = list(p.estacion); P = len(pr)
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
# Matriz A[e, p] = minutos de la estacion e por unidad del producto p (0 si no pasa por ella)
A = np.array([[p.tiempo_proceso_min[i] * r.factor_tiempo if est[i] in r.ruta else 0.0 for r in pr.itertuples()] for i in range(len(est))])
cap = 480 * disp * p.recursos.values
print("1) PREPARACION DE DATOS: minutos por unidad (filas = estaciones, columnas = productos)")
print(pd.DataFrame(A, index=est, columns=pr.producto).round(2).to_string())
print("Capacidad (min/turno):", dict(zip(est, cap.round(0).tolist())))

# 2) PL: maximizar margen con TODAS las estaciones como restricciones
m = pr.margen_usd.values
r = linprog(-m, A_ub=A, b_ub=cap, bounds=list(zip([0] * P, pr.demanda_dia)), method="highs")
print(f"\n2) PROGRAMACION LINEAL (max margen): x = {dict(zip(pr.producto, r.x.round(1).tolist()))}  margen = {-r.fun:.1f} USD/turno")
print(f"   uso de capacidad: {dict(zip(est, (A @ r.x / cap).round(2).tolist()))}")
print("   precios sombra (USD ganados por cada minuto extra de capacidad):", dict(zip(est, (-r.ineqlin.marginals).round(2).tolist())))

# 3) Objetivo de produccion: maximizar unidades totales (en lugar de margen)
r2 = linprog(-np.ones(P), A_ub=A, b_ub=cap, bounds=list(zip([0] * P, pr.demanda_dia)), method="highs")
print(f"\n3) Max unidades: x = {dict(zip(pr.producto, r2.x.round(1).tolist()))} total {r2.x.sum():.0f} u | margen {m@r2.x:.1f} USD (menor que {-r.fun:.1f})")

# 4) Entera mixta: cuantas etiquetadoras (1..3) y llenadoras (1..3) conviene tener, con su costo
cc = c.set_index("estacion"); costo_h = (cc.costo_maquina_h + cc.operarios_por_maq * cc.costo_operario_h).values
ie, il = est.index("Etiquetado"), est.index("Llenado")
# variables: x_A,x_B,x_C, n_etiq, n_llen
cobj = np.r_[-m, costo_h[ie] * 8, costo_h[il] * 8]
filas, lb, ub = [], [], []
for i in range(len(est)):
    fila = np.r_[A[i], 0, 0]
    if i == ie: fila[P] = -480 * disp[i]
    elif i == il: fila[P + 1] = -480 * disp[i]
    filas.append(fila); lb.append(-np.inf); ub.append(0 if i in (ie, il) else cap[i])
res = milp(cobj, constraints=LinearConstraint(np.array(filas), lb, ub), integrality=[0] * P + [1, 1],
           bounds=Bounds([0] * P + [1, 1], list(pr.demanda_dia) + [3, 3]))
x = res.x
print(f"\n4) ENTERA MIXTA (margen - costo de maquinas adicionales): etiquetadoras = {x[P]:.0f}, llenadoras = {x[P+1]:.0f}")
print(f"   plan x = {dict(zip(pr.producto, x[:P].round(1).tolist()))}  utilidad (solo margen - esas maquinas) = {-res.fun:.1f} USD/turno")
