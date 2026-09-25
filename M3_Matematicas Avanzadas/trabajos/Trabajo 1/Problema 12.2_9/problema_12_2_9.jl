using Plots
using JuMP
using Ipopt
using LinearAlgebra
using LaTeXStrings
using Printf

# ============================================================
# Problema 12.2-9  –  Programación No Lineal Convexa
# Maximizar  f(x) = x₁ + x₂
# s.a.       x₁² + x₂² ≤ 1
#            x₁ ≥ 0,  x₂ ≥ 0
# ============================================================

println("="^65)
println("  Problema 12.2-9  –  Programación No Lineal")
println("="^65)

# ============================================================
# PARTE a)  Verificación de programación convexa
# ============================================================
println()
println("PARTE a)  Verificación de programación convexa")
println("-"^65)
println("""
Definición: Un PNL de MAXIMIZACIÓN es convexo si:
  • La función objetivo f es cóncava (o lineal)
  • La región factible S es un conjunto convexo

1) Función objetivo  f(x) = x₁ + x₂
   ∇²f = [0 0; 0 0]  (Hessiana nula → f lineal)
   Una función lineal es simultáneamente convexa y cóncava ✓

2) Restricción activa  g(x) = x₁² + x₂² ≤ 1
   ∇²g = [2 0; 0 2]  (semidefinida positiva → g es convexa)
   El conjunto {x : g(x) ≤ c} con g convexa es convexo ✓

3) x₁ ≥ 0  y  x₂ ≥ 0  son semiespacios convexos ✓

∴ La región factible S = intersección de conjuntos convexos → convexa
∴ f lineal (cóncava) sobre región convexa  →  PROBLEMA CONVEXO ✓

  Todo máximo local es también MÁXIMO GLOBAL.
""")

# ============================================================
# PARTE b)  Solución analítica (Multiplicadores de Lagrange)
# ============================================================
println()
println("PARTE b)  Solución analítica – Condiciones KKT")
println("-"^65)
println("""
Lagrangiano:  L = x₁ + x₂ − λ(x₁² + x₂² − 1)

KKT:
  ∂L/∂x₁ = 1 − 2λx₁ = 0  →  x₁ = 1/(2λ)
  ∂L/∂x₂ = 1 − 2λx₂ = 0  →  x₂ = 1/(2λ)
  x₁ = x₂  →  punto sobre la bisectriz del 1er cuadrante

Sustituyendo en la restricción activa (x₁² + x₂² = 1):
  2·(1/(2λ))² = 1  →  λ = 1/√2
  x₁* = x₂* = 1/√2 = √2/2
""")

x1_analitico = 1 / sqrt(2)
x2_analitico = 1 / sqrt(2)
f_analitico  = x1_analitico + x2_analitico

@printf "  x₁* = 1/√2 = %.8f\n"  x1_analitico
@printf "  x₂* = 1/√2 = %.8f\n"  x2_analitico
@printf "  f*  =  √2  = %.8f\n\n" f_analitico

# ============================================================
# Solución numérica con JuMP + Ipopt
# ============================================================
println("Solución numérica (JuMP / Ipopt):")
model = Model(Ipopt.Optimizer)
set_silent(model)
@variable(model, x1 >= 0)
@variable(model, x2 >= 0)
@NLconstraint(model, x1^2 + x2^2 <= 1)
@objective(model, Max, x1 + x2)
optimize!(model)

x1_num = value(x1)
x2_num = value(x2)
f_num  = objective_value(model)

@printf "  x₁* = %.8f\n"  x1_num
@printf "  x₂* = %.8f\n"  x2_num
@printf "  f*  = %.8f\n\n" f_num
println("  Estado: ", termination_status(model))

# ============================================================
# GRÁFICA
# ============================================================
θ = range(0, π/2, length=500)
xc = cos.(θ)
yc = sin.(θ)

# Región factible: relleno del cuarto de disco
θ_fill = range(0, π/2, length=500)
xf = vcat(0.0, cos.(θ_fill), 0.0)
yf = vcat(0.0, sin.(θ_fill), 0.0)

p = plot(
    xf, yf,
    seriestype=:shape,
    fillcolor=:palegreen,
    fillalpha=0.45,
    linecolor=:green,
    linewidth=0,
    label="Región factible",
    xlabel=L"x_1",
    ylabel=L"x_2",
    title="Problema 12.2-9 · Maximizar " * L"f(x) = x_1 + x_2",
    xlims=(-0.05, 1.35),
    ylims=(-0.05, 1.35),
    aspect_ratio=:equal,
    size=(720, 660),
    fontfamily="Computer Modern",
    grid=true,
    gridcolor=:lightgray,
    gridstyle=:dot,
    legend=:topright,
    dpi=150,
)

# Frontera del disco (arco)
plot!(p, xc, yc,
      color=:darkgreen, linewidth=2.5, label=L"x_1^2 + x_2^2 = 1")

# Curvas de nivel de f = c  (líneas x₂ = c − x₁)
niveles = [0.5, 0.85, 1.1, sqrt(2)]
colores  = [:royalblue, :dodgerblue, :navy, :crimson]
estilos  = [:dot, :dot, :dot, :dash]
grosores = [1.4, 1.4, 1.4, 2.2]

for (c, col, ls, lw) in zip(niveles, colores, estilos, grosores)
    x_l = range(max(0.0, c - 1.0), min(1.3, c), length=200)
    y_l = c .- x_l
    mask = y_l .>= -0.01
    etiqueta = c ≈ sqrt(2) ? L"f = \sqrt{2}" : "f = $c"
    plot!(p, x_l[mask], y_l[mask];
          color=col, linewidth=lw, linestyle=ls, label=etiqueta)
end

# Ejes cartesianos
plot!(p, [0, 1.3], [0, 0], color=:black, linewidth=1.2, label=false)
plot!(p, [0, 0], [0, 1.3], color=:black, linewidth=1.2, label=false)

# Punto óptimo
scatter!(p, [x1_analitico], [x2_analitico];
         color=:crimson, markersize=9, markershape=:star5,
         markerstrokewidth=1, markerstrokecolor=:white,
         label=L"\mathbf{x}^* = (1/\sqrt{2},\,1/\sqrt{2})")

annotate!(p,
    x1_analitico + 0.05, x2_analitico + 0.07,
    text(L"(1/\sqrt{2},\ 1/\sqrt{2})" * "\nf* = √2 ≈ 1.4142",
         :left, 9, :crimson))

# Dirección de maximización (gradiente de f)
dx, dy = 0.18, 0.18
quiver!(p, [0.15], [0.15], quiver=([dx], [dy]),
        color=:darkorange, linewidth=2.2, label=L"\nabla f = (1,1)")

savefig(p, "problema_12_2_9.png")
println("Gráfica guardada →  problema_12_2_9.png")
display(p)
