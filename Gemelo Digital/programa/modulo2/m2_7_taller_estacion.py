# TALLER: primera simulacion de una estacion (Llenado) con tiempos y recursos del CSV y validacion
import random, simpy
import numpy as np
import pandas as pd
from scipy import stats

par = pd.read_csv("datos/parametros_estimados.csv").set_index("estacion").loc["Llenado"]
MEDIA, DESV = par.tiempo_medio_min, par.desv_min
IA = 2.2                                                   # una unidad cada 2.2 min en promedio

def simular(semilla, t_sim=4000):
    random.seed(semilla)
    env = simpy.Environment(); est = simpy.Resource(env, capacity=1)
    esperas, ocupado = [], [0.0]
    def unidad():
        t0 = env.now
        with est.request() as rq:
            yield rq
            esperas.append(env.now - t0)
            d = max(0.2, random.gauss(MEDIA, DESV)); ocupado[0] += d
            yield env.timeout(d)
    def fuente():
        while True:
            yield env.timeout(random.expovariate(1 / IA)); env.process(unidad())
    env.process(fuente()); env.run(until=t_sim)
    return np.mean(esperas), ocupado[0] / t_sim, len(esperas)

res = pd.DataFrame([simular(s) for s in range(30)], columns=["espera_media", "util", "atendidas"])
print(f"Estacion Llenado: tiempo ~ N({MEDIA:.3f}, {DESV:.3f}), llegadas Poisson (1 cada {IA} min)")
print(res.describe().loc[["mean", "std", "min", "max"]].round(3).to_string())

# Validacion con la formula de Pollaczek-Khinchine (cola M/G/1): Wq = lambda*E[S^2] / (2*(1-rho))
lam, ES, ES2 = 1 / IA, MEDIA, DESV**2 + MEDIA**2
rho = lam * ES
wq = lam * ES2 / (2 * (1 - rho))
ic = stats.t.ppf(.975, 29) * res.espera_media.std() / 30 ** .5
print(f"\nTeoria M/G/1: rho={rho:.3f}, Wq={wq:.3f} min")
print(f"Simulacion (30 replicas): Wq = {res.espera_media.mean():.3f} +/- {ic:.3f} min (IC95)")
print("Validacion:", "la teoria cae DENTRO del IC95" if abs(res.espera_media.mean() - wq) <= ic else "la teoria cae FUERA del IC95")
print(f"Utilizacion simulada {res.util.mean():.3f} vs teorica {rho:.3f}")
