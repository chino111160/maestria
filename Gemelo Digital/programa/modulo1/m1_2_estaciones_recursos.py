# Estaciones, funciones y recursos (maquinas, operarios, recursos compartidos y limitados)
import math
import pandas as pd

est = pd.DataFrame({
    "estacion":   ["Lavado", "Llenado", "Tapado", "Etiquetado", "Empaque"],
    "maquina":    ["Lavadora L1", "Llenadora LL1", "Tapadora T1", "Etiquetadora E1", "Mesa de empaque"],
    "funcion":    ["Higienizar envase", "Dosificar liquido", "Sellar", "Identificar producto", "Agrupar en cajas"],
    "t_min":      [1.2, 1.8, 1.5, 2.4, 1.4],
    "maquinas":   [1, 1, 1, 1, 2],
    "operarios_por_maq": [0.5, 1, 0.5, 1, 1],
})
est["operarios_totales"] = est.maquinas * est.operarios_por_maq
print(est.to_string(index=False))

print("\nOperarios totales requeridos:", est.operarios_totales.sum())
disponibles = 4
print(f"Operarios disponibles: {disponibles}  -> recurso LIMITADO: faltan {est.operarios_totales.sum()-disponibles:.1f}")

# Recurso compartido: un tecnico de mantenimiento / setup atiende a Llenado y Etiquetado
print("\nRecurso compartido: 1 tecnico de setup atiende Llenado (5 min) y Etiquetado (8 min)")
cambios_por_turno = 6
print(f"Tiempo de tecnico requerido por turno = {cambios_por_turno}*(5+8) = {cambios_por_turno*13} min de 480 ({cambios_por_turno*13/480:.1%})")

# Cuantas maquinas hacen falta para una demanda de 200 u / 480 min (sin considerar fallas)
print("\nMaquinas necesarias para 200 u/turno:")
for r in est.itertuples():
    n = math.ceil(200 * r.t_min / 480)
    print(f"  {r.estacion:<11} {200*r.t_min:6.0f} min de trabajo / 480 -> {n} maquina(s) (tiene {r.maquinas})")
