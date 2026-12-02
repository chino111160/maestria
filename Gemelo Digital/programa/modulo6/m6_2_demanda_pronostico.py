# Integracion de la demanda: historicos y pronosticos; conversion de demanda en requerimientos productivos; demanda vs capacidad simulada
import numpy as np
import pandas as pd
from gd import cargar_parametros, cargar_productos, replicar

h = pd.read_csv("datos/demanda_historica.csv")
y = h.demanda_u.values
print(f"Historico: {len(y)} semanas | media {y.mean():.0f} u | min {y.min()} | max {y.max()}")
print("Primeras y ultimas semanas:", y[:3].tolist(), "...", y[-3:].tolist())

# Cuatro metodos de pronostico; cada uno devuelve h pronosticos hacia adelante
def media_movil(x, h, k=4): return np.full(h, x[-k:].mean())
def suavizado(x, h, a=0.3):
    s = x[0]
    for v in x[1:]: s = a * v + (1 - a) * s
    return np.full(h, s)
def regresion(x, h):
    t = np.arange(len(x)); b, a = np.polyfit(t, x, 1); return a + b * (len(x) + np.arange(h))
def holt(x, h, a=0.4, b=0.2):                      # suavizado exponencial con tendencia
    nivel, tend = x[0], x[1] - x[0]
    for v in x[1:]:
        previo = nivel; nivel = a * v + (1 - a) * (nivel + tend); tend = b * (nivel - previo) + (1 - b) * tend
    return nivel + tend * np.arange(1, h + 1)
metodos = {"media movil (4)": media_movil, "suavizado exp. (0.3)": suavizado, "regresion lineal": regresion, "Holt (nivel+tendencia)": holt}
corte = len(y) - 8
filas = []
for n, f in metodos.items():                         # evaluacion un paso adelante en las ultimas 8 semanas
    pred = [f(y[:k], 1)[0] for k in range(corte, len(y))]
    err = np.abs(np.array(pred) - y[corte:])
    filas.append({"metodo": n, "MAE": err.mean(), "MAPE_%": (err / y[corte:]).mean() * 100})
tab = pd.DataFrame(filas).set_index("metodo")
print("\nError de pronostico un paso adelante (ultimas 8 semanas):\n", tab.round(1).to_string())
mejor = tab.MAE.idxmin()
print("Mejor metodo:", mejor)
fut = metodos[mejor](y, 4)
print(f"Pronostico semanas 53-56 con '{mejor}': {fut.round(0).astype(int).tolist()}")

# Conversion de demanda semanal en requerimiento de minutos de maquina y comparacion con capacidad SIMULADA
p, pr = cargar_parametros(), cargar_productos()
mix = pr.set_index("producto").prob
tp = p.set_index("estacion").tiempo_proceso_min
min_Etiq = sum(mix[r.producto] * tp["Etiquetado"] * r.factor_tiempo for r in pr.itertuples() if "Etiquetado" in r.ruta)
print(f"\nMinutos de Etiquetado por unidad (segun mezcla) = {min_Etiq:.2f} min")
df, _ = replicar(p, 10, productos=pr, ia_min=1.2)                  # demanda muy alta: mide capacidad real del turno
cap_turno = df.buenas.mean()
print(f"Capacidad simulada de la linea = {cap_turno:.0f} u/turno buenas (con fallas, variabilidad y defectos)")
dias = 5
for k, f in enumerate(fut, start=53):
    por_dia = f / dias
    print(f"  Semana {k}: {f:.0f} u -> {por_dia:.0f} u/dia vs capacidad {cap_turno:.0f} -> {'FALTA capacidad' if por_dia > cap_turno else 'alcanza'} ({por_dia/cap_turno:.0%} de ocupacion)")
