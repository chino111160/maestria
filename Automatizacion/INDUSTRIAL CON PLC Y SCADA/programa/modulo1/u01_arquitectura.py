"""U1 — Arquitectura de una planta automatizada: lista de instrumentos y conteo de E/S.
Planta guía: tanque de agua con bomba, válvula de salida y calentador."""
import math

# (tag, descripción, nivel, tipo de señal, sentido)
instrumentos = [
    ("LT-101",  "Transmisor de nivel del tanque",        "campo",  "AI 4-20 mA", "entrada"),
    ("TT-102",  "Transmisor de temperatura (Pt100)",     "campo",  "AI 4-20 mA", "entrada"),
    ("FT-103",  "Caudalímetro de salida",                "campo",  "AI 4-20 mA", "entrada"),
    ("LSH-104", "Interruptor de nivel muy alto",         "campo",  "DI 24 V",    "entrada"),
    ("LSL-105", "Interruptor de nivel muy bajo",         "campo",  "DI 24 V",    "entrada"),
    ("HS-106",  "Pulsador de marcha",                    "campo",  "DI 24 V",    "entrada"),
    ("HS-107",  "Pulsador de paro (NC)",                 "campo",  "DI 24 V",    "entrada"),
    ("HS-108",  "Paro de emergencia (NC)",               "campo",  "DI 24 V",    "entrada"),
    ("YS-109",  "Confirmación de marcha de la bomba",    "campo",  "DI 24 V",    "entrada"),
    ("TSH-110", "Relé térmico de la bomba disparado",    "campo",  "DI 24 V",    "entrada"),
    ("P-101",   "Bomba (arranque por contactor)",        "campo",  "DQ 24 V",    "salida"),
    ("FV-111",  "Válvula de control de salida",          "campo",  "AQ 4-20 mA", "salida"),
    ("TY-112",  "Calentador por relé de estado sólido",  "campo",  "DQ 24 V",    "salida"),
    ("XL-113",  "Baliza de alarma",                      "campo",  "DQ 24 V",    "salida"),
]

print("Lista de instrumentos (nivel de campo)")
print(f"{'Tag':8} {'Señal':11} {'Sentido':8} Descripción")
for tag, desc, _, senal, sentido in instrumentos:
    print(f"{tag:8} {senal:11} {sentido:8} {desc}")

conteo = {}
for *_, senal, _s in instrumentos:
    tipo = senal.split()[0]
    conteo[tipo] = conteo.get(tipo, 0) + 1

print("\nConteo de E/S y dimensionamiento con 20 % de reserva")
print(f"{'Tipo':5} {'usadas':>6} {'con reserva':>11}")
for tipo in ("DI", "DQ", "AI", "AQ"):
    n = conteo.get(tipo, 0)
    print(f"{tipo:5} {n:>6} {math.ceil(n * 1.2):>11}")

# CPU 1214C DC/DC/DC: 14 DI, 10 DQ, 2 AI integradas (las AI integradas son 0-10 V)
cpu = {"DI": 14, "DQ": 10, "AI": 2, "AQ": 0}
print("\nComparación con una CPU S7-1214C (14 DI / 10 DQ / 2 AI 0-10 V integradas)")
for tipo in ("DI", "DQ", "AI", "AQ"):
    req = math.ceil(conteo.get(tipo, 0) * 1.2)
    falta = max(req - cpu[tipo], 0)
    nota = "suficiente" if falta == 0 else f"faltan {falta}: módulo de ampliación"
    if tipo == "AI":
        nota = "las AI integradas son 0-10 V: los 4-20 mA van a un módulo SM 1231"
    print(f"  {tipo}: requiere {req}, CPU trae {cpu[tipo]} -> {nota}")

print("\nNiveles de la pirámide para esta planta")
niveles = {
    "Campo": "LT/TT/FT, interruptores, pulsadores, contactor, válvula, SSR",
    "Control": "PLC: lógica de marcha/paro, enclavamientos, lazos PID de nivel y temperatura",
    "Supervisión": "HMI/SCADA: pantallas, alarmas, tendencias, histórico",
}
for k, v in niveles.items():
    print(f"  {k:12} {v}")
