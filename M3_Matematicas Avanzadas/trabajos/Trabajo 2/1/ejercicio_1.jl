# =====================================================================
#  Análisis de región factible — Restricciones lineales
#  a) x1 + 3*x2 <= 6
#  b) 4*x1 + 3*x2 <= 12
#  c) 4*x1 + x2  <= 8
#  d) x1 >= 0, x2 >= 0  (no negatividad)
#
#  Requisitos:
#     julia> ] add JuMP Plots GLPK
# =====================================================================

using JuMP, GLPK, Plots

# ---------------------------------------------------------------------
# 1. Modelo en JuMP (definición formal del conjunto factible)
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)
@variable(modelo, x1 >= 0)
@variable(modelo, x2 >= 0)
@constraint(modelo, restA, x1 + 3*x2 <= 6)
@constraint(modelo, restB, 4*x1 + 3*x2 <= 12)
@constraint(modelo, restC, 4*x1 + x2  <= 8)

println("Modelo:")
println(modelo)

# ---------------------------------------------------------------------
# 2. Gráficas individuales por restricción
# ---------------------------------------------------------------------
gr()  # backend

# --- a) x1 + 3*x2 <= 6  =>  x2 <= (6 - x1)/3
pa = plot(xlabel="x₁", ylabel="x₂", title="a)  x₁ + 3x₂ ≤ 6",
          xlims=(0,7), ylims=(0,3), legend=:topright, framestyle=:origin)
xs = range(0, 6, length=200)
ys = (6 .- xs) ./ 3
plot!(pa, xs, ys, fillrange=0, fillalpha=0.25, color=:steelblue,
      lw=2, label="región factible (a)")

# --- b) 4*x1 + 3*x2 <= 12  =>  x2 <= (12 - 4*x1)/3
pb = plot(xlabel="x₁", ylabel="x₂", title="b)  4x₁ + 3x₂ ≤ 12",
          xlims=(0,4), ylims=(0,5), legend=:topright, framestyle=:origin)
xs = range(0, 3, length=200)
ys = (12 .- 4 .* xs) ./ 3
plot!(pb, xs, ys, fillrange=0, fillalpha=0.25, color=:tomato,
      lw=2, label="región factible (b)")

# --- c) 4*x1 + x2 <= 8  =>  x2 <= 8 - 4*x1
pc = plot(xlabel="x₁", ylabel="x₂", title="c)  4x₁ + x₂ ≤ 8",
          xlims=(0,3), ylims=(0,9), legend=:topright, framestyle=:origin)
xs = range(0, 2, length=200)
ys = 8 .- 4 .* xs
plot!(pc, xs, ys, fillrange=0, fillalpha=0.25, color=:seagreen,
      lw=2, label="región factible (c)")

savefig(pa, "../graficos/restriccion_a.png")
savefig(pb, "../graficos/restriccion_b.png")
savefig(pc, "../graficos/restriccion_c.png")

# ---------------------------------------------------------------------
# 3. Gráfica combinada — región factible global
# ---------------------------------------------------------------------
# Vértices del polígono factible (calculados analíticamente):
#   (0, 0)  -> origen
#   (2, 0)  -> intersección de (c) con eje x1
#   (18/11, 16/11) ≈ (1.636, 1.455)  -> intersección de (a) y (c)
#   (0, 2)  -> intersección de (a) con eje x2
vx = [0.0, 2.0, 18/11, 0.0]
vy = [0.0, 0.0, 16/11, 2.0]

p = plot(xlabel="x₁", ylabel="x₂",
         title="Región factible — restricciones combinadas",
         xlims=(0,4), ylims=(0,5),
         legend=:topright, framestyle=:origin,
         size=(800, 600))

# Polígono factible (sombreado)
plot!(p, Shape(vx, vy), fillalpha=0.30, lw=0,
      color=:purple, label="región factible")

# Líneas de las tres restricciones
xs = range(0, 4, length=200)
plot!(p, xs, (6 .- xs) ./ 3,         lw=2, color=:steelblue, label="a) x₁ + 3x₂ = 6")
plot!(p, xs, (12 .- 4 .* xs) ./ 3,   lw=2, color=:tomato,    label="b) 4x₁ + 3x₂ = 12")
plot!(p, xs, 8 .- 4 .* xs,           lw=2, color=:seagreen,  label="c) 4x₁ + x₂ = 8")

# Vértices
scatter!(p, vx, vy, ms=6, color=:black, label="vértices")
for (i, (a, b)) in enumerate(zip(vx, vy))
    annotate!(p, a + 0.12, b + 0.12, text("($(round(a,digits=3)), $(round(b,digits=3)))", 9))
end

savefig(p, "../graficos/region_factible.png")

# ---------------------------------------------------------------------
# 4. Análisis y conclusión
# ---------------------------------------------------------------------
println("\n========== ANÁLISIS ==========")
println("Vértices de la región factible:")
for (a, b) in zip(vx, vy)
    println("   (x₁=$(round(a,digits=4)), x₂=$(round(b,digits=4)))")
end

# Verificamos si la restricción (b) está activa en algún vértice:
println("\nValor del lado izquierdo de cada restricción en cada vértice:")
println("   vértice         |   a)≤6   |   b)≤12  |   c)≤8")
for (a, b) in zip(vx, vy)
    va = a + 3*b
    vb = 4*a + 3*b
    vc = 4*a + b
    println("   ($(rpad(round(a,digits=3),5)), $(rpad(round(b,digits=3),5))) | ",
            "$(rpad(round(va,digits=3),7)) | $(rpad(round(vb,digits=3),7)) | $(rpad(round(vc,digits=3),7))")
end

println("""

CONCLUSIÓN:
La región factible es un cuadrilátero con vértices
   (0, 0), (2, 0), (18/11, 16/11) ≈ (1.636, 1.455) y (0, 2).

La restricción (b) 4x₁ + 3x₂ ≤ 12 es REDUNDANTE: en ningún punto
de la región factible se activa (siempre 4x₁ + 3x₂ < 12). Esto se
debe a que las restricciones (a) y (c) son más estrictas y juntas
ya imponen 4x₁ + 3x₂ ≤ 120/11 ≈ 10.91 en el vértice (18/11, 16/11),
muy por debajo de 12.

Conclusión práctica: si este problema fuera parte de un programa
lineal, la restricción (b) podría eliminarse del modelo sin
cambiar la solución óptima. Esto reduce el tamaño del modelo y
acelera la resolución.
""")