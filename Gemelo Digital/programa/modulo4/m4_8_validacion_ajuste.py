# Validacion y ajuste del comportamiento del modelo: revision de eventos, errores de logica y ajuste de parametros
import random, simpy
import pandas as pd
from gd import Linea, cargar_parametros, replicar

# 1) Revision de la secuencia de eventos de una pieza
p = cargar_parametros()
l = Linea(p, ia_min=3.0, fallas=False, semilla=2); l.correr(); v, _ = l.tablas()
print("Secuencia de eventos de la pieza 3:")
print(v[v.pieza == 3][["estacion", "t_llega", "t_inicio", "t_fin", "t_salida"]].round(2).to_string(index=False))

# 2) Deteccion de un error de logica: el modelo con error procesa FUERA del 'with' (no respeta la capacidad)
def modelo(con_error, semilla=1, T=480):
    random.seed(semilla); env = simpy.Environment(); m = simpy.Resource(env, capacity=1); ocupado = [0.0]
    def pieza():
        d = random.gauss(2.4, 0.3)
        if con_error:
            with m.request() as rq: yield rq          # pide la maquina pero...
            yield env.timeout(d); ocupado[0] += d    # ...procesa sin tenerla
        else:
            with m.request() as rq:
                yield rq; yield env.timeout(d); ocupado[0] += d
    def fuente():
        while True:
            yield env.timeout(random.expovariate(1 / 2.0)); env.process(pieza())
    env.process(fuente()); env.run(until=T)
    return ocupado[0] / T
print("\nPrueba de cordura: la utilizacion de UNA maquina no puede superar 100 %")
print(f"  modelo con error   : utilizacion = {modelo(True):.1%}  -> imposible: hay error de logica")
print(f"  modelo corregido   : utilizacion = {modelo(False):.1%}  -> coherente")

# 3) Ajuste (calibracion) del tiempo de Etiquetado contra produccion real (datos/produccion_real.csv)
real = pd.read_csv("datos/produccion_real.csv")
objetivo = real.terminadas.mean()
print(f"\nProduccion real (20 turnos): {objetivo:.1f} +/- {real.terminadas.std()/20**.5*2.09:.1f} u/turno | ciclo {real.ciclo_medio_min.mean():.1f} min")
filas = []
for t in (2.3, 2.4, 2.5, 2.6):
    q = p.copy(); q.loc[q.estacion == "Etiquetado", "tiempo_proceso_min"] = t
    df, _ = replicar(q, 20, ia_min=2.0)
    filas.append({"t_etiquetado": t, "terminadas_sim": df.terminadas.mean(), "error_%": (df.terminadas.mean() - objetivo) / objetivo * 100,
                  "ciclo_sim": df.ciclo_medio.mean()})
d = pd.DataFrame(filas)
print(d.round(2).to_string(index=False))
print(f"\nMejor ajuste: tiempo de Etiquetado = {d.loc[d['error_%'].abs().idxmin(), 't_etiquetado']} min")
