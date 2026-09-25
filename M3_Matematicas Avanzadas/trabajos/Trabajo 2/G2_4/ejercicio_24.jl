# =====================================================================
#  PROGRAMA DE COMPRA — Demanda en 4 trimestres con almacenamiento
#
#  Datos:
#     Demanda (unidades):     d = [300, 400, 450, 250]
#     Precio por unidad:      p = [20, 22, 24, 26]     (incrementa $2/trim)
#     Máx compra por trim:    400 unidades
#     Costo almacenamiento:   \$3.50 por unidad por trimestre
#     Máx inventario fin trim: 100 unidades
#     Inventario inicial:     0  (final también, se elige así por costo)
#
#  Variables:
#     x_t = unidades compradas en el trimestre t  (t=1,…,4)
#     i_t = inventario al final del trimestre t   (t=1,…,4)
#
#  Modelo:
#     Min  Z = 20x1 + 22x2 + 24x3 + 26x4 + 3.5·(i1 + i2 + i3 + i4)
#
#     s.a.   x1 - i1                = 300       (balance trim 1)
#            i1 + x2 - i2           = 400       (balance trim 2)
#            i2 + x3 - i3           = 450       (balance trim 3)
#            i3 + x4 - i4           = 250       (balance trim 4)
#            x_t ≤ 400              ∀ t
#            i_t ≤ 100              t = 1, 2, 3, 4
#            x_t, i_t ≥ 0
#
#  Requisitos:  julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

# ---------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------
T = 4                           # trimestres
d = [300, 400, 450, 250]        # demanda
p = [20.0, 22.0, 24.0, 26.0]    # precio por unidad
cap_compra = 400
cap_inv    = 100
costo_inv  = 3.50

# ---------------------------------------------------------------------
# 1) Modelo en JuMP/GLPK
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)

@variable(modelo, 0 <= x[t in 1:T] <= cap_compra)
@variable(modelo, 0 <= i[t in 1:T] <= cap_inv)

# Balance de inventario
# i_t = i_{t-1} + x_t - d_t, con i_0 = 0
@constraint(modelo, BAL1, x[1] - i[1] == d[1])
@constraint(modelo, BAL2, i[1] + x[2] - i[2] == d[2])
@constraint(modelo, BAL3, i[2] + x[3] - i[3] == d[3])
@constraint(modelo, BAL4, i[3] + x[4] - i[4] == d[4])

# Objetivo
@objective(modelo, Min,
    sum(p[t]*x[t] for t in 1:T) +
    costo_inv * sum(i[t] for t in 1:T)
)

optimize!(modelo)

# ---------------------------------------------------------------------
# 2) Reportar solución
# ---------------------------------------------------------------------
println("="^60)
println(" 1) SOLUCIÓN ÓPTIMA")
println("="^60)
println("Status: ", termination_status(modelo))
println("Costo mínimo Z* = \$$(round(objective_value(modelo), digits=2))\n")

println("Trim │  Demanda │  Precio │  Compra x_t │  Inv. fin i_t")
println("─────┼──────────┼─────────┼─────────────┼──────────────")
for t in 1:T
    println("  $t  │   $(rpad(d[t],6)) │  \$$(rpad(p[t],4)) │   $(rpad(round(value(x[t]), digits=2), 9)) │   $(round(value(i[t]), digits=2))")
end

# Desglose de costo
costo_compra = sum(p[t]*value(x[t]) for t in 1:T)
costo_alm    = costo_inv * sum(value(i[t]) for t in 1:T)
println("\nDesglose:")
println("  Costo de compras:       \$$(round(costo_compra, digits=2))")
println("  Costo de almacenamiento: \$$(round(costo_alm,    digits=2))")
println("  TOTAL:                  \$$(round(costo_compra + costo_alm, digits=2))")

# ---------------------------------------------------------------------
# 3) Holguras de las restricciones de capacidad
# ---------------------------------------------------------------------
println("\n", "="^60)
println(" 2) HOLGURAS (RESTRICCIONES ACTIVAS)")
println("="^60)
println("Trim │ Compra usada / 400 │ Inv. usado / 100")
println("─────┼─────────────────────┼──────────────────")
for t in 1:T
    println("  $t  │     $(rpad(round(value(x[t]), digits=2),6)) / 400     │   $(rpad(round(value(i[t]), digits=2),6)) / 100")
