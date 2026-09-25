# =====================================================================
#  CONTROL DE CONTAMINACIÓN — Mezcla de carbones C1, C2, C3
#
#  Variables (toneladas/hora):
#      x1 = C1,  x2 = C2,  x3 = C3
#
#  Datos:
#      Azufre (ppm):           C1=2500   C2=1500   C3=1600
#      Capacidad pulver (t/h): C1=30     C2=30     C3=30
#      Costo ($/ton):          C1=30     C2=35     C3=33
#      Producción exigida:     50 t/h
#      Límite EPA:             2000 ppm  (promedio ponderado)
#
#  MODELO:
#      Min  Z = 30x1 + 35x2 + 33x3
#      s.a.  x1 + x2 + x3 = 50                          (producción)
#            2500x1 + 1500x2 + 1600x3 ≤ 2000·50         (azufre)
#                                      = 100000
#            x1 ≤ 30,  x2 ≤ 30,  x3 ≤ 30                (capacidad)
#            x1, x2, x3 ≥ 0
#
#  Requisitos:  julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

# ---------------------------------------------------------------------
# 1) Modelo en JuMP/GLPK
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)
@variable(modelo, x1 >= 0)
@variable(modelo, x2 >= 0)
@variable(modelo, x3 >= 0)

@constraint(modelo, PROD,    x1 + x2 + x3 == 50)
@constraint(modelo, AZUFRE,  2500x1 + 1500x2 + 1600x3 <= 100_000)
@constraint(modelo, CAP1,    x1 <= 30)
@constraint(modelo, CAP2,    x2 <= 30)
@constraint(modelo, CAP3,    x3 <= 30)

@objective(modelo, Min, 30x1 + 35x2 + 33x3)

optimize!(modelo)

println("="^65)
println(" 1) SOLUCIÓN ÓPTIMA (JuMP / GLPK)")
println("="^65)
println("Status:  ", termination_status(modelo))
println("x1* = $(round(value(x1), digits=4))  ton/h de C1")
println("x2* = $(round(value(x2), digits=4))  ton/h de C2")
println("x3* = $(round(value(x3), digits=4))  ton/h de C3")
println("Costo mínimo Z* = \$$(round(objective_value(modelo), digits=2))/hora")

# ---------------------------------------------------------------------
# 2) Reducción a 2D usando la igualdad de producción
#
#    x2 = 50 - x1 - x3
#
#    Sustituyendo en azufre:
#       2500x1 + 1500(50 - x1 - x3) + 1600x3 ≤ 100000
#       1000x1 + 100x3 + 75000          ≤ 100000
#       10x1 + x3 ≤ 250         ← restricción de AZUFRE en 2D
#
#    Restricciones de capacidad y no negatividad:
#       x1 ≤ 30,  x3 ≤ 30
#       x2 ≥ 0  ⇒  x1 + x3 ≤ 50
#       x2 ≤ 30 ⇒  x1 + x3 ≥ 20
#
#    Costo (después de sustituir x2):
#       Z = 30x1 + 35(50-x1-x3) + 33x3 = 1750 - 5x1 - 2x3
#    Minimizar Z  ⇔  Maximizar (5x1 + 2x3)
# ---------------------------------------------------------------------
println("\n", "="^65)
println(" 2) REDUCCIÓN A 2D — variables x1 y x3 (con x2 = 50 - x1 - x3)")
println("="^65)
println("   Azufre:       10·x1 + x3 ≤ 250")
println("   Capacidad:    x1 ≤ 30,  x3 ≤ 30")
println("   x2 ≥ 0:       x1 + x3 ≤ 50")
println("   x2 ≤ 30:      x1 + x3 ≥ 20")
println("   No negativ.:  x1, x3 ≥ 0")
println("   Función obj:  Min Z = 1750 - 5x1 - 2x3   (⇔ Max 5x1+2x3)")

