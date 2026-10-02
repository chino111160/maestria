# =============================================================================
#  Inciso 4 — Validación gráfica de los modelos del FLUJO con la serie completa
#  Se simula cada FOPDT con el voltaje real medido (los 501 datos) y se
#  compara contra el flujo medido. Se reportan RMSE, MAE, FIT (%) y R².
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

N_ESCALON = 3
VENTANA   = 9

k_esc = indices_escalon(u)[N_ESCALON]
info  = analizar_escalon(t, u, q, k_esc; ventana = VENTANA)
mods  = modelos_fopdt(info; senal = "flujo")
lista = (mods.Miller, mods.Analitico, mods.ZN)

println("\n=== Validación sobre la serie completa (flujo de salida) ===")
tabla_metricas(lista, q, u; Ts = Ts)

println("\nEcuaciones en diferencias (Ts = $(Ts) s):")
for m in lista
    @printf("  %-16s %s\n", m.metodo * ":", tf_discreta(m; Ts = Ts))
end

# --- Gráfica de validación ----------------------------------------------------
p1 = plot(t, q, lw = 1, c = :gray65, label = "Real",
          ylabel = "Flujo [l/min]", title = "Validación del modelo — flujo de salida")
for (m, col) in zip(lista, (:blue, :green, :red))
    plot!(p1, t, simular(m, u; Ts = Ts), lw = 2, c = col, label = m.metodo)
end

p2 = plot(t, u, seriestype = :steppost, lw = 2, c = :indianred, label = "",
          ylabel = "Voltaje [V]", xlabel = "Tiempo [s]", title = "Voltaje de control")

fig = plot(p1, p2, layout = grid(2, 1, heights = [0.7, 0.3]), size = (1100, 700),
           legend = :bottomright, grid = true, left_margin = 5Plots.mm)
savefig(fig, joinpath(@__DIR__, "..", "figs", "03_validacion_flujo.png"))
display(fig)

# --- Residuos del mejor modelo ------------------------------------------------
mejor = argmax([metricas(q, simular(m, u; Ts = Ts)).fit for m in lista])
m_best = lista[mejor]
res = q .- simular(m_best, u; Ts = Ts)
@printf("\nMejor ajuste: %s  (FIT = %.2f %%)\n", m_best.metodo,
        metricas(q, simular(m_best, u; Ts = Ts)).fit)
@printf("Residuo: media = %.4f, desviación estándar = %.4f l/min\n", mean(res), std(res))

pr = plot(t, res, lw = 1, c = :purple, label = "residuo  q − q̂",
          xlabel = "Tiempo [s]", ylabel = "Error [l/min]",
          title = "Error de predicción — $(m_best.metodo)")
hline!(pr, [0.0], c = :black, lw = 1, label = "")
savefig(pr, joinpath(@__DIR__, "..", "figs", "03_residuos_flujo.png"))
display(pr)

println("\n→ figuras guardadas en figs/03_validacion_flujo.png y figs/03_residuos_flujo.png")
println("""
Observaciones esperables:
  · El flujo tiene bastante ruido de medición (σ ≈ 0.04 l/min en estacionario),
    así que un FIT del orden de 55–60 % es un buen resultado para un FOPDT.
  · La válvula es no lineal: la ganancia estática entre 2 V y 3 V es ≈ 0.5,
    mientras que entre 2 V y 6 V es ≈ 0.23. El modelo lineal solo es válido
    alrededor del punto de operación en el que se identificó.
""")
