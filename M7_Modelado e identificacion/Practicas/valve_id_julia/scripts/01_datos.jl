# =============================================================================
#  Inciso 1 — Lectura del archivo y reconocimiento de las columnas
# =============================================================================
#  Columna 1: voltaje de control [V]      (entrada  u)
#  Columna 2: flujo de salida  [l/min]    (salida   q)   ← incisos 2, 3 y 4
#  Columna 3: posición de válvula [rad]   (salida   x)   ← inciso 5
#  Tiempo de muestreo Ts = 1 s
# =============================================================================

using Pkg
Pkg.activate(joinpath(@__DIR__, ".."))

using ValveID, Plots, Printf, Statistics
gr()
mkpath(joinpath(@__DIR__, "..", "figs"))

RUTA = joinpath(@__DIR__, "..", "data", "valveProp.xlsx")
Ts   = 1.0

datos = cargar_datos(RUTA; Ts = Ts)
t, u, q, x = datos.t, datos.u, datos.q, datos.x

println("\n=== Archivo leído ===")
println("Ruta        : ", RUTA)
println("Columnas    : ", datos.encabezados)
@printf("Muestras    : %d   (t = 0 … %.0f s, Ts = %.1f s)\n", length(t), t[end], Ts)
@printf("Voltaje u   : min %.2f V, max %.2f V, niveles %s\n",
        minimum(u), maximum(u), string(sort(unique(u))))
@printf("Flujo q     : min %.3f, max %.3f l/min\n", minimum(q), maximum(q))
@printf("Posición x  : min %.3f, max %.3f rad\n", minimum(x), maximum(x))

# --- Escalones presentes en el registro --------------------------------------
idx = indices_escalon(u)
println("\n=== Escalones detectados (índice base 1) ===")
println("  #   k     t [s]    u_antes → u_después   duración")
for (i, k) in enumerate(idx)
    _, kf = segmento_escalon(u, k)
    @printf("  %-3d %-5d %-8.0f %.0f V → %.0f V           %d s\n",
            i, k, t[k-1], u[k-1], u[k], kf - k + 1)
end
println("""
  Sugerencia: el escalón #3 (k = 132, 2 V → 6 V) es el mejor para identificar:
  se aplica en t = 130 s (la primera muestra a 6 V es t = 131 s) y viene
  precedido de un tramo estacionario largo y limpio.""")

# --- Gráfica de la serie completa --------------------------------------------
p1 = plot(t, q, lw = 1, c = :steelblue, label = "",
          ylabel = "Flujo [l/min]", title = "Flujo de salida")
p2 = plot(t, x, lw = 1.5, c = :seagreen, label = "",
          ylabel = "Posición [rad]", title = "Posición de la válvula")
p3 = plot(t, u, lw = 1.5, c = :indianred, label = "", seriestype = :steppost,
          ylabel = "Voltaje [V]", xlabel = "Tiempo [s]", title = "Voltaje de control")

fig = plot(p1, p2, p3, layout = (3, 1), size = (1000, 750), grid = true,
           legend = false, left_margin = 5Plots.mm)
savefig(fig, joinpath(@__DIR__, "..", "figs", "01_series_completas.png"))
display(fig)
println("\n→ figura guardada en figs/01_series_completas.png")
