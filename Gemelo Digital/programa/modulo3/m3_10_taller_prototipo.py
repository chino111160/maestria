# TALLER INTEGRADOR: prototipo = estaciones + recursos + parametros; escenario base; revision y correccion de la logica
import numpy as np
from gd import Linea, cargar_parametros, cargar_productos

p, pr = cargar_parametros(), cargar_productos()
l = Linea(p, pr, ia_min=2.6, semilla=5, fallas=False)     # sin fallas para poder verificar la logica con exactitud
r = l.correr(); v, pz = l.tablas()

def chequeo(nombre, ok): print(f"  [{'OK' if ok else 'FALLA'}] {nombre}")
print("Revision de la logica del modelo:")
chequeo("conservacion: ingresadas = terminadas + en proceso", r["ingresadas"] == r["terminadas"] + int(pz.t_sal.isna().sum()))
chequeo("ningun tiempo negativo", bool((v[["t_cola", "t_proceso"]] >= 0).all().all()))
chequeo("cada pieza respeta su ruta", all(
    list(g.sort_values("t_inicio").estacion) == list(pr.set_index("producto").ruta[g["producto"].iloc[0]])
    for _, g in v[v.pieza.isin(pz[pz.t_sal.notna()].pieza)].groupby("pieza")))
mismo = True
for e in p.estacion:
    x = v[v.estacion == e].sort_values("t_inicio")
    cap = int(p.set_index("estacion").recursos[e])
    if cap == 1 and (x.t_inicio.values[1:] < x.t_fin.values[:-1] - 1e-9).any(): mismo = False
chequeo("una maquina (capacidad 1) nunca atiende dos piezas a la vez", mismo)
chequeo("utilizacion entre 0 y 1", bool(r["estaciones"].util.between(0, 1).all()))

# Con una correccion de logica deliberada: un modelo con tiempos > 0 pero sin variabilidad (desv=0) debe dar ciclo >= suma de tiempos
q = p.copy(); q["desv_min"] = 0
l2 = Linea(q, ia_min=10.0, llegadas="fija", fallas=False, semilla=1); l2.correr(); v2, pz2 = l2.tablas()
c = (pz2.t_sal - pz2.t_ent).dropna()
chequeo(f"sin cola ni variabilidad: ciclo = suma de tiempos ({c.mean():.2f} vs {q.tiempo_proceso_min.sum():.2f})", abs(c.mean() - q.tiempo_proceso_min.sum()) < 1e-6)

print(f"\nPrototipo listo: {r['terminadas']} terminadas, ciclo medio {r['ciclo_medio']:.1f} min, WIP max {r['wip_max']}")
