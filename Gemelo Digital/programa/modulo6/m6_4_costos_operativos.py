# Incorporacion de costos operativos: costo por unidad y por operacion, costo de tiempos improductivos, capacidad utilizada vs costo unitario
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from gd import cargar_parametros, cargar_productos, cargar_costos, Linea, economia

p, pr, c = cargar_parametros(), cargar_productos(), cargar_costos()
l = Linea(p, pr, ia_min=2.6, semilla=9); r = l.correr()
e = r["estaciones"].set_index("estacion")
cc = c.set_index("estacion")
costo_h = cc.costo_maquina_h + cc.operarios_por_maq * cc.costo_operario_h            # por maquina-hora (sin recursos)
rec = p.set_index("estacion").recursos
horas = 8
tab = pd.DataFrame({"costo_turno": costo_h * rec * horas, "piezas": e.piezas, "util": e.util})
tab["costo_por_pieza"] = tab.costo_turno / tab.piezas
tab["costo_improductivo"] = tab.costo_turno * (1 - tab.util)
print("Costo por operacion (un turno de 8 h):")
print(tab.round(2).to_string())
print(f"\nCosto improductivo total (maquinas pagadas sin trabajar): {tab.costo_improductivo.sum():.0f} USD de {tab.costo_turno.sum():.0f} ({tab.costo_improductivo.sum()/tab.costo_turno.sum():.0%})")
print(f"Costo de conversion por pieza terminada: {tab.costo_turno.sum()/r['terminadas']:.2f} USD")

print("\nCapacidad utilizada vs costo unitario (barrido de demanda, 10 replicas):")
filas = []
for ia in (4.0, 3.2, 2.8, 2.6, 2.4, 2.2, 2.0):
    us, cu, ut, bu = [], [], [], []
    for k in range(10):
        l = Linea(p, pr, ia_min=ia, semilla=11 + k, plazo_min=60); r = l.correr()
        ec = economia(l, r, c, pr)
        us.append(r["estaciones"].set_index("estacion").util.max()); cu.append(ec["costo_unitario"]); ut.append(ec["utilidad"]); bu.append(ec["buenas"])
    filas.append({"ia_min": ia, "u_buenas_turno": sum(bu) / 10, "util_maxima": sum(us) / 10, "costo_unitario": sum(cu) / 10, "utilidad": sum(ut) / 10})
t = pd.DataFrame(filas)
print(t.round(2).to_string(index=False))
plt.figure(figsize=(6, 3)); plt.plot(t.util_maxima * 100, t.costo_unitario, "o-"); plt.xlabel("utilizacion de la estacion mas cargada (%)"); plt.ylabel("USD por unidad buena")
plt.title("El costo unitario baja al usar mas la capacidad"); plt.tight_layout(); plt.savefig("figs/m6_costo_unitario.png", dpi=130)
