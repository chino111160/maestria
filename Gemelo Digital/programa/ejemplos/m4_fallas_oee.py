"""Modulo 4 - Fallas MTBF/MTTR (interrupciones), cola y OEE simulado."""
import random, simpy

MTBF, MTTR, T_PROC, T_SIM, CALIDAD = 120.0, 15.0, 1.0, 30*24*60, 0.97

class Maquina:
    def __init__(self, env):
        self.env = env
        self.res = simpy.PreemptiveResource(env, capacity=1)
        self.buenas = self.malas = 0
        self.t_fallo = 0.0
        env.process(self.fallas())

    def fallas(self):
        while True:
            yield self.env.timeout(random.expovariate(1 / MTBF))
            with self.res.request(priority=0, preempt=True) as rq:   # la falla desaloja la pieza
                yield rq
                d = random.expovariate(1 / MTTR)
                self.t_fallo += d
                yield self.env.timeout(d)

    def procesar(self):
        restante = random.expovariate(1 / T_PROC)
        while restante > 0:
            with self.res.request(priority=1) as rq:
                yield rq
                ini = self.env.now
                try:
                    yield self.env.timeout(restante); restante = 0
                except simpy.Interrupt:
                    restante -= self.env.now - ini     # retoma tras la reparacion
        if random.random() < CALIDAD: self.buenas += 1
        else: self.malas += 1

random.seed(7)
env = simpy.Environment(); m = Maquina(env)
def fuente():
    while True:
        yield env.timeout(random.expovariate(1 / 1.3)); env.process(m.procesar())
env.process(fuente()); env.run(until=T_SIM)

disp = 1 - m.t_fallo / T_SIM
total = m.buenas + m.malas
rend = total * T_PROC / (T_SIM - m.t_fallo)
cal = m.buenas / total
print(f"Disponibilidad={disp:.3f} (teorica {MTBF/(MTBF+MTTR):.3f}) | Rendimiento={rend:.3f} | Calidad={cal:.3f}")
print(f"OEE simulado = {disp*min(rend,1)*cal:.3f}")
