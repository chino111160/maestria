"""Estimación de energía del nodo con las ecuaciones (1) y (2) de la guía (Parte 3).

    I_prom    = (I_activo * t_activo + I_reposo * t_reposo) / T          (1)
    Autonomia = C_bateria / I_prom                                       (2)

Uso: python -I tests/energia.py evidencia/serial_xxx.log [evidencia/serial_yyy.log ...]

t_activo se toma del tiempo de CPU MEDIDO de las tareas del nodo (T_alarma, T_corriente,
T_temperatura, T_panel y, con OPT_TEMP_TIMER, la tarea de timers), dividido entre el tiempo desde el
arranque, en la prueba de estrés (que es más activa que el funcionamiento normal: es una cota
superior). T_monitor se excluye en el caso "producción" porque es instrumentación de medida; el caso
"con T_monitor" lo incluye.

Corrientes del datasheet: ESP32 Series Datasheet v5.3, Table 4-2 "Power Consumption by Power Modes"
(p. 30), CPU encendida (modem-sleep, sin radio) a 160 MHz, chip de doble núcleo: 27 mA ~ 44 mA
(160 MHz es la frecuencia por defecto del proyecto: CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_160=y);
light-sleep: 0,8 mA. Son corrientes del CHIP: no incluyen el regulador ni el LED de una placa.
"""
import re
import sys

BATERIA_MAH = 2000.0          # la batería del ejemplo de la guía
I_ACTIVO_MA = (27.0, 44.0)    # Table 4-2: modem-sleep, 160 MHz, dual-core
I_LIGHT_SLEEP_MA = 0.8        # Table 4-2: light-sleep


def lee(ruta):
    t = open(ruta, encoding="utf-8", errors="replace").read()
    i = t.rfind("--- METRICAS")
    b = t[i:t.find("--- FIN METRICAS", i)]
    ms = int(re.search(r"t=(\d+) ms", b).group(1))
    cpu = dict((n, int(us)) for n, us in re.findall(r"^(\S+(?: Svc)?)\s+(\d+)\s+(?:<1|\d+)%", b, re.M))
    return ms, cpu


def autonomia(i_prom_ma):
    h = BATERIA_MAH / i_prom_ma
    return h, h / 24.0


for ruta in sys.argv[1:]:
    ms, cpu = lee(ruta)
    nodo = sum(us for n, us in cpu.items() if n in ("T_alarma", "T_corriente", "T_temperatura", "T_panel", "Tmr", "Tmr Svc"))
    mon = cpu.get("T_monitor", 0)
    print(f"\n{ruta}  (t = {ms} ms)")
    for etiqueta, us in (("produccion (sin T_monitor)", nodo), ("con T_monitor", nodo + mon)):
        t_act_ms_por_s = us / (ms * 1000.0) * 1000.0
        f = us / (ms * 1000.0)
        print(f"  {etiqueta}: t_activo = {t_act_ms_por_s:.2f} ms por segundo ({100*f:.2f} % de CPU)")
        # A: sin modos de ahorro (como está compilado): el procesador no duerme, I_reposo = I_activo
        for nombre, i_act in (("27 mA", I_ACTIVO_MA[0]), ("44 mA", I_ACTIVO_MA[1])):
            h, d = autonomia(i_act)
            print(f"    A) sin light-sleep, I = {nombre}: I_prom = {i_act:.1f} mA, autonomia = {h:.0f} h ({d:.1f} dias)")
        # B: light-sleep automatico entre ciclos
        for nombre, i_act in (("27 mA", I_ACTIVO_MA[0]), ("44 mA", I_ACTIVO_MA[1])):
            i_prom = f * i_act + (1.0 - f) * I_LIGHT_SLEEP_MA
            h, d = autonomia(i_prom)
            print(f"    B) con light-sleep, I_activo = {nombre}: I_prom = {i_prom:.3f} mA, autonomia = {h:.0f} h ({d:.1f} dias)")