# ---------------------------------------------------------------------
# 3) Enumeración de vértices del polígono factible en (x1, x3)
# ---------------------------------------------------------------------
# Calculamos los vértices analíticamente:
#  • (20, 0)   : x1+x3=20  ∩  x3=0
#  • (25, 0)   : 10x1+x3=250 ∩ x3=0
#  • (200/9, 250/9) ≈ (22.222, 27.778) : 10x1+x3=250 ∩ x1+x3=50
#  • (20, 30)  : x1+x3=50 ∩ x3=30
#  • (0, 30)   : x1=0 ∩ x3=30
#  • (0, 20)   : x1=0 ∩ x1+x3=20

vertices = [(20.0,  0.0),
            (25.0,  0.0),
            (200/9, 250/9),
            (20.0, 30.0),
            ( 0.0, 30.0),
            ( 0.0, 20.0)]

println("\n", "="^65)
println(" 3) VÉRTICES DEL POLÍGONO FACTIBLE Y EVALUACIÓN DEL COSTO")
println("="^65)
println("    x1        x2        x3       Z = 30x1+35x2+33x3")
println("  --------  --------  --------  -------------------")
mejor = (Inf, (0.0, 0.0, 0.0))
for (a, c) in vertices
    b = 50 - a - c
    z = 30a + 35b + 33c
    marca = z < mejor[1] ? "  ← MÍNIMO" : ""
    println("  $(rpad(round(a,digits=3),8))  $(rpad(round(b,digits=3),8))  ",
            "$(rpad(round(c,digits=3),8))  $(rpad(round(z,digits=2),10))$marca")
    z < mejor[1] && (global mejor = (z, (a, b, c)))
end
println("\n  ⇒ Óptimo:  x1=$(round(mejor[2][1],digits=4)), ",
        "x2=$(round(mejor[2][2],digits=4)), x3=$(round(mejor[2][3],digits=4)),  ",
        "Z = \$$(round(mejor[1],digits=2))/h")

# ---------------------------------------------------------------------
# 4) Gráfica del polígono factible en el plano (x1, x3)
# ---------------------------------------------------------------------
xs = range(0, 30, length=400)

p = plot(xlabel="x₁  (C1, ton/h)", ylabel="x₃  (C3, ton/h)",
         title="Control de contaminación — Región factible en (x₁, x₃)",
         xlims=(0, 30), ylims=(0, 35), legend=:topright,
         framestyle=:origin, size=(950, 750))

# Polígono factible
vx = [v[1] for v in vertices]
vy = [v[2] for v in vertices]
plot!(p, Shape(vx, vy), fillalpha=0.25, lw=0, color=:purple, label="región factible")

# Líneas de las restricciones (frontera)
plot!(p, xs, 250 .- 10 .*xs, lw=2, color=:steelblue, label="azufre: 10x₁+x₃=250")
plot!(p, xs, 50 .- xs,       lw=2, color=:tomato,    label="x₂=0:  x₁+x₃=50")
plot!(p, xs, 20 .- xs,       lw=2, color=:seagreen,  label="x₂=30: x₁+x₃=20")
hline!(p, [30],              lw=2, color=:darkorange, label="x₃ ≤ 30")
vline!(p, [30],              lw=2, color=:gray,      label="x₁ ≤ 30")

# Vértices con sus costos
scatter!(p, vx, vy, ms=6, color=:black, label="vértices")
for (a, c) in vertices
    b = 50 - a - c
    z = 30a + 35b + 33c
    annotate!(p, a+0.4, c+0.7,
              text("($(round(a,digits=2)), $(round(c,digits=2)))  Z=\$$(round(Int,z))", 8))
end

# Óptimo destacado
xopt, _, copt = mejor[2]
scatter!(p, [xopt], [copt], ms=12, color=:red, label="óptimo Z*=\$$(round(mejor[1],digits=2))")

# Recta de costo (de nivel) en el óptimo:  5x1 + 2x3 = 5·xopt + 2·copt
nivel = 5*xopt + 2*copt
plot!(p, xs, (nivel .- 5 .*xs) ./ 2, lw=2, ls=:dash, color=:red,
      label="recta de costo en el óptimo")

