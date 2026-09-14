# =====================================================================
#  Problema 4 — Método gráfico
#
#  Maximizar  Z = 2x₁ + x₂
#  Sujeto a:
#      (1)  x₂        ≤ 10
#      (2)  2x₁ + 5x₂ ≤ 60
#      (3)   x₁ + x₂  ≤ 18
#      (4)  3x₁ + x₂  ≤ 44
#           x₁, x₂    ≥ 0
#
#  Requisitos:
#     julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

# ---------------------------------------------------------------------
# 1. Modelo en JuMP — solución algebraica con el solver
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)
@variable(modelo, x1 >= 0)
@variable(modelo, x2 >= 0)

@constraint(modelo, R1,         x2 <= 10)
@constraint(modelo, R2, 2*x1 + 5*x2 <= 60)
@constraint(modelo, R3,   x1 +   x2 <= 18)
@constraint(modelo, R4, 3*x1 +   x2 <= 44)

@objective(modelo, Max, 2*x1 + x2)

optimize!(modelo)

println("\n========== SOLUCIÓN ÓPTIMA (JuMP/GLPK) ==========")
println("Status: ", termination_status(modelo))
println("Z*   = ", objective_value(modelo))
println("x₁*  = ", value(x1))
println("x₂*  = ", value(x2))

# ---------------------------------------------------------------------
# 2. Vértices de la región factible (calculados analíticamente)
# ---------------------------------------------------------------------
vertices = [
    (0.0,    0.0  ),   # origen
    (44/3,   0.0  ),   # R4 ∩ eje x₁  ≈ (14.667, 0)
    (13.0,   5.0  ),   # R3 ∩ R4
    (10.0,   8.0  ),   # R2 ∩ R3
    (5.0,   10.0  ),   # R1 ∩ R2
    (0.0,   10.0  ),   # R1 ∩ eje x₂
]

println("\n========== EVALUACIÓN DE Z EN CADA VÉRTICE ==========")
println("   vértice              |   Z = 2x₁ + x₂")
global mejor = (-Inf, (0.0, 0.0))
for (a, b) in vertices
    z = 2a + b
    marca = z > mejor[1] ? "  ← MÁXIMO" : ""
    println("   ($(rpad(round(a,digits=3),7)), $(rpad(round(b,digits=3),6))) | $(rpad(round(z,digits=3),7))$marca")
    if z > mejor[1]
        global mejor = (z, (a, b))
    end
end
println("\n→ Óptimo encontrado por enumeración de vértices: ",
        "Z = $(mejor[1]) en (x₁, x₂) = $(mejor[2])")

# ---------------------------------------------------------------------
# 3. Gráficas — guardadas en carpeta externa "graficos/"
# ---------------------------------------------------------------------
carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

xs = range(0, 18, length=400)

# --- Región factible + restricciones + óptimo ---
p = plot(xlabel="x₁", ylabel="x₂",
         title="Método gráfico — Max Z = 2x₁ + x₂",
         xlims=(0, 18), ylims=(0, 12),
         legend=:topright, framestyle=:origin,
         size=(900, 700))

# Polígono factible
vx = [v[1] for v in vertices]
vy = [v[2] for v in vertices]
plot!(p, Shape(vx, vy), fillalpha=0.25, lw=0,
      color=:purple, label="Región factible")

# Líneas de las restricciones
hline!(p, [10],                lw=2, color=:steelblue, label="(1) x₂ = 10")
plot!(p, xs, (60 .- 2 .* xs) ./ 5, lw=2, color=:tomato,    label="(2) 2x₁ + 5x₂ = 60")
plot!(p, xs, 18 .- xs,             lw=2, color=:seagreen,  label="(3) x₁ + x₂ = 18")
plot!(p, xs, 44 .- 3 .* xs,        lw=2, color=:darkorange, label="(4) 3x₁ + x₂ = 44")

# Vértices
scatter!(p, vx, vy, ms=6, color=:black, label="Vértices")
for (a, b) in vertices
    z = 2a + b
    annotate!(p, a + 0.25, b + 0.25,
              text("($(round(a,digits=2)), $(round(b,digits=2)))  Z=$(round(z,digits=1))", 8))
end

# Óptimo destacado
xopt, yopt = mejor[2]
scatter!(p, [xopt], [yopt], ms=12, color=:red, label="Óptimo Z* = $(mejor[1])")

# Recta objetivo en el óptimo: 2x₁ + x₂ = 31
plot!(p, xs, 31 .- 2 .* xs, lw=2, ls=:dash, color=:red,
      label="Z = 31  (recta objetivo en el óptimo)")

# Recta objetivo de referencia (Z = 10) para mostrar la dirección de crecimiento
plot!(p, xs, 10 .- 2 .* xs, lw=1.5, ls=:dot, color=:gray,
      label="Z = 10  (referencia)")

# Vector gradiente ∇Z = (2, 1)
quiver!(p, [3.0], [3.0], quiver=([2*0.8], [1*0.8]),
        color=:red, lw=2, label="")
annotate!(p, 5.5, 4.2, text("∇Z = (2, 1)", 9, :red))

savefig(p, joinpath(carpeta, "problema_grafico.png"))
display(p)
println("\n✓ Gráfica guardada en: ", abspath(joinpath(carpeta, "problema_grafico.png")))

# ---------------------------------------------------------------------
# 4. Pasos para dibujar a mano
# ---------------------------------------------------------------------
println("""

========== INSTRUCCIONES PARA LA GRÁFICA A MANO ==========
Escala sugerida:  1 cm = 1 unidad   (papel cuadriculado normal)

1. Dibuja los ejes x₁ (horizontal, hasta 18) y x₂ (vertical, hasta 12).

2. Dibuja cada restricción uniendo dos puntos:
   (1) x₂ = 10              → recta horizontal en x₂ = 10
   (2) 2x₁ + 5x₂ = 60       → puntos (30, 0) y (0, 12)
   (3) x₁ + x₂ = 18         → puntos (18, 0) y (0, 18)
   (4) 3x₁ + x₂ = 44        → puntos (44/3, 0) ≈ (14.67, 0) y (0, 44)

3. Sombrea la región factible — es el polígono con vértices:
       (0, 0), (14.67, 0), (13, 5), (10, 8), (5, 10), (0, 10)

4. Dibuja la recta objetivo Z = 2x₁ + x₂ para un valor pequeño,
   por ejemplo Z = 10  →  x₂ = 10 - 2x₁.  Pasa por (0, 10) y (5, 0).

5. Desplaza la recta objetivo paralelamente alejándola del origen
   (en la dirección del gradiente ∇Z = (2, 1)) hasta que toque
   el último punto de la región factible.

6. Ese último punto es (13, 5), donde se intersecan las
   restricciones (3) y (4). El óptimo es:
       x₁* = 13,   x₂* = 5,   Z* = 2(13) + 5 = 31
""")