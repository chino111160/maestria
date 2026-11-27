# Genera las figuras del documento «Fundamentos y términos explicados» (guia_estudio/img/f_*.png).
# Uso: python figuras_fundamentos.py
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
os.makedirs(IMG, exist_ok=True)
AZUL, AZUL_CLARO, VERDE, ROJO, GRIS, NARANJA = "#00467F", "#D6E4F0", "#2E7D32", "#B71C1C", "#555555", "#E65100"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def caja(ax, x, y, w, h, texto, color=AZUL_CLARO, borde=AZUL, size=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec=borde, lw=1.2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=size,
            fontweight="bold" if bold else "normal")


def flecha(ax, x1, y1, x2, y2, texto="", color=GRIS, size=8, dy=0.08, estilo="->"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=estilo, color=color, lw=1.3))
    if texto:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, texto, ha="center", va="bottom", fontsize=size, color=color)


def guardar(fig, nombre):
    fig.savefig(os.path.join(IMG, nombre), dpi=200, bbox_inches="tight")
    plt.close(fig)


# 1) El microcontrolador por dentro
def micro():
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.2, 0.2), 9.6, 5.0, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc="#F7F9FC", ec=AZUL, lw=1.8))
    ax.text(5, 4.95, "Microcontrolador ESP32 (un solo chip)", ha="center", fontsize=11, fontweight="bold", color=AZUL)
    caja(ax, 0.6, 3.0, 2.6, 1.5, "CPU\n2 núcleos Xtensa\n160 MHz", bold=False)
    caja(ax, 3.7, 3.0, 2.6, 1.5, "RAM ≈ 520 KB\n(datos que cambian:\nvariables, pilas)", color="#EAF5EA", borde=VERDE)
    caja(ax, 6.8, 3.0, 2.6, 1.5, "Flash 4 MB\n(el programa;\nno se borra al apagar)", color="#FFF4E0", borde=NARANJA)
    ax.plot([0.6, 9.4], [2.55, 2.55], color=GRIS, lw=3)
    ax.text(5, 2.62, "bus interno (los «cables» por donde viajan los datos)", ha="center", va="bottom", fontsize=8, color=GRIS)
    perifs = ["GPIO\n(pines)", "ADC\n(0–4095)", "Temporizadores", "UART\n(consola)", "Wi-Fi /\nBluetooth"]
    for i, t in enumerate(perifs):
        caja(ax, 0.6 + i * 1.78, 0.6, 1.6, 1.4, t, color="#F1E8F8", borde="#6A1B9A", size=8.5)
        ax.plot([1.4 + i * 1.78, 1.4 + i * 1.78], [2.0, 2.55], color=GRIS, lw=1.2)
    for x in (1.9, 5.0, 8.1):
        ax.plot([x, x], [2.55, 3.0], color=GRIS, lw=1.2)
    ax.text(5, 0.32, "Periféricos: la «interfaz» del chip con el mundo exterior", ha="center", fontsize=8.5, color="#6A1B9A")
    guardar(fig, "f_micro.png")


