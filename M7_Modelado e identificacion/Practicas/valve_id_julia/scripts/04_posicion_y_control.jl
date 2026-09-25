# =============================================================================
#  Inciso 5 — Servomecanismo: modelo de la POSICIÓN DE LA VÁLVULA y diseño
#             de un esquema de control en lazo cerrado.
#
#  Se repiten los pasos 1, 3 y 4 usando la posición (rad) como respuesta,
#  y con el modelo identificado se sintoniza un PID.
#
#  Esquema de control:
#
#      x_ref ──►(+)──► [ PID ]──► u [V] ──►[ Saturación 0–10 V ]──►[ Válvula ]──┬──► x [rad]
#                ▲ −                                                            │
#                └────────────────── sensor de posición ───────────────────────┘
# =============================================================================

using Pkg
Pkg.activate(joinpath(@__DIR__, ".."))

using ValveID, Plots, Printf, Statistics
gr()
mkpath(joinpath(@__DIR__, "..", "figs"))

RUTA = joinpath(@__DIR__, "..", "data", "valveProp.xlsx")
Ts   = 1.0

datos = cargar_datos(RUTA; Ts = Ts)
t, u, x = datos.t, datos.u, datos.x

# =============================================================================
#  (1) y (3)  Identificación gráfica de la posición
# =============================================================================
N_ESCALON = 3
VENTANA   = 5      # la posición es una señal limpia: ventana pequeña

k_esc = indices_escalon(u)[N_ESCALON]
info  = analizar_escalon(t, u, x, k_esc; ventana = VENTANA)
mods  = modelos_fopdt(info; senal = "posición")
lista = (mods.Miller, mods.Analitico, mods.ZN)

println("\n=== Análisis gráfico del escalón (posición de la válvula) ===")
@printf("Escalón en t = %.0f s   (u: %.0f V → %.0f V)\n", info.t_esc, info.u0, info.u1)
@printf("x₀ = %.4f rad,  x∞ = %.4f rad,  K = %.4f rad/V\n", info.y0, info.yinf, info.K)
@printf("t(28.3%%) = %.2f s,  t(63.2%%) = %.2f s,  pendiente máx = %.4f rad/s\n",
        info.t283, info.t632, info.pendiente)

println("\n=== Modelos FOPDT de la posición ===")
for m in lista
    println("  ", m);  println("      ", tf_continua(m))
end

# =============================================================================
#  (4)  Validación gráfica con la serie completa
# =============================================================================
println("\n=== Validación sobre la serie completa (posición) ===")
tabla_metricas(lista, x, u; Ts = Ts)

p1 = plot(t, x, lw = 1.5, c = :gray55, label = "Real",
          ylabel = "Posición [rad]", title = "Validación del modelo — posición de la válvula")
for (m, col) in zip(lista, (:blue, :green, :red))
    plot!(p1, t, simular(m, u; Ts = Ts), lw = 2, c = col, label = m.metodo)
end
p2 = plot(t, u, seriestype = :steppost, lw = 2, c = :indianred, label = "",
          ylabel = "Voltaje [V]", xlabel = "Tiempo [s]")
fig = plot(p1, p2, layout = grid(2, 1, heights = [0.7, 0.3]), size = (1100, 700),
           legend = :bottomright, grid = true, left_margin = 5Plots.mm)
savefig(fig, joinpath(@__DIR__, "..", "figs", "04_validacion_posicion.png"))
display(fig)

# =============================================================================
#  (5)  Diseño del control en lazo cerrado
# =============================================================================
# Se usa el modelo con mejor FIT como modelo de diseño.
fits   = [metricas(x, simular(m, u; Ts = Ts)).fit for m in lista]
modelo = lista[argmax(fits)]
@printf("\nModelo de diseño: %s  (FIT = %.2f %%)\n", modelo.metodo, maximum(fits))
println("  ", tf_continua(modelo))

reglas = (:IMC_PID, :IMC_PI, :ZN_PID, :ZN_PI, :CC_PID)
ctrls  = [sintonizar(modelo, r) for r in reglas]

println("\n=== Sintonización del controlador ===")
for c in ctrls
    println("  ", c)
end

# --- Perfil de referencia de posición ----------------------------------------
n  = 360
tc = collect(0:Ts:Ts*(n-1))
ref = fill(modelo.y0, n)
ref[11:120]  .= 4.0      # rad
ref[121:230] .= 5.5
ref[231:end] .= 2.5

# --- Simulación de cada sintonía ---------------------------------------------
UMIN, UMAX = 0.0, 10.0     # límites físicos del actuador [V]

