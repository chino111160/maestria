"""Modulo 6 - Plan de produccion: programacion lineal (SciPy) y verificacion por simulacion."""
import numpy as np
from scipy.optimize import linprog

# Productos: A, B, C. Margen $/u, minutos de cuello de botella por unidad, demanda maxima/dia
margen = np.array([4.0, 6.5, 5.0]); min_cuello = np.array([2.4, 3.1, 2.0]); dem_max = np.array([120, 90, 150])
cap_min = 480.0
res = linprog(-margen, A_ub=[min_cuello], b_ub=[cap_min], bounds=list(zip([0]*3, dem_max)))
q = res.x
print("Plan optimo (u/dia):", {k: round(float(v), 1) for k, v in zip("ABC", q)}, "| margen = $", round(-res.fun, 1))
print("Uso del cuello:", round(float(min_cuello @ q), 1), "de", cap_min, "min")

# Sensibilidad: capacidad +/-10 %
for f in (0.9, 1.0, 1.1):
    r = linprog(-margen, A_ub=[min_cuello], b_ub=[cap_min*f], bounds=list(zip([0]*3, dem_max)))
    print(f"  capacidad x{f:.1f}: margen ${-r.fun:.1f}")
