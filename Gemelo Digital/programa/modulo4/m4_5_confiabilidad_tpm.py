# Confiabilidad y mantenimiento (TPM): paradas por MTBF y MTTR en una estacion saturada
import pandas as pd
from gd import Linea, cargar_parametros

et = cargar_parametros().query("estacion == 'Etiquetado'").copy()
T = 20000                                                  # ~42 turnos por corrida, para tener muchas fallas
filas = []
casos = [("Sin fallas", 0, 25), ("Base: MTBF 360 / MTTR 25", 360, 25), ("Peor: MTBF 180 / MTTR 25", 180, 25),
         ("TPM: MTTR 12 (reparar mas rapido)", 360, 12), ("TPM: MTBF 720 (prevenir fallas)", 720, 25),
         ("TPM: ambas mejoras", 720, 12)]
for nombre, mtbf, mttr in casos:
    q = et.copy(); q["mtbf_min"] = mtbf; q["mttr_min"] = mttr
    ls = [Linea(q, ia_min=1.0, llegadas="fija", t_sim=T, fallas=mtbf > 0, semilla=3 + k) for k in range(4)]
    rs = [l.correr() for l in ls]                                  # 4 corridas largas con semillas distintas
    paro = sum(l.paro["Etiquetado"] for l in ls) / 4
    teo = mtbf / (mtbf + mttr) if mtbf else 1.0
    filas.append({"caso": nombre, "disp_sim": 1 - paro / T, "disp_teorica": teo,
                  "u_por_h": sum(r["terminadas"] for r in rs) / 4 / T * 60, "paro_min_por_turno": paro / T * 480})
df = pd.DataFrame(filas)
base = df.u_por_h.iloc[0]
df["perdida_%"] = (1 - df.u_por_h / base) * 100
print(df.round(3).to_string(index=False))
print("\nDisponibilidad A = MTBF/(MTBF+MTTR). Reducir el MTTR a la mitad o duplicar el MTBF recupera produccion de forma casi equivalente.")