end

# ---------------------------------------------------------------------
# 4) GRÁFICAS
# ---------------------------------------------------------------------

# Gráfica 1: Compras vs demanda
p1 = bar(1:T, [value(x[t]) for t in 1:T],
         bar_width=0.45, color=:steelblue, label="Compra x_t",
         xlabel="Trimestre", ylabel="Unidades",
         title="Compras vs Demanda por trimestre",
         xticks=1:T, legend=:topleft, size=(900, 500))
bar!(p1, (1:T) .+ 0.45, d, bar_width=0.45, color=:tomato, label="Demanda d_t")
hline!(p1, [cap_compra], lw=2, ls=:dash, color=:red, label="Máx compra (400)")
for t in 1:T
    annotate!(p1, t, value(x[t]) + 10,
              text(string(round(Int, value(x[t]))), 9))
    annotate!(p1, t + 0.45, d[t] + 10, text(string(d[t]), 9))
end
savefig(p1, joinpath(carpeta, "inv_compras.png"))

# Gráfica 2: Evolución del inventario
inv_serie = [0.0; [value(i[t]) for t in 1:T]]   # inventario al fin de t=0,1,...,4
p2 = plot(0:T, inv_serie, lw=2.5, marker=:circle, ms=8,
          color=:seagreen, xlabel="Fin de trimestre",
          ylabel="Inventario (unidades)",
          title="Evolución del inventario",
          xticks=0:T, legend=:topright, label="Inventario i_t",
          size=(900, 500))
hline!(p2, [cap_inv], lw=2, ls=:dash, color=:red, label="Máx inventario (100)")
for t in 0:T
    annotate!(p2, t, inv_serie[t+1] + 5,
              text(string(round(Int, inv_serie[t+1])), 9))
end
savefig(p2, joinpath(carpeta, "inv_inventario.png"))

# Gráfica 3: Desglose de costos por trimestre
costos_compra_t  = [p[t]*value(x[t]) for t in 1:T]
costos_alm_t     = [costo_inv*value(i[t]) for t in 1:T]
p3 = bar(1:T, costos_compra_t, bar_width=0.55, color=:steelblue,
         label="Costo de compra", xlabel="Trimestre",
         ylabel="Costo (\$)", title="Costo total por trimestre",
         xticks=1:T, legend=:topright, size=(900, 500))
bar!(p3, 1:T, costos_alm_t, bar_width=0.55, color=:tomato,
     bottom=costos_compra_t, label="Costo almacenamiento")
for t in 1:T
    total = costos_compra_t[t] + costos_alm_t[t]
    annotate!(p3, t, total + 200, text("\$$(round(Int, total))", 9))
end
savefig(p3, joinpath(carpeta, "inv_costos.png"))

println("\n", "="^60)
println(" GRÁFICAS guardadas en '$(abspath(carpeta))'")
println("="^60)
println("   inv_compras.png      ← compras vs demanda")
println("   inv_inventario.png   ← evolución del inventario")
println("   inv_costos.png       ← costo total por trimestre")

println("""

========== INTERPRETACIÓN ==========
• El precio sube \$2/trim pero almacenar cuesta \$3.50/trim, así que
  GUARDAR para evitar precio futuro NO es rentable (ahorra \$2, gasta \$3.50).
• Sin embargo, en el trimestre 3 la demanda (450) supera la capacidad
  de compra (400), así que es OBLIGATORIO almacenar al menos 50 unidades
  previamente.
• La estrategia óptima: comprar 350 en Q1 (300 para demanda + 50 extra),
  almacenarlos hasta Q3, donde se suman a las 400 que se compran ese
  trimestre para servir la demanda de 450. En Q2 y Q4 se compra
  exactamente lo necesario.
• Restricciones activas: compra=400 en Q2 y Q3, balance siempre,
  inventario nunca llega al máximo de 100.
""")