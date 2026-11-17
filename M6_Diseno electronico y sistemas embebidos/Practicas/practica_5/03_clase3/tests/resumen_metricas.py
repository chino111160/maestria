"""Resume la ÚLTIMA tabla de métricas de un registro serie de la Parte 3.
Uso: python -I tests/resumen_metricas.py evidencia/serial_xxx.log
Imprime: suma de stacks asignados, stack libre mínimo por tarea, heap mínimo, cola, y la tarea de
aplicación con más CPU. El porcentaje de CPU se calcula con el tiempo ABSOLUTO que imprime
vTaskGetRunTimeStats (en µs) dividido entre el tiempo desde el arranque, porque la columna de
porcentaje de ESP-IDF es entera y marca '<1%' para casi todas las tareas de este nodo."""
import re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
i = t.rfind("--- METRICAS")
f = t.find("--- FIN METRICAS", i)
b = t[i:f]
ms = int(re.search(r"t=(\d+) ms", b).group(1))
tareas = re.findall(r"^(T_\w+|Tmr Svc)\s+(\d+)\s+(\d+)\s*$", b, re.M)
print(f"t = {ms} ms")
print("Suma de stacks asignados (tareas T_*):", sum(int(a) for n, a, l in tareas if n.startswith("T_")), "B")
for n, a, l in tareas:
    print(f"  {n:<14} asignado {a:>5}  libre min {l:>5}  usado {int(a)-int(l):>5}")
hm = re.search(r"Heap libre: (\d+) B \| minimo: (\d+) B", b)
print("Heap libre", hm.group(1), "B | minimo", hm.group(2), "B")
q = re.search(r"ocupacion maxima (\d+) de (\d+) \| descartadas: corriente=(\d+) temperatura=(\d+)", b)
print(f"Cola: maxima {q.group(1)} de {q.group(2)}; descartadas corriente={q.group(3)} temperatura={q.group(4)}")
cpu = re.findall(r"^(\S+)\s+(\d+)\s+(?:<1|\d+)%", b, re.M)
app = [(n, int(us)) for n, us in cpu if n.startswith("T_") or n == "Tmr"]
tot = ms * 1000
print("CPU (tiempo absoluto / tiempo desde el arranque):")
for n, us in sorted(app, key=lambda x: -x[1]):
    print(f"  {n:<14} {us:>8} us  {100.0*us/tot:5.2f} %")
print("Tarea mas pesada:", max(app, key=lambda x: x[1])[0], f"{100.0*max(app, key=lambda x: x[1])[1]/tot:.2f} %")
