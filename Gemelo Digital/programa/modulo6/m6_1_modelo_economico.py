# Modelo economico del gemelo: costo hora-maquina, mano de obra directa, almacenamiento de WIP y penalizacion por retraso
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, Linea, economia

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
print("Costos por estacion (USD/h):")
print(c.assign(mo_por_maquina_h=c.operarios_por_maq * c.costo_operario_h).to_string(index=False))
print("\nMargen de contribucion (precio - materiales) por producto:", dict(zip(pr.producto, pr.margen_usd)))
print("Supuestos: almacenar 1 unidad en proceso cuesta 0.05 USD/h; una pieza que tarda mas de 60 min en salir paga 1.00 USD de penalizacion.\n")

l = Linea(p, pr, ia_min=2.4, plazo_min=60, semilla=5)
r = l.correr()
e = economia(l, r, c, pr)
print(f"Turno de 8 h con {r['terminadas']} terminadas ({e['buenas']} buenas), {r['tardias']} tardias, WIP prom {r['wip_prom']:.1f}\n")
filas = [("Ingreso (margen de piezas buenas)", e["ingreso"]), ("(-) Costo hora-maquina", -e["c_maquina"]),
         ("(-) Mano de obra directa", -e["c_mo"]), ("(-) Almacenamiento de WIP", -e["c_wip"]),
         ("(-) Penalizacion por retraso", -e["c_pen"]), ("UTILIDAD DEL TURNO", e["utilidad"])]
for n, v in filas:
    print(f"  {n:<36}{v:10.2f} USD")
print(f"\nCosto total {e['costo_total']:.2f} USD / {e['buenas']} buenas = {e['costo_unitario']:.2f} USD por unidad buena")
print(f"Peso de cada costo: maquina {e['c_maquina']/e['costo_total']:.0%}, mano de obra {e['c_mo']/e['costo_total']:.0%}, WIP {e['c_wip']/e['costo_total']:.1%}, penalizacion {e['c_pen']/e['costo_total']:.1%}")
