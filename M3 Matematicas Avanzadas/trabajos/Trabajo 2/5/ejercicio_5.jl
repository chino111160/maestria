# =====================================================================
#  Problema 5 — Método gráfico
#
#  Maximizar  Z = 10·x1 + 20·x2
#  Sujeto a:
#      (1)  -x1 + 2·x2 ≤ 15
#      (2)   x1 +   x2 ≤ 12
#      (3)  5·x1 + 3·x2 ≤ 45
#            x1, x2 ≥ 0
#
#  Requisitos:
#     julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

# ---------------------------------------------------------------------
# 1. Modelo en JuMP
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)
@variable(modelo, x1 >= 0)
@variable(modelo, x2 >= 0)

@constraint(modelo, R1, -x1 + 2*x2 <= 15)
@constraint(modelo, R2,  x1 +   x2 <= 12)
@constraint(modelo, R3, 5*x1 + 3*x2 <= 45)

@objective(modelo, Max, 10*x1 + 20*x2)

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
    (0.0, 0.0),    # origen
    (9.0, 0.0),    # R3 ∩ eje x₁
    (4.5, 7.5),    # R2 ∩ R3
    (3.0, 9.0),    # R1 ∩ R2
    (0.0, 7.5),    # R1 ∩ eje x₂
]

println("\n========== EVALUACIÓN DE Z EN CADA VÉRTICE ==========")
println("   vértice           |   Z = 10x₁ + 20x₂")

let mejor = (-Inf, (0.0, 0.0))
    for (a, b) in vertices
        z = 10a + 20b
        marca = z > mejor[1] ? "  ← MÁXIMO" : ""
        println("   ($(rpad(round(a,digits=3),5)), $(rpad(round(b,digits=3),5))) | $(rpad(round(z,digits=3),7))$marca")
        if z > mejor[1]
            mejor = (z, (a, b))
        end
    end
    println("\n→ Óptimo por enumeración de vértices: ",
            "Z = $(mejor[1]) en (x₁, x₂) = $(mejor[2])")

    # ---------------------------------------------------------------------
    # 3. Gráfica — guardada en carpeta externa "graficos/"
    # ---------------------------------------------------------------------
    carpeta = "graficos"
    isdir(carpeta) || mkpath(carpeta)

    xs = range(0, 12, length=400)

    p = plot(xlabel="x₁", ylabel="x₂",
             title="Método gráfico — Max Z = 10x₁ + 20x₂",
             xlims=(0, 12), ylims=(0, 11),
             legend=:topright, framestyle=:origin,
             size=(900, 700))

    # Polígono factible
    vx = [v[1] for v in vertices]
    vy = [v[2] for v in vertices]
    plot!(p, Shape(vx, vy), fillalpha=0.25, lw=0,
          color=:purple, label="Región factible")

    # Líneas de las restricciones
    plot!(p, xs, (15 .+ xs) ./ 2,    lw=2, color=:steelblue, label="(1) -x₁ + 2x₂ = 15")
    plot!(p, xs, 12 .- xs,           lw=2, color=:tomato,    label="(2) x₁ + x₂ = 12")
    plot!(p, xs, (45 .- 5 .* xs)./3, lw=2, color=:seagreen,  label="(3) 5x₁ + 3x₂ = 45")

    # Vértices
    scatter!(p, vx, vy, ms=6, color=:black, label="Vértices")
    for (a, b) in vertices
        z = 10a + 20b
        annotate!(p, a + 0.2, b + 0.25,
                  text("($(round(a,digits=2)), $(round(b,digits=2)))  Z=$(round(Int,z))", 8))
    end

    # Óptimo destacado
    xopt, yopt = mejor[2]
    scatter!(p, [xopt], [yopt], ms=12, color=:red, label="Óptimo Z* = $(round(Int,mejor[1]))")

    # Recta objetivo en el óptimo: 10x₁ + 20x₂ = 210  →  x₂ = 10.5 - 0.5x₁
    plot!(p, xs, 10.5 .- 0.5 .* xs, lw=2, ls=:dash, color=:red,
          label="Z = 210 (recta objetivo en el óptimo)")

    # Recta objetivo de referencia (Z = 100): x₂ = 5 - 0.5x₁
    plot!(p, xs, 5 .- 0.5 .* xs, lw=1.5, ls=:dot, color=:gray,
          label="Z = 100 (referencia)")

    # Vector gradiente ∇Z = (10, 20) — escalado para visualización
    quiver!(p, [2.5], [2.5], quiver=([10*0.12], [20*0.12]),
            color=:red, lw=2, label="")
    annotate!(p, 4.4, 5.1, text("∇Z = (10, 20)", 9, :red))

    savefig(p, joinpath(carpeta, "problema_5.png"))
    display(p)
    archivo = "problema_5.png"
    println("\n✓ Gráfica guardada en: $(abspath(joinpath(carpeta, archivo)))")
end

# ---------------------------------------------------------------------
# 4. Pasos para replicar en IOR Tutorial
# ---------------------------------------------------------------------
println("""

========== INSTRUCCIONES PARA IOR TUTORIAL ==========
1. Abrir IOR Tutorial → módulo "Linear Programming" → "Graphical Method
   and Sensitivity Analysis Module".

2. Configurar el problema:
       Number of decision variables: 2
       Number of functional constraints: 3
       Maximize / Minimize: Maximize

3. Ingresar la función objetivo y restricciones:
       Z = 10·x₁ + 20·x₂
       -1·x₁ + 2·x₂ ≤ 15
        1·x₁ + 1·x₂ ≤ 12
        5·x₁ + 3·x₂ ≤ 45

4. Clic en "Solve Interactively by the Graphical Method".

5. IOR mostrará:
   • Las tres rectas de restricción
   • La región factible sombreada
   • Una "objective function line" deslizable que puedes mover con el
     slider — al moverla en dirección creciente verás cómo se aleja del
     origen hasta tocar el último vértice factible.

6. El último vértice tocado es el óptimo: (x₁, x₂) = (3, 9), Z* = 210.

========== INTERPRETACIÓN ==========
• Restricciones activas en el óptimo: (1) y (2).
       -3 + 2(9) = 15  ✓ (activa)
        3 + 9   = 12  ✓ (activa)
        5(3) + 3(9) = 42 < 45  (holgura de 3 en R3)
• La restricción (3) tiene holgura — no está activa, pero no es
  redundante porque sí limita en otros vértices, por ejemplo en (9, 0).
""")