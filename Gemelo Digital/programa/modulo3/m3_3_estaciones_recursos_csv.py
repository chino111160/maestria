# Estaciones desde el CSV con Python y SimPy; maquinas + operarios compartidos; capacidades por estacion
import random, simpy
import pandas as pd

p = pd.read_csv("datos/linea_botellas.csv")

def correr(n_operarios, semilla=3, t_sim=480, ia=2.6):
    random.seed(semilla)
    env = simpy.Environment()
    maq = {r.estacion: simpy.Resource(env, capacity=int(r.recursos)) for r in p.itertuples()}   # una por fila del CSV
    ops = simpy.Resource(env, capacity=n_operarios)                                              # operarios COMPARTIDOS
    hechas = [0]
    def pieza():
        for r in p.itertuples():
            with maq[r.estacion].request() as m:
                yield m
                with ops.request() as o:                      # necesita maquina Y operario
                    yield o
                    yield env.timeout(max(0.1, random.gauss(r.tiempo_proceso_min, r.desv_min)))
        hechas[0] += 1
    def fuente():
        while True:
            yield env.timeout(random.expovariate(1 / ia)); env.process(pieza())
    env.process(fuente()); env.run(until=t_sim)
    return hechas[0]

print("Recursos creados desde el CSV:")
for r in p.itertuples():
    print(f"  {r.estacion:<11} capacidad = {r.recursos} maquina(s)")
print("\nUnidades terminadas en un turno segun operarios compartidos (5 replicas):")
for n in (1, 2, 3, 5):
    v = [correr(n, semilla=s) for s in range(5)]
    print(f"  {n} operario(s): media {sum(v)/len(v):6.1f}  (min {min(v)}, max {max(v)})")
print("\nLas maquinas no son el limite cuando hay pocos operarios: el recurso compartido manda.")
