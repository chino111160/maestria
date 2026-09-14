# =====================================================================
#  REFINERÍA — Mezcla de combustibles para avión F1 y F2
#
#  Cada barril de F1 se hace con  A:B:C:D = 1:1:2:4  (suma = 8 partes)
#       → fracciones por barril:  A=1/8, B=1/8, C=2/8=1/4, D=4/8=1/2
#
#  Cada barril de F2 se hace con  A:B:C:D = 2:2:1:3  (suma = 8 partes)
#       → fracciones por barril:  A=2/8=1/4, B=2/8=1/4, C=1/8, D=3/8
#
#  Variables:
#      x1 = barriles/día de F1 producidos
#      x2 = barriles/día de F2 producidos
#
#  MODELO:
#      Max  Z = (precio - costo)·x1 + (precio - costo)·x2
#
#      Costo/barril de F1 = 120·(1/8) + 90·(1/8) + 100·(2/8) + 150·(4/8)
#                        = 15 + 11.25 + 25 + 75 = \$126.25
#      Costo/barril de F2 = 120·(2/8) + 90·(2/8) + 100·(1/8) + 150·(3/8)
#                        = 30 + 22.5 + 12.5 + 56.25 = \$121.25
#
#      Utilidad/barril de F1 = 200 - 126.25 = \$73.75
#      Utilidad/barril de F2 = 250 - 121.25 = \$128.75
#
#      Max  Z = 73.75·x1 + 128.75·x2
#
#      s.a.  Abasto A:  (1/8)x1 + (1/4)x2 ≤ 1000  ⇔  x1 + 2x2 ≤ 8000
#            Abasto B:  (1/8)x1 + (1/4)x2 ≤ 1200  ⇔  x1 + 2x2 ≤ 9600
#            Abasto C:  (1/4)x1 + (1/8)x2 ≤ 900   ⇔  2x1 + x2 ≤ 7200
#            Abasto D:  (1/2)x1 + (3/8)x2 ≤ 1500  ⇔  4x1 + 3x2 ≤ 12000
#            Demanda:   x1 ≥ 200,  x2 ≥ 400
#
#  Requisitos:  julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

# ---------------------------------------------------------------------
# 1) Modelo en JuMP/GLPK — formulación directa con las fracciones
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)
@variable(modelo, x1 >= 0)   # barriles de F1
@variable(modelo, x2 >= 0)   # barriles de F2

# Restricciones de abasto (en barriles de cada gasolina)
@constraint(modelo, ABASTO_A, (1/8)x1 + (1/4)x2 <= 1000)
@constraint(modelo, ABASTO_B, (1/8)x1 + (1/4)x2 <= 1200)
@constraint(modelo, ABASTO_C, (1/4)x1 + (1/8)x2 <=  900)
@constraint(modelo, ABASTO_D, (1/2)x1 + (3/8)x2 <= 1500)

# Restricciones de demanda mínima
@constraint(modelo, DEMANDA_F1, x1 >= 200)
@constraint(modelo, DEMANDA_F2, x2 >= 400)

# Costo por barril de cada combustible
costoF1 = 120*(1/8) + 90*(1/8) + 100*(2/8) + 150*(4/8)   # = 126.25
costoF2 = 120*(2/8) + 90*(2/8) + 100*(1/8) + 150*(3/8)   # = 121.25
utilF1  = 200 - costoF1                                  # =  73.75
utilF2  = 250 - costoF2                                  # = 128.75

@objective(modelo, Max, utilF1*x1 + utilF2*x2)

optimize!(modelo)

println("="^65)
println(" 1) SOLUCIÓN ÓPTIMA (JuMP / GLPK)")
println("="^65)
println("Status:    ", termination_status(modelo))
println("Costo/bbl F1 = \$$(costoF1)     Utilidad/bbl F1 = \$$(utilF1)")
println("Costo/bbl F2 = \$$(costoF2)     Utilidad/bbl F2 = \$$(utilF2)")
println("\nx1* (F1) = $(round(value(x1), digits=4))  barriles/día")
println("x2* (F2) = $(round(value(x2), digits=4))  barriles/día")
println("Ganancia máxima Z* = \$$(round(objective_value(modelo), digits=2))/día")

# ---------------------------------------------------------------------
# 2) Vértices de la región factible y evaluación
# ---------------------------------------------------------------------
# Restricciones efectivas (B es dominada por A → redundante):
#   x1 + 2x2 ≤ 8000   (A)
#   2x1 + x2 ≤ 7200   (C)
#   4x1 + 3x2 ≤ 12000 (D)
#   x1 ≥ 200, x2 ≥ 400
#
# Al recorrer la frontera obtenemos un triángulo con vértices:
#   (200, 400), (2700, 400), (200, 11200/3)
# (D es la única restricción de abasto activa en el contorno)

vertices = [(200.0,         400.0),
            (2700.0,        400.0),
            (200.0,         11200/3)]

println("\n", "="^65)
println(" 2) VÉRTICES DE LA REGIÓN FACTIBLE")
println("="^65)
println("    x1         x2         Z = 73.75x1 + 128.75x2")
println("  ---------  ---------  ----------------------")
# Evaluate objective at each vertex and pick the maximum safely
z_vals = [utilF1*a + utilF2*b for (a, b) in vertices]
best_idx = findmax(z_vals)[2]
for i in 1:length(vertices)
    a, b = vertices[i]
    z = z_vals[i]
    marca = i == best_idx ? "  ← MÁXIMO" : ""
    println("  $(rpad(round(a,digits=3),9))  $(rpad(round(b,digits=3),9))  ",
      "$(rpad(round(z,digits=2),12))$marca")
