"""Fusion por ponderacion de precision (Nivel 1 de la Fase 3 del protocolo de tesis, ecuacion 1).

    q_fusionado = (sum w_k * q_k) / (sum w_k),     w_k = 1 / sigma_k^2

Si una fuente no esta disponible (None) su peso es 0 y los demas se renormalizan solos:
asi se obtiene la "degradacion controlada". La incertidumbre del resultado, 1 / sum(w_k),
es el resultado estandar para fuentes independientes (lo agrego yo: el protocolo no da esa formula).
"""
import math

# Desviaciones tipicas SUPUESTAS (veh/min) solo para la demostracion. En la tesis se estiman
# con el dataset Cuenca-ITS (vision) y en la calibracion de cuatro semanas (externas e historico).
SIGMA = {"vision": 3.0, "externo": 8.0, "historico": 12.0}


def fusionar(medidas, sigma=SIGMA):
    """medidas: {'vision': 41.2, 'externo': None, 'historico': 38.0}.
    Devuelve (flujo, sigma_resultante, pesos_normalizados, fuentes_activas)."""
    w = {k: 1.0 / sigma[k] ** 2 for k, v in medidas.items() if v is not None and not math.isnan(v)}
    if not w:
        return None, None, {}, 0
    total = sum(w.values())
    q = sum(w[k] * medidas[k] for k in w) / total
    pesos = {k: w[k] / total for k in w}
    return q, math.sqrt(1.0 / total), pesos, len(w)


def calidad(n_fuentes, n_total=3):
    """Etiqueta de calidad: 3 fuentes = BUENA, 1-2 = DEGRADADA, 0 = SIN_DATOS."""
    if n_fuentes == 0:
        return "SIN_DATOS"
    return "BUENA" if n_fuentes == n_total else "DEGRADADA"


if __name__ == "__main__":
    caso = {"vision": 40.0, "externo": 46.0, "historico": 36.0}
    for quitar in (None, "vision", "externo", "historico"):
        m = dict(caso)
        if quitar:
            m[quitar] = None
        q, s, pesos, n = fusionar(m)
        print(f"sin {quitar or 'nada':9s} -> q={q:5.1f} veh/min  sigma={s:4.2f}  fuentes={n}  "
              f"pesos={ {k: round(v, 2) for k, v in pesos.items()} }")
