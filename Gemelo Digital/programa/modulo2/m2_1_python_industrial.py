# Fundamentos de Python aplicados a operaciones industriales
# 1) Variables, tipos y operadores
estacion = "Etiquetado"          # str
t_proceso = 2.4                  # float (min)
recursos = 1                     # int
activa = True                    # bool
cap_h = 60 / t_proceso * recursos
print(f"{estacion}: {type(estacion).__name__}, {type(t_proceso).__name__}, {type(recursos).__name__}, {type(activa).__name__}")
print(f"Capacidad = 60/{t_proceso}*{recursos} = {cap_h} u/h | resto de 480 min entre ciclos: {480 % t_proceso:.1f} | 480//2.4 = {480 // t_proceso:.0f} unidades")

# 2) Estructuras de datos: lista de tuplas y diccionario
etapas = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5), ("Etiquetado", 2.4), ("Empaque", 1.4)]
tiempos = dict(etapas)
print("\nDiccionario:", tiempos)

# 3) Estructuras condicionales
takt = 2.5
for nombre, t in etapas:
    if t > takt:
        estado = "CRITICA"
    elif t > 0.9 * takt:
        estado = "al limite"
    else:
        estado = "holgada"
    print(f"  {nombre:<11} t={t:<4} vs takt {takt}: {estado}")

# 4) Estructuras repetitivas: simular un turno en 'pasos' a mano
t, producidas = 0.0, 0
while t + t_proceso <= 480:
    t += t_proceso
    producidas += 1
print(f"\nwhile: en 480 min se producen {producidas} unidades (reloj final {t:.1f})")

# 5) Funciones y comprension de listas
def capacidad(t_min, recursos=1, disponibilidad=1.0):
    """unidades por hora"""
    return 60 / t_min * recursos * disponibilidad

caps = [round(capacidad(t), 1) for _, t in etapas]
print("Capacidades u/h:", caps, "| cuello:", etapas[caps.index(min(caps))][0])
print("Con A=0.94:", round(capacidad(2.4, disponibilidad=0.94), 2), "u/h")

# 6) Funciones aplicadas a una orden de produccion
def tiempo_orden(n, tiempos):
    return sum(tiempos) + (n - 1) * max(tiempos)

print(f"Tiempo de una orden de 120 u: {tiempo_orden(120, [t for _, t in etapas]):.1f} min")