# 2) Pull-up, pulsador activo en bajo y flanco de bajada
def pullup():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={"width_ratios": [1, 1.35]})
    a1.set_xlim(0, 4); a1.set_ylim(0, 5); a1.axis("off")
    a1.text(2, 4.75, "3,3 V", ha="center", fontsize=10, fontweight="bold", color=ROJO)
    a1.plot([2, 2], [4.6, 4.2], color="k")
    xs = [2, 2.25, 1.75, 2.25, 1.75, 2.25, 1.75, 2]
    ys = np.linspace(4.2, 3.0, len(xs))
    a1.plot(xs, ys, color="k")
    a1.text(2.4, 3.6, "resistencia\npull-up\n(interna)", fontsize=8, va="center")
    a1.plot([2, 2], [3.0, 2.4], color="k")
    a1.plot([2, 3.4], [2.4, 2.4], color="k"); a1.plot(3.45, 2.4, "o", color=AZUL)
    a1.text(3.45, 2.65, "GPIO27", ha="center", fontsize=8.5, color=AZUL, fontweight="bold")
    a1.plot([2, 2], [2.4, 1.9], color="k")
    a1.plot([2, 2.45], [1.9, 1.45], color="k"); a1.plot([2, 2], [1.35, 0.9], color="k")
    a1.plot([1.7, 2.6], [1.75, 1.75], color="k", lw=0.8, ls=":")
    a1.text(2.55, 1.55, "pulsador", fontsize=8)
    for i, w in enumerate((0.5, 0.33, 0.16)):
        a1.plot([2 - w, 2 + w], [0.9 - i * 0.12, 0.9 - i * 0.12], color="k")
    a1.text(2, 0.35, "GND (0 V)", ha="center", fontsize=9)
    a1.text(0.0, 4.75, "Circuito", fontsize=10, fontweight="bold", color=AZUL)

    t = np.linspace(0, 10, 1000)
    v = np.where((t > 3) & (t < 6.5), 0.0, 3.3)
    reb = (t > 3) & (t < 3.6)
    v[reb] = np.where(np.sin(t[reb] * 60) > 0, 0, 3.3)
    a2.plot(t, v, color=AZUL, lw=1.6)
    a2.set_ylim(-0.6, 4.4); a2.set_xlim(0, 10)
    a2.set_yticks([0, 3.3]); a2.set_yticklabels(["0 (bajo)", "1 (alto)"])
    a2.set_xticks([]); a2.set_xlabel("tiempo")
    a2.annotate("flanco de bajada\n(se presiona → ISR)", xy=(3.0, 1.6), xytext=(0.3, 0.9), fontsize=8, color=ROJO,
                arrowprops=dict(arrowstyle="->", color=ROJO))
    a2.annotate("rebotes", xy=(3.35, 3.3), xytext=(4.2, 3.9), fontsize=8, color=NARANJA,
                arrowprops=dict(arrowstyle="->", color=NARANJA))
    a2.annotate("flanco de subida\n(se suelta)", xy=(6.5, 1.6), xytext=(7.1, 0.9), fontsize=8, color=GRIS,
                arrowprops=dict(arrowstyle="->", color=GRIS))
    a2.set_title("Tensión en GPIO27", fontsize=10, color=AZUL, fontweight="bold", loc="left")
    for s in ("top", "right"):
        a2.spines[s].set_visible(False)
    fig.tight_layout()
    guardar(fig, "f_pullup.png")


# 3) ADC: escalera de cuantización
def adc():
    fig, ax = plt.subplots(figsize=(8, 3.6))
    v = np.linspace(0, 3.3, 2000)
    bits = 3   # ilustrativo: 3 bits = 8 escalones
    n = np.floor(v / 3.3 * (2 ** bits - 0.0001))
    ax.plot(v, v / 3.3 * (2 ** bits - 1), color=GRIS, ls="--", lw=1, label="tensión real (continua)")
    ax.step(v, n, where="post", color=AZUL, lw=2, label="número que entrega el ADC (escalones)")
    ax.set_xlabel("tensión en el pin (V)")
    ax.set_ylabel("número digital")
    ax.set_yticks(range(2 ** bits))
    ax.set_title("ADC de 3 bits (8 escalones) para que se vea; el del ESP32 tiene 12 bits = 4096 escalones",
                 fontsize=9.5, color=AZUL, loc="left")
    ax.legend(fontsize=8, loc="upper left", frameon=False)
    ax.text(2.2, 1.2, "Con 12 bits, cada escalón\nmide 3,3 V / 4096 ≈ 0,8 mV", fontsize=8.5,
            bbox=dict(fc="#FFF4E0", ec=NARANJA))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    guardar(fig, "f_adc.png")


# 4) Del código fuente al chip
def compilacion():
    fig, ax = plt.subplots(figsize=(10, 2.6))
    ax.set_xlim(0, 13.0); ax.set_ylim(0, 3); ax.axis("off")
    pasos = [("main.c\n(texto en C)", "#F7F9FC"), ("Compilador\ngcc", AZUL_CLARO), ("main.c.obj\n(código máquina)", "#F7F9FC"),
             ("Enlazador\n+ bibliotecas\nESP-IDF/FreeRTOS", AZUL_CLARO), ("proyecto.elf\n(+ huella SHA-256)", "#F7F9FC"),
             ("Flash del ESP32\no simulador Wokwi", "#EAF5EA")]
    x = 0.1
    for i, (t, c) in enumerate(pasos):
        caja(ax, x, 0.9, 1.95, 1.3, t, color=c, size=7.5)
        if i < len(pasos) - 1:
            flecha(ax, x + 1.98, 1.55, x + 2.17, 1.55)
        x += 2.17
    ax.text(3.25, 0.45, "aquí salen errores y advertencias", ha="center", fontsize=8, color=ROJO)
    ax.text(6.5, 2.5, "todo esto lo orquesta  idf.py build  (CMake planifica, ninja ejecuta)", ha="center", fontsize=8.5,
            color=AZUL)
    guardar(fig, "f_compilacion.png")


