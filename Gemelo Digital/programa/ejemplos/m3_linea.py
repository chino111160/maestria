"""Modulo 3 - Gemelo de una linea flow-shop de 5 estaciones leyendo parametros del CSV."""
import random, simpy, pandas as pd

def construir_y_correr(params, demanda_min=2.0, t_sim=8*60, semilla=1, buffer_cap=5):
    random.seed(semilla)
    env = simpy.Environment()
    est = {r.estacion: simpy.Resource(env, capacity=int(r.recursos)) for r in params.itertuples()}
    buffers = {r.estacion: simpy.Store(env, capacity=buffer_cap) for r in params.itertuples()}
    reg = {"terminadas": 0, "ciclo": [], "wip_max": 0}
    wip = [0]

    def pieza(i):
        t0 = env.now
        wip[0] += 1; reg["wip_max"] = max(reg["wip_max"], wip[0])
        for r in params.itertuples():
            with est[r.estacion].request() as rq:
                yield rq
                t = max(0.05, random.gauss(r.tiempo_proceso_min, r.desv_min))
                yield env.timeout(t)
        wip[0] -= 1
        reg["terminadas"] += 1; reg["ciclo"].append(env.now - t0)

    def fuente():
        i = 0
        while True:
            yield env.timeout(random.expovariate(1 / demanda_min))
            i += 1; env.process(pieza(i))

    env.process(fuente()); env.run(until=t_sim)
    return reg

if __name__ == "__main__":
    p = pd.read_csv("datos/linea_botellas.csv")
    r = construir_y_correr(p)
    print(f"Terminadas en 8 h: {r['terminadas']} | ciclo medio: {sum(r['ciclo'])/len(r['ciclo']):.1f} min | WIP max: {r['wip_max']}")
