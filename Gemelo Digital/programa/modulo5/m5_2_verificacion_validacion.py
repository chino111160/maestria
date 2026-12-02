# Fundamentos de validacion: verificacion (el codigo hace lo que quise) vs validacion (se parece a la realidad)
import math, random, simpy
import numpy as np
import pandas as pd
from scipy import stats
from gd import Linea, cargar_parametros, replicar

print("== VERIFICACION ==")
# 1) Caso determinista D/D/1: llegada cada 3.0, servicio 2.4 -> nunca hay espera
p1 = cargar_parametros().query("estacion == 'Etiquetado'").copy(); p1["desv_min"] = 0
l = Linea(p1, ia_min=3.0, llegadas="fija", fallas=False, semilla=1); l.correr(); v, _ = l.tablas()
print(f"1) D/D/1: espera maxima = {v.t_cola.max():.3f} min (esperado 0) | proceso = {v.t_proceso.mean():.2f} (esperado 2.4)")

# 2) M/M/c con formula de Erlang C (c=2, lambda=0.7, mu=0.4)
def erlang_wq(lam, mu, c):
    a = lam / mu; rho = a / c
    s = sum(a**k / math.factorial(k) for k in range(c)) + a**c / (math.factorial(c) * (1 - rho))
    pw = (a**c / (math.factorial(c) * (1 - rho))) / s
    return pw / (c * mu - lam)
def mmc(c, lam, mu, T=60000, semilla=0):
    random.seed(semilla); env = simpy.Environment(); r = simpy.Resource(env, capacity=c); w = []
    def u():
        t0 = env.now
        with r.request() as q:
            yield q; w.append(env.now - t0); yield env.timeout(random.expovariate(mu))
    def f():
        while True:
            yield env.timeout(random.expovariate(lam)); env.process(u())
    env.process(f()); env.run(until=T); return np.mean(w)
sims = [mmc(2, 0.7, 0.4, semilla=s) for s in range(10)]
ic = stats.t.ppf(.975, 9) * np.std(sims, ddof=1) / 10 ** .5
print(f"2) M/M/2: Wq teorico (Erlang C) = {erlang_wq(0.7, 0.4, 2):.3f} | simulado = {np.mean(sims):.3f} +/- {ic:.3f}")

# 3) Ley de Little sobre el modelo completo: WIP = tasa x ciclo
r = Linea(cargar_parametros(), ia_min=2.6, semilla=4, t_sim=4800).correr()
print(f"3) Little: WIP prom = {r['wip_prom']:.2f} | tasa x ciclo = {r['terminadas']/4800:.3f} x {r['ciclo_medio']:.1f} = {r['terminadas']/4800*r['ciclo_medio']:.2f}")

print("\n== VALIDACION contra datos reales (20 turnos de produccion_real.csv) ==")
real = pd.read_csv("datos/produccion_real.csv")
p = cargar_parametros()
cal = p.copy()
cal.loc[cal.estacion == "Etiquetado", "tiempo_proceso_min"] = 2.5             # parametro ajustado en el modulo 4
cal.loc[cal.estacion == "Llenado", "mtbf_min"] = 270
for nombre, q in [("modelo con parametros iniciales", p), ("modelo calibrado", cal)]:
    df, _ = replicar(q, 20, semilla0=2000, ia_min=2.0)
    t1 = stats.ttest_ind(df.terminadas, real.terminadas, equal_var=False)
    t2 = stats.ttest_ind(df.ciclo_medio, real.ciclo_medio_min, equal_var=False)
    err = (df.terminadas.mean() - real.terminadas.mean()) / real.terminadas.mean() * 100
    print(f"{nombre}:")
    print(f"  terminadas  real {real.terminadas.mean():6.1f} | sim {df.terminadas.mean():6.1f} | error {err:+.1f}% | Welch p = {t1.pvalue:.3f}")
    print(f"  ciclo medio real {real.ciclo_medio_min.mean():6.1f} | sim {df.ciclo_medio.mean():6.1f} | Welch p = {t2.pvalue:.3f}")
print("\nCriterio: p > 0.05 -> no hay evidencia de diferencia entre modelo y realidad en ese indicador.")
