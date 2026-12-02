# Llegada de ordenes, cantidades y tiempos de procesamiento; unidades atendidas y pendientes
import random, simpy

random.seed(5)
T_SIM, T_UNIDAD = 480, 0.55          # minutos; tiempo de proceso por unidad en la estacion
ordenes = []

def orden(env, k, estacion):
    qty = random.randint(5, 20)                          # cantidad de la orden
    reg = {"orden": k, "llega": env.now, "cantidad": qty, "hechas": 0, "fin": None}
    ordenes.append(reg)
    with estacion.request() as req:
        yield req
        for _ in range(qty):
            yield env.timeout(random.gauss(T_UNIDAD, 0.08))
            reg["hechas"] += 1
        reg["fin"] = env.now

def generador(env, estacion):
    k = 0
    while True:
        yield env.timeout(random.expovariate(1 / 6.0))   # una orden cada 6 min en promedio
        k += 1
        env.process(orden(env, k, estacion))

env = simpy.Environment()
est = simpy.Resource(env, capacity=1)
env.process(generador(env, est))
env.run(until=T_SIM)

pedidas = sum(o["cantidad"] for o in ordenes)
hechas = sum(o["hechas"] for o in ordenes)
completas = [o for o in ordenes if o["fin"] is not None]
print(f"Ordenes recibidas: {len(ordenes)} | completas: {len(completas)} | en proceso/pendientes: {len(ordenes)-len(completas)}")
print(f"Unidades pedidas: {pedidas} | atendidas: {hechas} | pendientes: {pedidas-hechas}")
print(f"Utilizacion aproximada = {hechas*T_UNIDAD/T_SIM:.1%}")
print("\nPrimeras 5 ordenes:")
for o in ordenes[:5]:
    print(f"  #{o['orden']}: llega {o['llega']:6.1f} | {o['cantidad']:2d} u | termina {o['fin'] and round(o['fin'],1)}")
