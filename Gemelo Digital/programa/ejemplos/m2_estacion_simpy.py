"""Modulo 2 - Primera simulacion: una estacion (M/M/1) con SimPy, comparada con teoria."""
import random, simpy, statistics as st

LAMBDA, MU, T_SIM, SEMILLA = 0.5, 0.65, 20000, 42   # llegadas/min, servicio/min

def unidad(env, nombre, maquina, espera):
    llega = env.now
    with maquina.request() as req:           # solicitar recurso
        yield req
        espera.append(env.now - llega)       # tiempo en cola
        yield env.timeout(random.expovariate(MU))   # procesar; al salir del with se libera

def llegadas(env, maquina, espera):
    i = 0
    while True:
        yield env.timeout(random.expovariate(LAMBDA))
        i += 1
        env.process(unidad(env, f"u{i}", maquina, espera))

random.seed(SEMILLA)
env = simpy.Environment()
maquina = simpy.Resource(env, capacity=1)
espera = []
env.process(llegadas(env, maquina, espera))
env.run(until=T_SIM)

rho = LAMBDA / MU
wq_teo = rho / (MU - LAMBDA)
print(f"Unidades atendidas: {len(espera)}")
print(f"Espera media simulada: {st.mean(espera):.2f} min | teorica M/M/1 Wq = {wq_teo:.2f} min")
print(f"Utilizacion teorica rho = {rho:.2f}")
