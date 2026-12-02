# Simulacion de recursos compartidos: una cuadrilla de reparacion atiende a varias maquinas; priorizacion de solicitudes
import random, simpy
import pandas as pd

MTBF, MTTR, T = 60.0, 20.0, 480 * 30        # fallas frecuentes para que haya conflicto por la cuadrilla

def correr(n_tecnicos, prioridad, semilla):
    random.seed(semilla)
    env = simpy.Environment()
    crew = simpy.PriorityResource(env, capacity=n_tecnicos)
    parado = [0.0] * 4
    def maquina(k):
        prio = 0 if (prioridad and k == 0) else 1          # la maquina 0 es el cuello: se repara primero
        while True:
            yield env.timeout(random.expovariate(1 / MTBF))
            t0 = env.now                                    # se descompone
            with crew.request(priority=prio) as rq:
                yield rq                                    # espera a que haya tecnico libre
                yield env.timeout(random.expovariate(1 / MTTR))
            parado[k] += env.now - t0                       # parada = espera de tecnico + reparacion
    for k in range(4):
        env.process(maquina(k))
    env.run(until=T)
    return [1 - x / T for x in parado]

print(f"4 maquinas con MTBF={MTBF:.0f} y MTTR={MTTR:.0f} min  -> disponibilidad teorica con tecnico propio = {MTBF/(MTBF+MTTR):.3f}\n")
filas = []
for tec, pri, nombre in [(4, False, "4 tecnicos (uno por maquina)"), (2, False, "2 tecnicos compartidos"),
                         (1, False, "1 tecnico compartido"), (1, True, "1 tecnico + prioridad a la maquina 0")]:
    r = pd.DataFrame([correr(tec, pri, s) for s in range(10)]).mean()
    filas.append({"configuracion": nombre, **{f"maq{k}": round(r[k], 3) for k in range(4)}, "promedio": round(r.mean(), 3)})
print(pd.DataFrame(filas).to_string(index=False))
print("\nEl recurso limitado reduce la disponibilidad de TODAS las maquinas; la prioridad la traslada hacia la maquina critica.")
