"""Verdad simulada del flujo vehicular (veh/min) en dos intersecciones.

Los publicadores la usan para fabricar sus mediciones y la fusion para calcular el error.
En la tesis real no existe: la verdad de referencia seria el aforo manual.
"""
import math
import time

INTERSECCIONES = {
    "americas-ordonez": {"base": 28.0, "amp": 10.0, "fase": 0.0},
    "huayna-capac": {"base": 20.0, "amp": 8.0, "fase": 1.2},
}

# Un "dia" acelerado: el flujo sube y baja en 120 s para verlo en una demostracion corta
PERIODO_CICLO_S = 120.0


def flujo_real(interseccion, t=None):
    p = INTERSECCIONES[interseccion]
    t = time.time() if t is None else t
    return p["base"] + p["amp"] * math.sin(2 * math.pi * t / PERIODO_CICLO_S + p["fase"])


def flujo_historico(interseccion):
    # El historico solo conoce el promedio tipico: no sabe como va el dia de hoy
    return INTERSECCIONES[interseccion]["base"]