end
mejor = (z_vals[best_idx], vertices[best_idx])
println("\n  ⇒ Óptimo:  x1=$(round(mejor[2][1],digits=4)), ",
  "x2=$(round(mejor[2][2],digits=4)),  Z=\$$(round(mejor[1],digits=2))/día")

# ---------------------------------------------------------------------
# 3) Análisis de cuellos de botella (holguras)
# ---------------------------------------------------------------------
xopt, yopt = mejor[2]
usoA = (1/8)*xopt + (1/4)*yopt
usoB = (1/8)*xopt + (1/4)*yopt
usoC = (1/4)*xopt + (1/8)*yopt
usoD = (1/2)*xopt + (3/8)*yopt

println("\n", "="^65)
println(" 3) USO DE GASOLINAS EN EL ÓPTIMO")
println("="^65)
println("Gasolina  | Usada      | Límite     | Holgura     | Estado")
println("----------|------------|------------|-------------|-------------")
for (nom, uso, lim) in [("A", usoA, 1000), ("B", usoB, 1200),
                         ("C", usoC,  900), ("D", usoD, 1500)]
    holg = lim - uso
    estado = abs(holg) < 1e-6 ? "ACTIVA (cuello)" : "no activa"
    println("    $nom     | $(rpad(round(uso, digits=2), 10)) | $(rpad(lim,10)) | ",
            "$(rpad(round(holg, digits=2),11)) | $estado")
end

# ---------------------------------------------------------------------
# 4) Gráfica del problema
# ---------------------------------------------------------------------
xs = range(0, 3500, length=400)

p = plot(xlabel="x₁  (F1, barriles/día)", ylabel="x₂  (F2, barriles/día)",
         title="Refinería — Región factible y solución óptima",
         xlims=(0, 3500), ylims=(0, 4500), legend=:topright,
         framestyle=:origin, size=(950, 750))

# Polígono factible (triángulo)
vx = [v[1] for v in vertices]
vy = [v[2] for v in vertices]
plot!(p, Shape(vx, vy), fillalpha=0.25, lw=0, color=:purple, label="región factible")

# Líneas de restricciones de abasto
plot!(p, xs, (8000 .- xs)./2,            lw=2, color=:steelblue, label="A: x₁+2x₂=8000")
plot!(p, xs, (9600 .- xs)./2,            lw=1.5, ls=:dot, color=:steelblue,
      label="B: x₁+2x₂=9600 (redundante)")
plot!(p, xs, 7200 .- 2 .*xs,             lw=2, color=:seagreen,  label="C: 2x₁+x₂=7200")
plot!(p, xs, (12000 .- 4 .*xs)./3,       lw=2, color=:tomato,    label="D: 4x₁+3x₂=12000")
vline!(p, [200],                         lw=2, color=:darkorange, label="x₁=200 (demanda mín F1)")
hline!(p, [400],                         lw=2, color=:gray,       label="x₂=400 (demanda mín F2)")

# Vértices
scatter!(p, vx, vy, ms=6, color=:black, label="vértices")
for (a, b) in vertices
    z = utilF1*a + utilF2*b
    annotate!(p, a+60, b+60, text("($(round(a,digits=1)), $(round(b,digits=1)))  Z=\$$(round(Int,z))", 8))
end

# Óptimo
scatter!(p, [xopt], [yopt], ms=12, color=:red, label="óptimo Z*=\$$(round(mejor[1],digits=0))")

# Recta de utilidad en el óptimo
plot!(p, xs, (mejor[1] .- utilF1 .*xs) ./ utilF2, lw=2, ls=:dash, color=:red,
      label="recta utilidad en el óptimo")

# Recta de utilidad de referencia (Z=200000)
plot!(p, xs, (200000 .- utilF1 .*xs) ./ utilF2, lw=1.5, ls=:dot, color=:gray,
      label="Z=200,000 (referencia)")

savefig(p, joinpath(carpeta, "refineria.png"))

println("\n", "="^65)
println(" 4) GRÁFICA GUARDADA EN '$(abspath(carpeta))'")
println("="^65)
println("    refineria.png")

# ---------------------------------------------------------------------
# 5) Conclusiones
# ---------------------------------------------------------------------
println("""

========== INTERPRETACIÓN ==========
• El óptimo es producir SOLO el mínimo de F1 (200 bbl/día) y dedicar
  todo el resto de capacidad de gasolina D a producir F2.
• La gasolina D es el RECURSO CUELLO DE BOTELLA: agotada por completo
  (1500 barriles/día). Las demás (A, B, C) quedan con holgura.
• La restricción B es REDUNDANTE: como B y A se consumen en la misma
  proporción (1/8 por F1, 1/4 por F2), pero A tiene menor abasto
  (1000 < 1200), A siempre limita antes que B.
• F2 es mucho más rentable por barril (\$128.75) que F1 (\$73.75), por
  eso el modelo empuja F2 al máximo posible.
• Para aumentar la ganancia, lo más útil sería conseguir más gasolina D
  (precio sombra positivo). Conseguir más A, B o C no ayudaría
  (precio sombra = 0).
""")