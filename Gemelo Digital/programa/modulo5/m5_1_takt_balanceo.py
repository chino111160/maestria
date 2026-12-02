# Balanceo de lineas y takt time: comparar tiempo de ciclo con el takt y redistribuir cargas de trabajo
import itertools, math
import pandas as pd
from gd import cargar_parametros, replicar

# Tareas elementales en el orden de precedencia (cadena) y su estacion actual
tareas = [("T1 enjuagar", .5, "Lavado"), ("T2 secar", .7, "Lavado"), ("T3 posicionar", .4, "Llenado"),
          ("T4 dosificar", 1.0, "Llenado"), ("T5 verificar nivel", .4, "Llenado"), ("T6 colocar tapa", .6, "Tapado"),
          ("T7 sellar", .9, "Tapado"), ("T8 aplicar etiqueta", 1.2, "Etiquetado"), ("T9 alinear", .7, "Etiquetado"),
          ("T10 verificar codigo", .5, "Etiquetado"), ("T11 agrupar", .8, "Empaque"), ("T12 encajonar", .6, "Empaque")]
t = [x[1] for x in tareas]
total = sum(t)
demanda, disp = 220, 480
takt = disp / demanda
print(f"Contenido total de trabajo = {total:.1f} min | demanda {demanda} u en {disp} min -> takt = {takt:.2f} min")
print(f"Estaciones minimas teoricas = ceil({total:.1f}/{takt:.2f}) = {math.ceil(total / takt)}")

actual = pd.Series({n: sum(x[1] for x in tareas if x[2] == n) for n in dict.fromkeys(x[2] for x in tareas)})
ciclo_a = actual.max()
print(f"\nASIGNACION ACTUAL: {actual.to_dict()}")
print(f"  ciclo = {ciclo_a} min vs takt {takt:.2f} -> {'cumple' if ciclo_a <= takt else 'NO cumple'}")
print(f"  eficiencia de balanceo = {total:.1f}/(5*{ciclo_a}) = {total/(5*ciclo_a):.1%} | retraso por balanceo = {1-total/(5*ciclo_a):.1%}")

# Mejor reparticion en 5 estaciones respetando la secuencia: probar todos los puntos de corte
mejor = None
for cortes in itertools.combinations(range(1, len(t)), 4):
    lim = (0, *cortes, len(t))
    cargas = [sum(t[lim[i]:lim[i + 1]]) for i in range(5)]
    if mejor is None or max(cargas) < max(mejor[0]) - 1e-9:
        mejor = (cargas, lim)
cargas, lim = mejor
print("\nASIGNACION BALANCEADA (5 estaciones, misma secuencia):")
for i in range(5):
    print(f"  Estacion {i+1}: {[tareas[k][0] for k in range(lim[i], lim[i+1])]} = {cargas[i]:.1f} min")
print(f"  ciclo = {max(cargas):.1f} min | eficiencia = {total/(5*max(cargas)):.1%} | capacidad {60/max(cargas):.1f} u/h (antes {60/ciclo_a:.1f})")

# Verificacion con el gemelo: mismos MTBF/MTTR/calidad, tiempos = suma de las nuevas cargas
p = cargar_parametros()
q = p.copy()
q["tiempo_proceso_min"] = cargas
q["tiempo_ideal_min"] = [c * 0.9 for c in cargas]
q["desv_min"] = [c * 0.15 for c in cargas]; q["recursos"] = 1
p2 = p.copy(); p2["recursos"] = 1
a, _ = replicar(p2, 15, ia_min=2.2, fallas=False)
b, _ = replicar(q, 15, ia_min=2.2, fallas=False)
print(f"\nSimulacion (15 replicas, ia=2.2, sin fallas, 1 maquina por estacion):")
print(f"  actual     : terminadas {a.terminadas.mean():6.1f} | ciclo {a.ciclo_medio.mean():6.1f} min")
print(f"  balanceada : terminadas {b.terminadas.mean():6.1f} | ciclo {b.ciclo_medio.mean():6.1f} min")
