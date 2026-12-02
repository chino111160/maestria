# Calculo de indicadores operativos: produccion total, productividad por estacion, ciclo, espera, utilizacion y capacidad disponible
import pandas as pd
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
HORAS = 8
l = Linea(p, pr, ia_min=2.6, semilla=21)
r = l.correr()
e = r["estaciones"].set_index("estacion")
cap_h = 60 / p.set_index("estacion").tiempo_proceso_min * p.set_index("estacion").recursos

ind = pd.DataFrame({
    "piezas": e.piezas,
    "productividad_u_h": (e.piezas / HORAS).round(1),
    "utilizacion": e.util.round(3),
    "cap_nominal_u_h": cap_h.round(1),
    "cap_disponible_u_h": (cap_h * (1 - e.util)).round(1),
    "espera_media_min": e.espera_media.round(2),
})
print(ind.to_string())
print(f"\nProduccion total: {r['terminadas']} terminadas ({r['buenas']} buenas) en {HORAS} h -> {r['terminadas']/HORAS:.1f} u/h")
print(f"Tiempo de ciclo medio: {r['ciclo_medio']:.1f} min | espera media acumulada por pieza: {r['espera_media']:.1f} min")
print(f"Eficiencia del flujo (proceso/ciclo): {(r['ciclo_medio']-r['espera_media'])/r['ciclo_medio']:.1%}")
print(f"WIP promedio: {r['wip_prom']:.1f} | Ley de Little: tasa x ciclo = {r['terminadas']/480*r['ciclo_medio']:.1f}")
