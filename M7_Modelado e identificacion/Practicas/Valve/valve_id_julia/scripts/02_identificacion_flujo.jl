# =============================================================================
#  Incisos 2 y 3 — Identificación gráfica del modelo FOPDT del FLUJO DE SALIDA
#  Entrada  : voltaje de control  u [V]
#  Respuesta: flujo de salida     q [l/min]
#  Métodos  : Miller, Analítico (dos puntos) y Ziegler–Nichols (tangente)
# =============================================================================

using Pkg
Pkg.activate(joinpath(@__DIR__, ".."))

using ValveID, Plots, Printf, Statistics
gr()
mkpath(joinpath(@__DIR__, "..", "figs"))

RUTA = joinpath(@__DIR__, "..", "data", "valveProp.xlsx")
Ts   = 1.0

datos = cargar_datos(RUTA; Ts = Ts)
t, u, q = datos.t, datos.u, datos.q

# --- Escalón usado para identificar ------------------------------------------
# Escalón #3: k = 132, 2 V → 6 V, aplicado en t = 130 s, precedido de un tramo estable.
# Cambia N_ESCALON para probar con otro escalón del registro.
N_ESCALON = 3
VENTANA   = 9      # media móvil para estimar la pendiente (el flujo es ruidoso)

k_esc = indices_escalon(u)[N_ESCALON]
info  = analizar_escalon(t, u, q, k_esc; ventana = VENTANA, n_pre = 20, frac_ss = 0.25)
mods  = modelos_fopdt(info; senal = "flujo")

println("\n=== Análisis gráfico del escalón (flujo de salida) ===")
@printf("Escalón aplicado en t = %.0f s   (u: %.0f V → %.0f V,  Δu = %.0f V)\n",
        info.t_esc, info.u0, info.u1, info.du)
@printf("Valor inicial   y0   = %.4f l/min\n", info.y0)
@printf("Valor final     y∞   = %.4f l/min   (Δy = %.4f)\n", info.yinf, info.dy)
@printf("Ganancia        K    = Δy/Δu = %.4f (l/min)/V\n", info.K)
@printf("Punto de inflexión   t = %.1f s,  pendiente máx = %.4f (l/min)/s\n",
        info.t_infl - info.t_esc, info.pendiente)
@printf("Tangente corta y0 en t = %.2f s   y  y∞ en t = %.2f s (relativos al escalón)\n",
        info.t_corte_y0 - info.t_esc, info.t_corte_yinf - info.t_esc)
@printf("t(28.3%%) = %.2f s      t(63.2%%) = %.2f s\n", info.t283, info.t632)

println("\n=== Modelos FOPDT obtenidos ===")
for m in (mods.Miller, mods.Analitico, mods.ZN)
    println("  ", m)
    println("      ", tf_continua(m))
end

# --- Gráfica de la construcción gráfica --------------------------------------
rango = (info.k_esc - 5):min(info.k_fin, info.k_esc + 60)
tt    = t[rango] .- info.t_esc            # tiempo relativo al escalón
qq    = q[rango]
qs    = media_movil(qq, VENTANA)

pa = plot(tt, qq, lw = 1, c = :gray70, label = "medido",
          ylabel = "Flujo [l/min]", title = "Identificación gráfica — flujo de salida")
plot!(pa, tt, qs, lw = 2, c = :steelblue, label = "suavizado (media móvil $VENTANA)")

hline!(pa, [info.y0],   c = :orange,  lw = 1.5, ls = :solid, label = "y₀ = $(round(info.y0, digits=3))")
hline!(pa, [info.yinf], c = :red,     lw = 1.5, ls = :solid, label = "y∞ = $(round(info.yinf, digits=3))")
hline!(pa, [info.y0 + 0.283 * info.dy], c = :purple, lw = 1.2, ls = :dash, label = "28.3 %")
hline!(pa, [info.y0 + 0.632 * info.dy], c = :green,  lw = 1.2, ls = :dash, label = "63.2 %")

# recta tangente en el punto de inflexión
t_tan = range(info.t_corte_y0 - info.t_esc - 1, info.t_corte_yinf - info.t_esc + 1, length = 50)
y_tan = info.y_infl .+ info.pendiente .* (t_tan .+ info.t_esc .- info.t_infl)
plot!(pa, t_tan, y_tan, c = :black, lw = 2, ls = :dot, label = "tangente")
scatter!(pa, [info.t_infl - info.t_esc], [info.y_infl], c = :black, ms = 5,
         label = "punto de inflexión")
vline!(pa, [info.t283, info.t632], c = :gray50, lw = 1, ls = :dashdot, label = "")
ylims!(pa, info.y0 - 0.25 * abs(info.dy), info.yinf + 0.25 * abs(info.dy))

pb = plot(tt, u[rango], seriestype = :steppost, lw = 2, c = :indianred, label = "",
          ylabel = "Voltaje [V]", xlabel = "Tiempo desde el escalón [s]")

fig = plot(pa, pb, layout = grid(2, 1, heights = [0.72, 0.28]), size = (1000, 700),
           legend = :bottomright, grid = true, left_margin = 5Plots.mm)
savefig(fig, joinpath(@__DIR__, "..", "figs", "02_identificacion_flujo.png"))
display(fig)

# --- Comparación de la respuesta al escalón de los tres modelos ---------------
u_esc = fill(info.u1, length(rango));  u_esc[1:5] .= info.u0
pc = plot(tt, qq, lw = 1, c = :gray70, label = "medido",
          xlabel = "Tiempo desde el escalón [s]", ylabel = "Flujo [l/min]",
          title = "Respuesta al escalón: medida vs. modelos")
for (m, col) in zip((mods.Miller, mods.Analitico, mods.ZN), (:blue, :green, :red))
    yh = simular(m, u_esc; Ts = Ts, y_init = info.y0)
    plot!(pc, tt, yh, lw = 2, c = col, label = m.metodo)
end
savefig(pc, joinpath(@__DIR__, "..", "figs", "02_escalon_modelos_flujo.png"))
display(pc)

println("\n→ figuras guardadas en figs/02_identificacion_flujo.png y figs/02_escalon_modelos_flujo.png")
