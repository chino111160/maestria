# Representacion de paradas operativas: interrupciones programadas y no programadas; periodos de inactividad
import random, simpy
import pandas as pd

T_CICLO, T_SIM = 2.4, 480

def turno(semilla, almuerzo, fallas):
    random.seed(semilla)
    env = simpy.Environment()
    maq = simpy.PreemptiveResource(env, capacity=1)
    n, perdido = [0], [0.0]
    def produce():
        while True:                                          # fuente saturada: siempre hay piezas
            restante = random.gauss(T_CICLO, 0.2)
            while restante > 1e-9:
                with maq.request(priority=1) as rq:
                    yield rq
                    ini = env.now
                    try:
                        yield env.timeout(restante); restante = 0
                    except simpy.Interrupt:
                        restante -= env.now - ini
            n[0] += 1
    def parada_programada():
        yield env.timeout(240)
        with maq.request(priority=0, preempt=False) as rq:   # espera a terminar la pieza actual
            yield rq
            yield env.timeout(30); perdido[0] += 30
    def falla():
        while True:
            yield env.timeout(random.expovariate(1 / 120))
            with maq.request(priority=0, preempt=True) as rq:  # desaloja la pieza
                yield rq
                d = random.expovariate(1 / 15); yield env.timeout(d); perdido[0] += d
    env.process(produce())
    if almuerzo: env.process(parada_programada())
    if fallas: env.process(falla())
    env.run(until=T_SIM)
    return n[0], perdido[0]

filas = []
for nombre, alm, fal in [("Sin paradas", False, False), ("Solo parada programada (30 min)", True, False),
                         ("Solo fallas (MTBF 120, MTTR 15)", False, True), ("Ambas", True, True)]:
    r = [turno(s, alm, fal) for s in range(30)]
    filas.append({"escenario": nombre, "unidades": sum(x[0] for x in r) / 30, "min_parada": sum(x[1] for x in r) / 30})
df = pd.DataFrame(filas)
ideal = df.unidades.iloc[0]
df["perdida_u"] = ideal - df.unidades
df["perdida_%"] = (df.perdida_u / ideal * 100)
print(df.round(1).to_string(index=False))
df["u_por_min_parada"] = df.perdida_u / df.min_parada
print(df[["escenario", "min_parada", "perdida_u", "u_por_min_parada"]].iloc[1:].round(2).to_string(index=False))
print(f"\nCada minuto de parada cuesta ~1/{T_CICLO} = {1/T_CICLO:.2f} piezas, sea programada o no: lo que cambia es cuantos minutos se pierden.")