# 5) Estados de una tarea
def estados():
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
    caja(ax, 0.4, 3.2, 2.6, 1.1, "LISTA\n(quiere correr)", color="#FFF4E0", borde=NARANJA, bold=True)
    caja(ax, 7.0, 3.2, 2.6, 1.1, "EN EJECUCIÓN\n(usa la CPU)", color="#EAF5EA", borde=VERDE, bold=True)
    caja(ax, 3.7, 0.4, 2.6, 1.1, "BLOQUEADA\n(espera algo)", color="#FDECEA", borde=ROJO, bold=True)
    flecha(ax, 3.05, 4.0, 6.95, 4.0)
    ax.text(5.0, 4.45, "el planificador la elige\n(es la de mayor prioridad)", ha="center", fontsize=7.5, color=GRIS)
    flecha(ax, 6.95, 3.45, 3.05, 3.45)
    ax.text(5.0, 2.75, "otra de mayor prioridad\nla expropia", ha="center", fontsize=7.5, color=GRIS)
    flecha(ax, 8.0, 3.15, 6.0, 1.55, "", size=7.5)
    ax.text(8.15, 2.2, "espera tiempo, cola,\nmutex o notificación\n(vTaskDelayUntil, xQueueReceive…)", fontsize=7.5, color=GRIS)
    flecha(ax, 4.0, 1.55, 1.8, 3.15, "", size=7.5)
    ax.text(0.0, 2.0, "llegó lo que esperaba\n(pasó el tiempo, llegó\nun dato, la ISR avisó)", fontsize=7.5, color=GRIS)
    guardar(fig, "f_estados.png")


# 6) Cola productor-consumidor
def cola():
    fig, ax = plt.subplots(figsize=(9, 3.0))
    ax.set_xlim(0, 12); ax.set_ylim(-0.4, 3.2); ax.axis("off")
    caja(ax, 0.1, 1.9, 2.3, 0.9, "T_corriente\n(10 por segundo)", size=8.5)
    caja(ax, 0.1, 0.4, 2.3, 0.9, "T_temperatura\n(1 por segundo)", size=8.5)
    for i in range(10):
        lleno = i < 7
        ax.add_patch(plt.Rectangle((3.6 + i * 0.52, 1.1), 0.48, 0.9, fc=AZUL_CLARO if lleno else "white", ec=AZUL))
        ax.text(3.84 + i * 0.52, 1.55, "C" if (lleno and i != 4) else ("T" if lleno else ""), ha="center", va="center",
                fontsize=8)
    ax.text(6.2, 2.35, "cola de 10 huecos (FIFO: el primero que entra es el primero que sale)", ha="center", fontsize=8.5,
            color=AZUL)
    flecha(ax, 2.45, 2.35, 3.55, 1.7)
    flecha(ax, 2.45, 0.85, 3.55, 1.4)
    ax.text(2.6, 1.55, "xQueueSend", fontsize=7.5, color=GRIS, ha="left", va="center", rotation=90)
    caja(ax, 9.6, 1.1, 2.3, 0.9, "T_panel\n(vacía cada 1 s)", size=8.5, color="#EAF5EA", borde=VERDE)
    flecha(ax, 8.85, 1.55, 9.55, 1.55, "xQueueReceive", size=7.5, dy=0.5)
    ax.text(6.0, -0.25, "C = lectura de corriente · T = lectura de temperatura · si la cola está llena, la lectura se descarta y se cuenta",
            ha="center", fontsize=7.5, color=GRIS)
    guardar(fig, "f_cola.png")


