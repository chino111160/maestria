# Representacion digital de una linea: estaciones, secuencia, entradas, transferencias y salidas
import simpy

TIEMPOS = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5), ("Etiquetado", 2.4), ("Empaque", 1.4)]
TRANSFERENCIA = 0.2

def correr(ia, n=60):
    env = simpy.Environment()
    est = {n_: simpy.Resource(env, capacity=1) for n_, _ in TIEMPOS}
    salidas = []
    def pieza(i):
        t0 = env.now
        for nombre, t in TIEMPOS:
            with est[nombre].request() as rq:
                yield rq
                yield env.timeout(t)
            yield env.timeout(TRANSFERENCIA)               # transferencia a la siguiente estacion
        salidas.append((i, t0, env.now))
    def entrada():
        for i in range(n):
            env.process(pieza(i)); yield env.timeout(ia)
    env.process(entrada()); env.run()
    return salidas

teorico = sum(t for _, t in TIEMPOS) + TRANSFERENCIA * len(TIEMPOS)
print(f"Tiempo de flujo teorico (sin esperas) = {sum(t for _, t in TIEMPOS):.1f} + {len(TIEMPOS)}*{TRANSFERENCIA} = {teorico:.1f} min\n")
for ia in (3.0, 2.4, 2.0):
    s = correr(ia)
    ciclos = [f - t0 for _, t0, f in s]
    print(f"Entrada cada {ia} min -> ciclo 1a pieza {ciclos[0]:.1f}, pieza 30: {ciclos[29]:.1f}, ultima: {ciclos[-1]:.1f} min | salida 60 piezas en {s[-1][2]:.1f} min")
print("\nCon ia=3.0 y 2.4 no hay acumulacion (ciclo = teorico); con ia=2.0 < 2.4 (cuello) el ciclo crece: se forma cola en Etiquetado.")
