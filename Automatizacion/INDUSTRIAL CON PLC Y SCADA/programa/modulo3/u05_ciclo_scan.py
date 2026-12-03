"""U5 — El ciclo de scan: imagen de proceso, pulsos perdidos, orden de los renglones
y la «doble bobina»."""
import random

print("1) Un pulso más corto que el ciclo de scan puede perderse")
random.seed(1)
SCAN = 20.0                                     # ms
for ancho in (5, 10, 15, 25):
    perdidos = 0
    for _ in range(10000):
        inicio = random.uniform(0, SCAN)        # fase aleatoria respecto a la lectura de entradas
        # las entradas se leen en t = 0, 20, 40...; el pulso se ve si cubre algún instante de lectura
        if not any(inicio <= k * SCAN < inicio + ancho for k in range(1, 4)):
            perdidos += 1
    teo = max(0.0, 1 - ancho / SCAN)
    print(f"   pulso de {ancho:2d} ms, scan 20 ms -> perdidos {perdidos / 100:5.1f} % (teoría {teo:5.1%})")
print("   Solución: entradas rápidas (HSC), alarmas de proceso/OB de interrupción, o alargar el pulso.")


def ciclo(programa, entradas, memoria):
    """Un scan: 1) copiar entradas a la imagen (PII); 2) ejecutar; 3) copiar la imagen a las salidas."""
    pii = dict(entradas)                         # la imagen no cambia durante el ciclo
    piq = {}
    programa(pii, piq, memoria)
    return piq


print("\n2) El orden de los renglones importa: un renglón ve el valor que dejó el anterior")


def programa_a(i, q, m):                          # renglón 1 usa M0.0 ANTES de que el renglón 2 lo escriba
    q["Q0.0"] = m.get("M0.0", False)
    m["M0.0"] = i["I0.0"]


def programa_b(i, q, m):                          # mismo código con los renglones invertidos
    m["M0.0"] = i["I0.0"]
    q["Q0.0"] = m.get("M0.0", False)


for nombre, prog in (("A (lee y luego escribe)", programa_a), ("B (escribe y luego lee)", programa_b)):
    mem, salidas = {}, []
    for entrada in (False, True, True, False, False):
        salidas.append(int(ciclo(prog, {"I0.0": entrada}, mem)["Q0.0"]))
    print(f"   Programa {nombre}: I0.0 = 0 1 1 0 0 -> Q0.0 = {' '.join(map(str, salidas))}")
print("   El programa A responde un ciclo tarde: a 20 ms de scan es invisible, pero en una")
print("   secuencia rápida o con contadores puede producir errores difíciles de encontrar.")

print("\n3) Doble bobina: dos renglones escriben la misma salida; gana el último")


def doble_bobina(i, q, m):
    q["Q0.1"] = i["marcha_local"]               # renglón 5
    q["Q0.1"] = i["marcha_remota"]              # renglón 40 (otro programador, otro día)


for loc, rem in ((1, 0), (0, 1), (1, 1)):
    q = ciclo(doble_bobina, {"marcha_local": bool(loc), "marcha_remota": bool(rem)}, {})
    print(f"   local = {loc}, remota = {rem} -> bomba = {int(q['Q0.1'])}")
print("   Con local = 1 la bomba NO arranca: el renglón 40 la sobrescribe. Regla: cada salida")
print("   se escribe en un solo lugar (q = local OR remota). TIA Portal lo advierte en las")
print("   referencias cruzadas; el PLC lo acepta sin error.")
