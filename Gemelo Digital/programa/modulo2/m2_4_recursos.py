# Gestion de recursos productivos: solicitud, utilizacion y liberacion de un recurso limitado
import simpy

def pieza(env, nombre, maquina, t_proc, log):
    llega = env.now
    with maquina.request() as req:                       # SOLICITAR
        yield req                                        # espera en cola si esta ocupada
        espera = env.now - llega
        log.append((nombre, llega, env.now, espera))
        yield env.timeout(t_proc)                        # USAR
    # al salir del 'with' se LIBERA automaticamente

def llegadas(env, maquina, log, t_proc):
    for i in range(4):
        env.process(pieza(env, f"P{i+1}", maquina, t_proc, log))
        yield env.timeout(1.0)                           # llega una pieza por minuto

for cap in (1, 2):
    env = simpy.Environment()
    maq = simpy.Resource(env, capacity=cap)
    log = []
    env.process(llegadas(env, maq, log, t_proc=2.4))
    env.run()
    print(f"\nCapacidad del recurso = {cap}")
    for n, ll, ini, esp in log:
        print(f"  {n}: llega {ll:4.1f} | empieza {ini:4.1f} | espera {esp:4.1f} | termina {ini+2.4:4.1f}")
    print(f"  Espera media = {sum(l[3] for l in log)/len(log):.2f} min | fin = {env.now:.1f} min")

print("\nAtributos utiles del recurso en un instante:")
env = simpy.Environment(); maq = simpy.Resource(env, capacity=1)
for i in range(3):
    env.process(pieza(env, f"P{i}", maq, 5.0, []))
env.run(until=1)
print(f"  t=1: capacity={maq.capacity}, count (en uso)={maq.count}, en cola={len(maq.queue)}")
