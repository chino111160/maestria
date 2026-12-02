# Comparacion del desempeno antes y despues de una mejora + OEE simulado (Disponibilidad x Eficiencia x Calidad)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
from gd import cargar_parametros, replicar

p = cargar_parametros()
mej = p.copy()
mej.loc[mej.estacion == "Etiquetado", ["tiempo_proceso_min", "mttr_min"]] = [2.1, 12]     # reduce tiempo y MTTR
N = 20
a, ra = replicar(p, N, semilla0=500, ia_min=2.0)
b, rb = replicar(mej, N, semilla0=500, ia_min=2.0)                                         # mismas semillas (comparacion justa)
tab = pd.DataFrame({"antes": a.mean(), "despues": b.mean()}).loc[["terminadas", "buenas", "ciclo_medio", "espera_media", "wip_prom"]]
tab["cambio_%"] = (tab.despues / tab.antes - 1) * 100
print(tab.round(1).to_string())
t, pv = stats.ttest_rel(b.terminadas, a.terminadas)
print(f"\nDiferencia en terminadas: +{(b.terminadas - a.terminadas).mean():.1f} u/turno (t pareada p = {pv:.2g})")

def oee(res):
    return pd.concat([r["estaciones"].set_index("estacion")[["disp", "rend", "cal", "oee"]] for r in res]).groupby(level=0, sort=False).mean()
oa, ob = oee(ra), oee(rb)
print("\nOEE simulado por estacion = Disponibilidad x Eficiencia(rendimiento) x Calidad")
print("ANTES\n", oa.round(3).to_string())
print("DESPUES\n", ob.round(3).to_string())

ax = pd.DataFrame({"antes": oa.oee, "despues": ob.oee}).plot.bar(figsize=(7, 3.2), rot=0)
ax.set_ylabel("OEE"); ax.set_ylim(0.5, 1); plt.tight_layout(); plt.savefig("figs/m4_oee.png", dpi=130)