# 7) Condición de carrera y mutex
def mutex():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 3.8), sharex=True)
    for ax, titulo in ((a1, "Sin mutex: el texto se mezcla"), (a2, "Con mutex: cada una espera su turno")):
        ax.set_ylim(0, 2.2); ax.set_xlim(0, 20); ax.set_yticks([0.6, 1.6])
        ax.set_yticklabels(["T_alarma", "T_panel"], fontsize=8.5)
        ax.set_title(titulo, fontsize=9.5, loc="left", color=AZUL, fontweight="bold")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    a1.broken_barh([(1, 6), (9, 8)], (1.3, 0.6), fc=AZUL_CLARO, ec=AZUL)
    a1.broken_barh([(7, 2)], (0.3, 0.6), fc="#FDECEA", ec=ROJO)
    a1.text(4, 1.6, "«PANEL… Corriente:»", ha="center", fontsize=7.5)
    a1.text(13, 1.6, "«12.3 A … Temperatura…»", ha="center", fontsize=7.5)
    a1.text(8, 0.6, "«Alarma…»", ha="center", fontsize=7.5)
    a1.text(19.8, 1.0, "consola: PANEL… Corriente: Alarma… 12.3 A", ha="right", fontsize=7.5, color=ROJO)
    a2.broken_barh([(1, 14)], (1.3, 0.6), fc=AZUL_CLARO, ec=AZUL)
    a2.text(8, 1.6, "toma mutex → imprime el panel completo → suelta mutex", ha="center", fontsize=7.5)
    a2.broken_barh([(7, 8)], (0.3, 0.6), fc="#FFFFFF", ec=GRIS, hatch="//")
    a2.text(11, 0.6, "bloqueada esperando el mutex", ha="center", fontsize=7.5, color=GRIS)
    a2.broken_barh([(15, 2)], (0.3, 0.6), fc="#FDECEA", ec=ROJO)
    a2.text(16, 0.6, "«Alarma…»", ha="center", fontsize=7.5)
    a2.set_xticks([]); a2.set_xlabel("tiempo")
    fig.tight_layout()
    guardar(fig, "f_mutex.png")


# 8) Interrupción: la ISR avisa, la tarea trabaja
def isr():
    fig, ax = plt.subplots(figsize=(9, 2.9))
    ax.set_xlim(0, 20); ax.set_ylim(0, 3.2); ax.set_yticks([0.5, 1.5, 2.5])
    ax.set_yticklabels(["T_alarma (4)", "ISR", "T_panel (1)"], fontsize=8.5)
    ax.broken_barh([(0.5, 6.5), (10.5, 8)], (2.2, 0.6), fc=AZUL_CLARO, ec=AZUL)
    ax.broken_barh([(7, 0.8)], (1.2, 0.6), fc="#FDECEA", ec=ROJO)
    ax.broken_barh([(7.8, 2.7)], (0.2, 0.6), fc="#EAF5EA", ec=VERDE)
    ax.axvline(7, color=ROJO, ls=":", lw=1)
    ax.text(7, 3.0, "se presiona el pulsador", ha="center", fontsize=8, color=ROJO)
    ax.text(7.4, 1.5, "ISR: toma la hora\ny notifica", ha="left", va="center", fontsize=7.5, color=ROJO)
    ax.text(9.15, 0.5, "apaga LED,\nimprime latencia", ha="center", va="center", fontsize=7)
    ax.text(14.5, 2.5, "T_panel continúa donde quedó", ha="center", va="center", fontsize=7.5)
    ax.annotate("", xy=(8.2, 0.05), xytext=(7, 0.05), arrowprops=dict(arrowstyle="<->", color=GRIS))
    ax.text(7.6, -0.15, "latencia: pulsación → LED apagado ≈ 20 µs", ha="center", va="top", fontsize=7.5, color=GRIS)
    ax.set_xticks([]); ax.set_ylim(-0.6, 3.2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    guardar(fig, "f_isr.png")


# 9) Inversión de prioridad
def inversion():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 4.2), sharex=True)
    for ax, titulo in ((a1, "Inversión de prioridad (con un semáforo simple)"),
                       (a2, "Con mutex y herencia de prioridad (lo que usa el nodo)")):
        ax.set_ylim(0, 3.2); ax.set_xlim(0, 22); ax.set_yticks([0.5, 1.5, 2.5])
        ax.set_yticklabels(["T_panel (1)", "T_corriente (3)", "T_alarma (4)"], fontsize=8)
        ax.set_title(titulo, fontsize=9.5, loc="left", color=AZUL, fontweight="bold")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    a1.broken_barh([(0, 4), (13, 3)], (0.2, 0.6), fc=AZUL_CLARO, ec=AZUL)
    a1.broken_barh([(5, 8)], (1.2, 0.6), fc="#FFF4E0", ec=NARANJA)
    a1.broken_barh([(4, 12)], (2.2, 0.6), fc="white", ec=GRIS, hatch="//")
    a1.broken_barh([(16, 2)], (2.2, 0.6), fc="#FDECEA", ec=ROJO)
    a1.text(10, 2.5, "la más urgente espera… a una de prioridad media", ha="center", fontsize=7.5, color=ROJO)
    a1.text(2, 0.5, "tiene el mutex", ha="center", fontsize=7)
    a2.broken_barh([(0, 4)], (0.2, 0.6), fc=AZUL_CLARO, ec=AZUL)
    a2.broken_barh([(4, 3)], (0.2, 0.6), fc="#FDECEA", ec=ROJO, hatch="..")
    a2.text(5.5, 0.5, "sube a prio 4", ha="center", fontsize=7)
    a2.broken_barh([(4, 3)], (2.2, 0.6), fc="white", ec=GRIS, hatch="//")
    a2.broken_barh([(7, 2)], (2.2, 0.6), fc="#FDECEA", ec=ROJO)
    a2.broken_barh([(9, 8)], (1.2, 0.6), fc="#FFF4E0", ec=NARANJA)
    a2.text(8, 2.5, "espera corta", ha="center", fontsize=7, color=VERDE)
    a2.set_xticks([]); a2.set_xlabel("tiempo")
    fig.tight_layout()
    guardar(fig, "f_inversion.png")


