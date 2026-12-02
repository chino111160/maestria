# Restricciones operativas: recursos limitados, capacidad maxima de las estaciones y condiciones que generan esperas
import pandas as pd
from gd import Linea, cargar_parametros, replicar

p = cargar_parametros()
filas, N = [], 20
for cap in (None, 5, 2, 1):
    ls = [Linea(p, ia_min=2.4, buffer_cap=cap, semilla=60 + s) for s in range(N)]
    rs = [l.correr() for l in ls]
    bloq = []
    for l in ls:
        v, _ = l.tablas(); bloq.append((v.t_salida - v.t_fin).clip(lower=0).sum())
    est = [r["estaciones"].set_index("estacion").cola_media for r in rs]
    cola = pd.concat(est, axis=1).mean(axis=1)
    filas.append({"buffer": "ilimitado" if cap is None else cap,
                  "terminadas": sum(r["terminadas"] for r in rs) / N,
                  "cola_entrada(Lavado)": cola["Lavado"],
                  "cola_interna": cola.drop("Lavado").sum(),
                  "min_bloqueados": sum(bloq) / N})
print(f"Efecto de limitar el espacio entre estaciones (buffer), demanda alta ia=2.4 - promedio de {N} replicas:\n")
print(pd.DataFrame(filas).round(1).to_string(index=False))
print("\nLectura: el buffer pequeno casi no cambia la produccion (la manda el cuello), pero EMPUJA el WIP hacia la entrada")
print("y bloquea estaciones (minutos con la pieza terminada que no puede avanzar).")

print("\nCapacidad por recursos: Etiquetado con 1 vs 2 maquinas (demanda alta, ia=1.8):")
for rec in (1, 2):
    q = p.copy(); q.loc[q.estacion == "Etiquetado", "recursos"] = rec
    df, _ = replicar(q, 8, ia_min=1.8)
    print(f"  {rec} maquina(s): terminadas {df.terminadas.mean():6.1f} | ciclo {df.ciclo_medio.mean():6.1f} min | WIP prom {df.wip_prom.mean():5.1f}")
