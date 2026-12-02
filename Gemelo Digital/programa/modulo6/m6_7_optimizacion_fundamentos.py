# Fundamentos de optimizacion: variables de decision, funcion objetivo, restricciones; soluciones factibles vs optimas
import itertools
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from gd import cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
tp = p.set_index("estacion").tiempo_proceso_min
disp = (p.mtbf_min / (p.mtbf_min + p.mttr_min)).values
prods = pr.producto.tolist()
# Restriccion del cuello (Etiquetado): minutos por unidad de cada producto y minutos disponibles por turno
a = np.array([tp["Etiquetado"] * r.factor_tiempo if "Etiquetado" in r.ruta else 0.0 for r in pr.itertuples()])
cap = 480 * disp[list(p.estacion).index("Etiquetado")]
m = pr.margen_usd.values; dmax = pr.demanda_dia.values
print("MODELO (simplificado al cuello Etiquetado):")
print("  variables de decision : x_A, x_B, x_C = unidades por turno de cada producto")
print(f"  funcion objetivo      : max {m[0]}*x_A + {m[1]}*x_B + {m[2]}*x_C   (USD de margen)")
print(f"  restriccion capacidad : {a[0]:.2f}*x_A + {a[1]:.2f}*x_B + 0*x_C <= {cap:.0f} min de Etiquetado")
print(f"  restricciones demanda : x <= {dmax.tolist()}   |   x >= 0\n")

# 1) Enumeracion en una rejilla de pasos de 10 unidades: factibles, y cual es la mejor
fact = []
for x in itertools.product(range(0, dmax[0] + 1, 10), range(0, dmax[1] + 1, 10), range(0, dmax[2] + 1, 10)):
    x = np.array(x)
    if a @ x <= cap: fact.append((x, m @ x))
mejor = max(fact, key=lambda t: t[1])
print(f"Soluciones factibles en la rejilla: {len(fact)} de {len(range(0,111,10))*len(range(0,71,10))*len(range(0,51,10))}")
print(f"Mejor en la rejilla : x = {mejor[0].tolist()}  margen = {mejor[1]:.1f} USD")
ing = np.array([110, 70, 50])
print(f"'Producir todo lo pedido' {ing.tolist()}: {'FACTIBLE' if a @ ing <= cap else 'NO factible'} (usa {a@ing:.0f} min de {cap:.0f})")
prop = np.array([60, 40, 50])
print(f"Un plan factible no optimo {prop.tolist()}: margen = {m @ prop:.1f} USD, usa {a@prop:.0f} min")

# 2) Solucion exacta con programacion lineal
r = linprog(-m, A_ub=[a], b_ub=[cap], bounds=list(zip([0] * 3, dmax)))
print(f"\nlinprog (optimo exacto): x = {r.x.round(1).tolist()}  margen = {-r.fun:.1f} USD  | minutos usados {a@r.x:.0f} de {cap:.0f}")
print(f"La rejilla (pasos de 10) se queda a {(-r.fun - mejor[1]):.1f} USD del optimo; factible != optimo.")
print("\nMargen por minuto de cuello:", {pr.producto[k]: (round(float(m[k] / a[k]), 2) if a[k] else 'sin cuello') for k in range(3)})
