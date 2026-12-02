# Registro y analisis de eventos: tiempos de inicio/fin, uso del recurso y tablas de resultados
import random, simpy
import pandas as pd

random.seed(21)
eventos = []

def pieza(env, i, maq):
    t_llega = env.now
    with maq.request() as rq:
        yield rq
        t_ini = env.now
        yield env.timeout(max(0.5, random.gauss(2.0, 0.4)))
        eventos.append({"pieza": i, "llega": t_llega, "inicio": t_ini, "fin": env.now})

def fuente(env, maq):
    for i in range(1, 41):
        yield env.timeout(random.expovariate(1 / 2.4))
        env.process(pieza(env, i, maq))

env = simpy.Environment(); maq = simpy.Resource(env, capacity=1)
env.process(fuente(env, maq)); env.run()

df = pd.DataFrame(eventos)
df["espera"] = df.inicio - df.llega
df["proceso"] = df.fin - df.inicio
df["sistema"] = df.fin - df.llega
print(df.head(8).round(2).to_string(index=False))
print("\nResumen de resultados:")
print(df[["espera", "proceso", "sistema"]].describe().loc[["mean", "std", "min", "max"]].round(2).to_string())
util = df.proceso.sum() / df.fin.max()
print(f"\nUtilizacion del recurso = {df.proceso.sum():.1f} / {df.fin.max():.1f} = {util:.1%}")
print(f"Unidades que esperaron mas de 5 min: {(df.espera > 5).sum()} de {len(df)}")
df.round(3).to_csv("datos/eventos_estacion.csv", index=False)
print("Guardado datos/eventos_estacion.csv")