# 10) Mapa de conceptos
def mapa():
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
    caja(ax, 0.2, 5.6, 3.4, 1.1, "HARDWARE\nESP32, pines, ADC,\nsensores, LED, relé", color="#F1E8F8", borde="#6A1B9A", bold=True)
    caja(ax, 4.3, 5.6, 3.4, 1.1, "SOFTWARE\nlenguaje C, funciones,\nvariables, bibliotecas", color=AZUL_CLARO, bold=True)
    caja(ax, 8.4, 5.6, 3.4, 1.1, "HERRAMIENTAS\ncompilador, ESP-IDF,\nVS Code, Git", color="#F7F9FC", bold=True)
    caja(ax, 2.3, 3.2, 3.4, 1.3, "RTOS (FreeRTOS)\ntareas, prioridades, cola,\nmutex, ISR, pila", color="#FFF4E0", borde=NARANJA, bold=True)
    caja(ax, 6.4, 3.2, 3.4, 1.3, "IA GENERATIVA\nescribe el firmware a\npartir de la especificación", color="#FDECEA", borde=ROJO, bold=True)
    caja(ax, 3.3, 0.5, 5.4, 1.5, "VERIFICACIÓN EN 7 CAPAS\ncompilador · cppcheck · clang-tidy · MISRA\nsimulación (Wokwi) · medición · revisión manual",
         color="#EAF5EA", borde=VERDE, bold=True)
    flecha(ax, 1.9, 5.55, 3.6, 4.55); flecha(ax, 6.0, 5.55, 4.5, 4.55)
    flecha(ax, 6.0, 5.55, 7.8, 4.55); flecha(ax, 10.1, 5.55, 9.3, 4.55)
    flecha(ax, 10.6, 5.55, 8.6, 2.05)
    flecha(ax, 4.0, 3.15, 5.0, 2.05); flecha(ax, 8.1, 3.15, 7.0, 2.05)
    ax.text(6.0, 2.55, "¿el código de la IA cumple?", ha="center", fontsize=8.5, color=GRIS)
    guardar(fig, "f_mapa.png")


if __name__ == "__main__":
    for f in (micro, pullup, adc, compilacion, estados, cola, mutex, isr, inversion, mapa):
        f()
    print("Figuras generadas en", IMG)