# Recta de costo de referencia
plot!(p, xs, (50 .- 5 .*xs) ./ 2, lw=1.5, ls=:dot, color=:gray,
      label="costo de referencia")

savefig(p, joinpath(carpeta, "carbon_region.png"))

# ---------------------------------------------------------------------
# 5) Gráfica 3D del símplex de producción (x1+x2+x3=50)
# ---------------------------------------------------------------------
p3d = plot(title="Plano de producción x₁+x₂+x₃=50  y el óptimo",
           xlabel="x₁ (C1)", ylabel="x₂ (C2)", zlabel="x₃ (C3)",
           legend=:topright, camera=(40,25), size=(900, 700))

# Triángulo del plano de producción (en la primera octante limitada por las cajas)
# Vamos a graficar la región factible 3D como el polígono levantado:
# tomamos los vértices 2D y reconstruimos x2 = 50 - x1 - x3
vx3 = [v[1] for v in vertices]
vy3 = [50 - v[1] - v[2] for v in vertices]
vz3 = [v[2] for v in vertices]

# Cerrar el polígono añadiendo el primer punto
push!(vx3, vx3[1]); push!(vy3, vy3[1]); push!(vz3, vz3[1])
plot!(p3d, vx3, vy3, vz3, lw=2, color=:purple, label="frontera factible")

# Punto óptimo
scatter!(p3d, [mejor[2][1]], [mejor[2][2]], [mejor[2][3]],
         ms=8, color=:red, label="óptimo")
scatter!(p3d, vx3[1:end-1], vy3[1:end-1], vz3[1:end-1],
         ms=4, color=:black, label="vértices")

savefig(p3d, joinpath(carpeta, "carbon_3d.png"))

# ---------------------------------------------------------------------
# 6) Análisis interpretativo
# ---------------------------------------------------------------------
println("\n", "="^65)
println(" 6) ANÁLISIS E INTERPRETACIÓN")
println("="^65)
x1v, x2v, x3v = mejor[2]
azufre_total = 2500x1v + 1500x2v + 1600x3v
ppm_promedio = azufre_total / 50
println("• Producción total:       $(round(x1v + x2v + x3v, digits=4)) ton/h  ✓ (=50)")
println("• Carbono C1 utilizado:   $(round(x1v, digits=4)) ton/h")
println("• Carbono C2 utilizado:   $(round(x2v, digits=4)) ton/h")
println("• Carbono C3 utilizado:   $(round(x3v, digits=4)) ton/h")
println("• Azufre total:           $(round(azufre_total, digits=2)) ppm·ton/h")
println("• Concentración promedio: $(round(ppm_promedio, digits=2)) ppm   ⟵ EPA exige ≤ 2000")
println("• Costo mínimo:           \$$(round(mejor[1], digits=2)) / hora")
println("""

OBSERVACIONES:
• La restricción de azufre está ACTIVA (ppm promedio = 2000 exactamente).
  Es lo que esperamos: el carbono más barato (C1, \$30) tiene demasiado azufre,
  así que mezclarlo con C3 (1600 ppm) al máximo de la mezcla limpia es lo que
  minimiza costo.
• La capacidad de C3 está ACTIVA en el plano 2D porque empuja la mezcla a la
  frontera del azufre. En el óptimo, x3 = 250/9 ≈ 27.78 < 30, no toca el tope.
• El carbono C2 (el más caro) no se usa (x2 = 0): es más caro que C3 y, aunque
  tiene menos azufre, no compensa.
• Las capacidades x1 ≤ 30 y x3 ≤ 30 NO están activas en el óptimo —
  son redundantes para esta instancia.

GRÁFICAS GUARDADAS en carpeta '$(abspath(carpeta))':
   carbon_region.png   ← polígono factible en plano (x₁, x₃)
   carbon_3d.png       ← representación 3D en el plano x₁+x₂+x₃=50
""")