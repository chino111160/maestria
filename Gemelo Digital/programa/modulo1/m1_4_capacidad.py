# Capacidad productiva: u/h y u/turno por estacion, comparacion y cuello de botella inicial
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

p = pd.read_csv("datos/linea_botellas.csv")
TURNO = 480
p["cap_h_nominal"] = 60 / p.tiempo_proceso_min * p.recursos
p["disp"] = p.mtbf_min / (p.mtbf_min + p.mttr_min)
p["cap_h_efectiva"] = p.cap_h_nominal * p.disp * p.calidad
p["cap_turno"] = p.cap_h_efectiva * TURNO / 60
print(p[["estacion", "recursos", "cap_h_nominal", "disp", "calidad", "cap_h_efectiva", "cap_turno"]].round(2).to_string(index=False))

nom = p.loc[p.cap_h_nominal.idxmin(), "estacion"]
efe = p.loc[p.cap_h_efectiva.idxmin(), "estacion"]
print(f"\nCuello nominal: {nom} | cuello efectivo: {efe} | capacidad de la linea = {p.cap_turno.min():.0f} u/turno")
orden = p.sort_values("cap_h_efectiva")
print("Ranking de restriccion:", " < ".join(orden.estacion))
print("Holgura de cada estacion frente al cuello:",
      {r.estacion: f"{r.cap_h_efectiva/orden.cap_h_efectiva.iloc[0]-1:+.0%}" for r in p.itertuples()})

ax = p.set_index("estacion")[["cap_h_nominal", "cap_h_efectiva"]].plot.bar(figsize=(7, 3.5), rot=0)
ax.set_ylabel("unidades por hora"); plt.tight_layout(); plt.savefig("figs/m1_capacidad.png", dpi=130)
