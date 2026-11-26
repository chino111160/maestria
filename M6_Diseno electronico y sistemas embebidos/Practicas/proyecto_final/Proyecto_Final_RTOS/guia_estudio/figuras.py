# Genera las figuras de la guía de estudio (guia_estudio/img/).
# Uso: python figuras.py
import math
import os
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
os.makedirs(IMG, exist_ok=True)
CAPTURAS = r"C:\Users\chino\AppData\Local\Temp\claude\2d936316cf3843f6\8a049fe1-9742-43ae-a0dd-509bd7ee030c\images"
AZUL, AZUL_CLARO, VERDE, ROJO, GRIS = "#00467F", "#D6E4F0", "#2E7D32", "#B71C1C", "#555555"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def caja(ax, x, y, w, h, texto, color=AZUL_CLARO, borde=AZUL, size=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec=borde, lw=1.2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=size,
            fontweight="bold" if bold else "normal")


def flecha(ax, x1, y1, x2, y2, texto="", color=GRIS, size=8, dy=0.12):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.3))
    if texto:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, texto, ha="center", va="bottom", fontsize=size, color=color)


# 1) Recortes de las capturas del ensayo (26-nov-2026)
def recortes():
    origen = os.path.join(CAPTURAS, "13.png")
    if os.path.exists(origen):
        Image.open(origen).crop((330, 135, 1660, 785)).save(os.path.join(IMG, "circuito_wokwi.png"))
    origen = os.path.join(CAPTURAS, "22.png")
    if os.path.exists(origen):
        Image.open(origen).crop((330, 375, 1500, 1045)).save(os.path.join(IMG, "i1_conflicto.png"))
    informe = os.path.join(AQUI, "..", "informe", "img", "arranque_d4.png")
    shutil.copy(informe, os.path.join(IMG, "arranque_d4.png"))


# 2) Diagrama de bloques: tareas, cola, mutex e interrupción
def bloques():
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    caja(ax, 0.1, 4.6, 1.8, 0.8, "Potenciómetro\n(GPIO34, ADC1)", "#FFF3E0", "#E65100")
    caja(ax, 0.1, 3.0, 1.8, 0.8, "NTC\n(GPIO35, ADC1)", "#FFF3E0", "#E65100")
    caja(ax, 0.1, 0.6, 1.8, 0.8, "Pulsador\n(GPIO27)", "#FFF3E0", "#E65100")
    caja(ax, 2.6, 4.6, 1.9, 0.8, "T_corriente\nprio 3 · 100 ms")
    caja(ax, 2.6, 3.0, 1.9, 0.8, "T_temperatura\nprio 2 · 1000 ms")
    caja(ax, 2.6, 0.6, 1.9, 0.8, "ISR del pulsador\n(interrupción)", "#FCE4EC", ROJO)
    caja(ax, 5.2, 3.75, 1.5, 0.9, "Cola\n10 lecturas", "#E8F5E9", VERDE, bold=True)
    caja(ax, 7.4, 3.75, 1.9, 0.9, "T_panel\nprio 1 · 1000 ms")
    caja(ax, 5.2, 0.6, 1.9, 0.8, "T_alarma · prio 4\n(apaga el LED)", "#FCE4EC", ROJO)
    caja(ax, 7.4, 2.1, 1.9, 0.8, "Mutex de consola", "#E8F5E9", VERDE, bold=True)
    caja(ax, 7.4, 5.0, 1.9, 0.7, "Consola (UART)\npanel cada 1 s", "#EEEEEE", GRIS)
    caja(ax, 5.2, 5.15, 1.6, 0.55, "LED (GPIO26)", "#FFEBEE", ROJO, size=8)
    caja(ax, 5.2, 2.2, 1.6, 0.6, "Relé (GPIO25)", "#FFEBEE", ROJO, size=8)
    flecha(ax, 1.9, 5.0, 2.6, 5.0, "lee")
    flecha(ax, 1.9, 3.4, 2.6, 3.4, "lee")
    flecha(ax, 1.9, 1.0, 2.6, 1.0, "flanco")
    flecha(ax, 4.5, 4.8, 5.4, 4.65, "envía", dy=-0.32)
    flecha(ax, 4.5, 3.4, 5.2, 3.95, "envía", dy=-0.35)
    flecha(ax, 6.7, 4.2, 7.4, 4.2, "vacía")
    flecha(ax, 8.35, 4.65, 8.35, 5.0)
    flecha(ax, 4.5, 1.0, 5.2, 1.0, "notifica")
    flecha(ax, 4.5, 5.25, 5.2, 5.42, "enciende", color=ROJO, size=7, dy=0.05)
    flecha(ax, 4.5, 3.15, 5.2, 2.6, "", color=ROJO)
    ax.text(4.6, 2.55, "enciende/\napaga", color=ROJO, fontsize=7, ha="center", va="top")
    flecha(ax, 8.35, 3.75, 8.35, 2.9, "toma", size=7, dy=0.0)
    flecha(ax, 7.1, 1.0, 7.9, 2.1, "toma", size=7, dy=0.0)
    ax.set_title("Nodo de monitoreo del tablero: quién hace qué", fontsize=12, color=AZUL, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "bloques.png"), dpi=170); plt.close(fig)


