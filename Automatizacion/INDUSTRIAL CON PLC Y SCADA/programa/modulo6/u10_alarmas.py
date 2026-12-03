"""U10 — Gestión de alarmas: alarmas que «parpadean» (chattering), banda muerta,
retardo y estados ISA-18.2."""
import math
import random
from plc import Alarma

random.seed(7)
DT = 1.0                                                  # s
# Nivel que ronda el límite de alarma alta (85 %) con ruido de medición
nivel = [84.0 + 1.5 * math.sin(2 * math.pi * k / 600) + random.gauss(0, 0.6) for k in range(3600)]

print("Nivel LT-101 rondando el límite LAH = 85 % durante 1 h, ruido de ±0.6 %\n")
print(f"{'Configuración':36} {'activaciones/h':>14}")
for nombre, banda, retardo in (("sin banda ni retardo", 0.0, 0.0), ("banda muerta 1 %", 1.0, 0.0),
                              ("retardo 10 s", 0.0, 10.0), ("banda 1 % + retardo 10 s", 1.0, 10.0)):
    a = Alarma("LAH-101", 85.0, "H", banda, retardo)
    n = sum(1 for pv in nivel if a.actualizar(pv, DT) == "ACTIVA")
    print(f"{nombre:36} {n:14d}")
print("Referencia ISA-18.2 / EEMUA 191: ~1 alarma cada 10 min por operador es manejable;")
print("más de 10 en 10 min es una «inundación de alarmas».")

print("\nEstados de una alarma (ISA-18.2) ante un ciclo completo")
a = Alarma("TAH-102", 90.0, "H", banda=2.0)
pasos = [("normal", 80), ("supera 90", 93), ("operador reconoce", None), ("baja a 89 (dentro de banda)", 89),
         ("baja a 87", 87), ("supera de nuevo", 95), ("retorna sin reconocer", 80), ("operador reconoce", None)]
for desc, pv in pasos:
    if pv is None:
        a.reconocer()
        ev = "—"
    else:
        ev = a.actualizar(pv, DT) or "—"
    print(f"   {desc:28} evento: {ev:8} estado: {a.estado}")