println("\n=== Desempeño en lazo cerrado (escalón de $(round(modelo.y0,digits=2)) → 4.0 rad) ===")
println("┌──────────────────────┬─────────┬─────────┬─────────┬──────────┬──────────┬─────────┐")
println("│ Sintonía             │   Kc    │ Ti [s]  │ Td [s]  │  OS [%]  │ ts2% [s] │   IAE   │")
println("├──────────────────────┼─────────┼─────────┼─────────┼──────────┼──────────┼─────────┤")

resultados = []
for c in ctrls
    sim = simular_lazo_cerrado(modelo, c, ref; Ts = Ts, umin = UMIN, umax = UMAX)
    tramo = 11:120
    ind = indices_desempeno(tc[tramo], sim.y[tramo], 4.0)
    push!(resultados, (c = c, sim = sim, ind = ind))
    @printf("│ %-20s │ %7.3f │ %7.2f │ %7.2f │ %8.1f │ %8.0f │ %7.1f │\n",
            c.regla, c.Kc, c.Ti, c.Td, ind.sobreimpulso, ind.t_estab, ind.IAE)
end
println("└──────────────────────┴─────────┴─────────┴─────────┴──────────┴──────────┴─────────┘")

# --- Gráfica comparativa del lazo cerrado ------------------------------------
pa = plot(tc, ref, lw = 2, c = :black, ls = :dash, label = "Referencia",
          ylabel = "Posición [rad]", title = "Control en lazo cerrado de la posición")
pb = plot(ylabel = "Voltaje [V]", xlabel = "Tiempo [s]", title = "Señal de control")
hline!(pb, [UMIN, UMAX], c = :gray70, ls = :dot, label = "límites del actuador")

for (r, col) in zip(resultados, (:blue, :green, :red, :orange, :purple))
    plot!(pa, tc, r.sim.y, lw = 2, c = col, label = r.c.regla)
    plot!(pb, tc, r.sim.u, lw = 1.5, c = col, label = "")
end

fig2 = plot(pa, pb, layout = grid(2, 1, heights = [0.62, 0.38]), size = (1100, 750),
            legend = :bottomright, grid = true, left_margin = 5Plots.mm)
savefig(fig2, joinpath(@__DIR__, "..", "figs", "05_lazo_cerrado.png"))
display(fig2)

# --- Sintonía recomendada, con detalle ---------------------------------------
mejor = resultados[argmin([r.ind.IAE for r in resultados])]
println("\n=== Sintonía recomendada: $(mejor.c.regla) ===")
println("  ", mejor.c)
@printf("  Sobreimpulso %.1f %%,  ts(2%%) = %.0f s,  error final = %.4f rad\n",
        mejor.ind.sobreimpulso, mejor.ind.t_estab, mejor.ind.ess)
println("""
  Ley de control discreta implementada (PID ISA con filtro derivativo N = 10,
  derivada sobre la medida y anti-windup por back-calculation):

      e[k]  = x_ref[k] − x[k]
      D[k]  = (Tf·D[k−1] − Kc·Td·(x[k] − x[k−1])) / (Tf + Ts),   Tf = Td/N
      v[k]  = u₀ + Kc·e[k] + I[k−1] + D[k]          (salida sin saturar)
      u[k]  = sat( v[k], 0 V, 10 V )
      I[k]  = I[k−1] + Kc·Ts/Ti·e[k] + (Ts/Tt)·(u[k] − v[k])   ← anti-windup
""")

pd = plot(tc, ref, lw = 2, c = :black, ls = :dash, label = "Referencia",
          ylabel = "Posición [rad]", title = "Respuesta con $(mejor.c.regla)")
plot!(pd, tc, mejor.sim.y, lw = 2.5, c = :steelblue, label = "Posición controlada")
pe = plot(tc, mejor.sim.u, lw = 2, c = :indianred, label = "u(t)",
          ylabel = "Voltaje [V]", xlabel = "Tiempo [s]")
hline!(pe, [UMIN, UMAX], c = :gray70, ls = :dot, label = "")
fig3 = plot(pd, pe, layout = grid(2, 1, heights = [0.65, 0.35]), size = (1000, 700),
            legend = :bottomright, grid = true, left_margin = 5Plots.mm)
savefig(fig3, joinpath(@__DIR__, "..", "figs", "06_lazo_cerrado_mejor.png"))
display(fig3)

println("\n→ figuras guardadas en figs/04_validacion_posicion.png, figs/05_lazo_cerrado.png y figs/06_lazo_cerrado_mejor.png")
println("""
Nota física importante:
  La posición sube con pendiente casi constante (≈ 0.18 rad/s) sin importar el
  tamaño del escalón (2→6 V y 4→6 V tardan lo mismo por rad recorrido). Eso es
  una limitación de velocidad (slew rate) del servomecanismo, no una dinámica
  lineal de primer orden. El FOPDT es una aproximación válida para diseñar el
  controlador, pero conviene mencionarlo en el informe y no exigirle al lazo
  cerrado una velocidad mayor a la que el actuador puede dar.
""")