# 3) vTaskDelay frente a vTaskDelayUntil
def retardos():
    fig, axs = plt.subplots(2, 1, figsize=(9.5, 3.8), sharex=True)
    trabajo = 30  # ms de trabajo exagerado para que se vea la deriva
    for ax, titulo, deriva in ((axs[0], "vTaskDelay(100 ms): el periodo real es 100 + trabajo → se corre", True),
                               (axs[1], "vTaskDelayUntil(100 ms): despierta en 0, 100, 200… sin acumular", False)):
        t = 0.0
        for k in range(6):
            inicio = t if deriva else 100 * k
            ax.add_patch(plt.Rectangle((inicio, 0.2), trabajo, 0.6, fc=AZUL, ec="none"))
            ax.text(inicio + trabajo / 2, 0.5, "T", color="white", ha="center", va="center", fontsize=8)
            t = inicio + trabajo + 100
        for k in range(7):
            ax.axvline(100 * k, color=VERDE, lw=0.8, ls="--")
        ax.set_ylim(0, 1); ax.set_yticks([]); ax.set_title(titulo, fontsize=9.5, loc="left")
    axs[1].set_xlabel("tiempo (ms) — líneas verdes: instantes ideales cada 100 ms")
    axs[1].set_xlim(-10, 720)
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "retardos.png"), dpi=170); plt.close(fig)


# 4) Planificación con prioridades (expropiación)
def planificacion():
    fig, ax = plt.subplots(figsize=(9.5, 2.9))
    filas = {"T_alarma (4)": 3, "T_corriente (3)": 2, "T_panel (1)": 1, "inactiva (0)": 0}
    tramos = [("T_panel (1)", 0, 6, AZUL), ("T_corriente (3)", 6, 7, "#E65100"), ("T_panel (1)", 7, 9, AZUL),
              ("T_alarma (4)", 9, 9.6, ROJO), ("T_panel (1)", 9.6, 17, AZUL), ("inactiva (0)", 17, 26, "#BDBDBD"),
              ("T_corriente (3)", 26, 27, "#E65100"), ("inactiva (0)", 27, 30, "#BDBDBD")]
    for nombre, a, b, c in tramos:
        ax.add_patch(plt.Rectangle((a, filas[nombre] - 0.35), b - a, 0.7, fc=c, ec="white"))
    ax.annotate("pulsador → ISR → T_alarma\nexpropia a T_panel", xy=(9.3, 3.35), xytext=(12.5, 3.2),
                fontsize=8, arrowprops=dict(arrowstyle="->", color=ROJO), color=ROJO, va="center")
    ax.set_yticks(list(filas.values())); ax.set_yticklabels(list(filas.keys()), fontsize=8.5)
    ax.set_xlim(0, 30); ax.set_ylim(-0.6, 3.8); ax.set_xlabel("tiempo (ms, ilustrativo)")
    ax.set_title("Siempre corre la tarea LISTA de mayor prioridad", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "planificacion.png"), dpi=170); plt.close(fig)


# 5) Las siete capas de verificación
def capas():
    fig, ax = plt.subplots(figsize=(9.5, 2.3))
    ax.set_xlim(0, 10.6); ax.set_ylim(0, 2.2); ax.axis("off")
    nombres = ["1\nCompilación", "2\ncppcheck", "3\nclang-tidy", "4\nMISRA C", "5\nSimulación", "6\nMedición", "7\nRevisión\nmanual"]
    colores = [AZUL_CLARO] * 4 + ["#E8F5E9"] * 2 + ["#FCE4EC"]
    for i, (n, c) in enumerate(zip(nombres, colores)):
        caja(ax, 0.1 + i * 1.5, 0.4, 1.3, 1.1, n, c, AZUL if i < 4 else (VERDE if i < 6 else ROJO), size=8.5)
        if i < 6:
            flecha(ax, 1.4 + i * 1.5, 0.95, 1.6 + i * 1.5, 0.95)
    ax.text(3.0, 1.75, "automáticas (scripts)", ha="center", fontsize=8.5, color=AZUL)
    ax.text(7.6, 1.75, "en Wokwi", ha="center", fontsize=8.5, color=VERDE)
    ax.text(9.75, 1.75, "humana", ha="center", fontsize=8.5, color=ROJO)
    ax.text(5.3, 0.1, "más barata y rápida  ───────────────────────────►  más cara, pero ve más", ha="center", fontsize=8, color=GRIS)
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "capas.png"), dpi=170); plt.close(fig)


# 6) Curva de la NTC (ecuación Beta) y de la corriente
def ntc():
    lecturas = list(range(200, 3901, 20))
    temps = []
    for lec in lecturas:
        x = lec / 4095.0
        inv_t = math.log(x / (1.0 - x)) / 3950.0 + 1.0 / 298.15
        temps.append(1.0 / inv_t - 273.15)
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.3))
    axs[0].plot(range(0, 4096, 32), [c / 4095 * 20 for c in range(0, 4096, 32)], color=AZUL)
    axs[0].axhline(15, color=ROJO, ls="--", lw=1); axs[0].text(100, 15.4, "límite 15 A", color=ROJO, fontsize=8)
    axs[0].set_title("Corriente: recta de 0 a 20 A", fontsize=9.5); axs[0].set_xlabel("lectura del ADC (0–4095)"); axs[0].set_ylabel("A")
    axs[1].plot(lecturas, temps, color="#E65100")
    axs[1].axhline(40, color=ROJO, ls="--", lw=1); axs[1].text(250, 42, "relé sobre 40 °C", color=ROJO, fontsize=8)
    axs[1].set_title("Temperatura: curva de la NTC (ecuación Beta)", fontsize=9.5); axs[1].set_xlabel("lectura del ADC (0–4095)"); axs[1].set_ylabel("°C")
    for a in axs:
        a.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "conversiones.png"), dpi=170); plt.close(fig)


if __name__ == "__main__":
    recortes(); bloques(); retardos(); planificacion(); capas(); ntc()
    print(sorted(os.listdir(IMG)))
