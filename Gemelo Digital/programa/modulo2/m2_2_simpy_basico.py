# Introduccion a SimPy: entorno, proceso, evento (timeout), reloj y seguimiento de eventos
import simpy

def maquina(env, nombre, t_proceso, n):
    for i in range(1, n + 1):
        print(f"t={env.now:5.1f}  {nombre}: empieza pieza {i}")
        yield env.timeout(t_proceso)                    # <- el reloj salta t_proceso
        print(f"t={env.now:5.1f}  {nombre}: termina pieza {i}")

env = simpy.Environment()                               # reloj en 0
env.process(maquina(env, "Etiquetadora", 2.4, 3))       # registra el proceso en el entorno
env.run()                                               # corre hasta que no queden eventos
print(f"\nFin de la simulacion: reloj = {env.now:.1f} (3 piezas x 2.4 min)")

print("\n--- Avance paso a paso con env.step() ---")
env = simpy.Environment()
env.process(maquina(env, "Tapadora", 1.5, 2))
while True:
    try:
        sig = env.peek()                                # tiempo del proximo evento
        print(f"   [proximo evento en t={sig}]")
        env.step()
    except simpy.core.EmptySchedule:
        break

print("\n--- env.run(until=...) corta la simulacion en un instante ---")
env = simpy.Environment()
env.process(maquina(env, "Llenadora", 1.8, 10))
env.run(until=5)
print(f"Reloj tras run(until=5): {env.now}")
