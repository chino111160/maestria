# Representacion de un proceso: etapas, secuencia, tiempos de ciclo, setup (SMED) y tasa de salida
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

etapas = [("Lavado", 1.2), ("Llenado", 1.8), ("Tapado", 1.5), ("Etiquetado", 2.4), ("Empaque", 1.4)]
print("Secuencia:", " -> ".join(n for n, _ in etapas))
print(f"Suma de tiempos de proceso (tiempo de flujo sin esperas): {sum(t for _, t in etapas):.1f} min/unidad")

ciclo_linea = max(t for _, t in etapas)          # una unidad sale cada 'ciclo' (la etapa mas lenta manda)
print(f"Tiempo de ciclo de la linea = etapa mas lenta = {ciclo_linea} min  -> {60/ciclo_linea:.1f} u/h")

demanda, tiempo_disp = 200, 480
takt = tiempo_disp / demanda
print(f"Takt time = {tiempo_disp}/{demanda} = {takt:.2f} min  -> {'CUMPLE' if ciclo_linea <= takt else 'NO CUMPLE'} la demanda")

# SMED: setup en Etiquetado = 8 min cada cambio de formato, lotes de 50 unidades
for setup in (8, 4):
    t_lote = 50 * ciclo_linea + setup
    print(f"Setup {setup} min: tiempo efectivo/unidad = {t_lote/50:.3f} min, tasa = {50/t_lote*60:.2f} u/h")

# Disponibilidad de maquina y tasa de salida
mtbf, mttr = 360, 25
A = mtbf / (mtbf + mttr)
print(f"Disponibilidad Etiquetado = {mtbf}/({mtbf}+{mttr}) = {A:.3f} -> tasa de salida real = {60/ciclo_linea*A:.2f} u/h")

fig, ax = plt.subplots(figsize=(9, 1.8))
for i, (n, t) in enumerate(etapas):
    ax.add_patch(plt.Rectangle((i * 1.8, 0), 1.4, 1, fc="#4c78a8" if t < ciclo_linea else "#e45756", ec="k"))
    ax.text(i * 1.8 + 0.7, 0.62, n, ha="center", color="w", fontsize=9, weight="bold")
    ax.text(i * 1.8 + 0.7, 0.25, f"{t} min", ha="center", color="w", fontsize=9)
    if i < len(etapas) - 1:
        ax.annotate("", xy=((i + 1) * 1.8, .5), xytext=(i * 1.8 + 1.4, .5), arrowprops=dict(arrowstyle="->"))
ax.set_xlim(-.1, 9.2); ax.set_ylim(-.1, 1.1); ax.axis("off")
plt.savefig("figs/m1_flujo.png", dpi=130, bbox_inches="tight")
