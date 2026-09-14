# ============================================================
# Problema 12.2-8  (Bazaraa, Sherali & Shetty – Nonlinear Programming)
#
# f(x) = 5x₁ + 2x₂² + x₃² − 3x₃x₄ + 4x₄²
#       + 2x₅² + x₅² + 3x₅x₆ + 6x₆² + 3x₆x₇ + x₇²
#
# Demostrar que f(x) es convexa:
#   1) Via valores propios de la Hessiana ∇²f
#   2) Descomposición f = f₁+f₂+f₃+f₄+f₅+f₆ (funciones de 1 ó 2 variables)
#
# Requisitos:  julia> using Pkg; Pkg.add(["LinearAlgebra","Plots"])
# ============================================================

using LinearAlgebra
using Plots
gr()   # backend rápido y sin dependencias extra

# ============================================================
# Definición de f  (7 variables)
# Nota: 2x₅² + x₅² = 3x₅²  (dos términos separados para claridad)
# ============================================================
function f(x)
    5x[1] + 2x[2]^2 +
    x[3]^2 - 3x[3]*x[4] + 4x[4]^2 +
    2x[5]^2 + x[5]^2 + 3x[5]*x[6] + 6x[6]^2 + 3x[6]*x[7] + x[7]^2
end

println("="^65)
println("PROBLEMA 12.2-8: Convexidad de f(x)")
println("="^65)
println()
println("f(x) = 5x₁ + 2x₂² + x₃² − 3x₃x₄ + 4x₄²")
println("      + 2x₅² + x₅² + 3x₅x₆ + 6x₆² + 3x₆x₇ + x₇²")
println("     = 5x₁ + 2x₂² + x₃² − 3x₃x₄ + 4x₄²")
println("      + 3x₅² + 3x₅x₆ + 6x₆² + 3x₆x₇ + x₇²")
println()

# ============================================================
# PASO 1: Hessiana ∇²f y sus valores propios
# ============================================================
# H[i,j] = ∂²f/∂xᵢ∂xⱼ
# La función es cuadrática → H es constante
println("PASO 1 — Hessiana  H = ∇²f")
println("-"^65)

H = Float64[
    0   0   0   0   0   0   0;   # x₁ (término lineal → fila/col nulas)
    0   4   0   0   0   0   0;   # x₂: ∂²(2x₂²)/∂x₂² = 4
    0   0   2  -3   0   0   0;   # x₃: ∂²(x₃²)/∂x₃²=2, cruce −3
    0   0  -3   8   0   0   0;   # x₄: ∂²(4x₄²)/∂x₄²=8
    0   0   0   0   6   3   0;   # x₅: ∂²(3x₅²)/∂x₅²=6, cruce 3
    0   0   0   0   3  12   3;   # x₆: ∂²(6x₆²)/∂x₆²=12
    0   0   0   0   0   3   2    # x₇: ∂²(x₇²)/∂x₇²=2
]

println("H =")
for i in 1:7
    println("  ", Int.(H[i,:]))
end
println()

λ_all = eigvals(Symmetric(H))
println("Valores propios de H:")
for (i, li) in enumerate(sort(λ_all))
    println("  λ$i = $(round(li, digits=6))")
end
println()

if all(λ_all .>= -1e-10)
    println("✓ Todos λ ≥ 0  →  H es semidefinida positiva  →  f es CONVEXA")
else
    println("✗ Hay valores propios negativos")
end
println()

# ============================================================
# PASO 2: Descomposición en funciones de 1 ó 2 variables
# ============================================================
println("PASO 2 — Descomposición  f = f₁ + f₂ + f₃ + f₄ + f₅ + f₆")
println("-"^65)
println()

# --- subfunciones ---
f1(x1)     = 5*x1                          # 1 variable, lineal
f2(x2)     = 2*x2^2                        # 1 variable
f3(x3, x4) = x3^2 - 3*x3*x4 + 4*x4^2     # 2 variables
f4(x5)     = 2*x5^2                        # 1 variable
f5(x5, x6) = x5^2 + 3*x5*x6 + 3*x6^2     # 2 variables
f6(x6, x7) = 3*x6^2 + 3*x6*x7 + x7^2     # 2 variables
#
# Verificación algebraica de la suma:
#   f4+f5 = 2x₅²+x₅²+3x₅x₆+3x₆²  = 3x₅²+3x₅x₆+3x₆²
#   f6    =                   3x₆²+3x₆x₇+x₇²
#   f4+f5+f6 = 3x₅²+3x₅x₆+6x₆²+3x₆x₇+x₇²  ✓

# --- Verificación numérica ---
x_test = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
f_total = f(x_test)
f_sum   = (f1(x_test[1]) + f2(x_test[2]) +
           f3(x_test[3], x_test[4]) +
           f4(x_test[5]) + f5(x_test[5], x_test[6]) +
           f6(x_test[6], x_test[7]))
println("Verificación numérica con x = (1,2,3,4,5,6,7):")
println("  f(x)         = $f_total")
println("  Σ fᵢ(x)      = $f_sum")
println("  ¿Son iguales? ", isapprox(f_total, f_sum) ? "SÍ ✓" : "NO ✗")
println()

# --- Análisis de convexidad por subfunción ---
function check_1var(nombre, expr, d2)
    println("$nombre:")
    println("  $expr")
    println("  f'' = $d2  $(d2 > 0 ? "> 0 → CONVEXA ✓" : "≤ 0 → no es estrictamente convexa")")
    println()
end

function check_2var(nombre, expr, A)
    λs = eigvals(Symmetric(A))
    det_A = det(A)
    println("$nombre:")
    println("  $expr")
    println("  H = $A")
    println("  det(H) = $(round(det_A, digits=4)),  λ = $(round.(λs, digits=4))")
    println("  $(all(λs .> -1e-10) ? "Todos λ ≥ 0 → CONVEXA ✓" : "Hay λ < 0 → NO convexa ✗")")
    println()
end

check_1var("f₁(x₁) = 5x₁", "lineal (afín)", Inf)  # afín → convexa

println("f₁(x₁) = 5x₁")
println("  Función afín. Toda función afín es convexa ✓")
println()

check_1var("f₂(x₂) = 2x₂²", "f₂''=4", 4)
check_2var("f₃(x₃,x₄) = x₃² − 3x₃x₄ + 4x₄²",
           "H₃ = [2 -3; -3 8]",
           Float64[2 -3; -3 8])
check_1var("f₄(x₅) = 2x₅²", "f₄''=4", 4)
check_2var("f₅(x₅,x₆) = x₅² + 3x₅x₆ + 3x₆²",
           "H₅ = [2 3; 3 6]",
           Float64[2 3; 3 6])
check_2var("f₆(x₆,x₇) = 3x₆² + 3x₆x₇ + x₇²",
           "H₆ = [6 3; 3 2]",
           Float64[6 3; 3 2])

println("∴  f = f₁+f₂+f₃+f₄+f₅+f₆  es suma de funciones convexas  →  f es CONVEXA ✓")
println()

# ============================================================
# PASO 3: Gráficos
# ============================================================
println("PASO 3 — Generando gráficos...")
println("-"^65)

r = range(-3, 3, length=80)

# ── Gráfico A: funciones de 1 variable ──────────────────────
p_1var = plot(r, f2.(r),
    label  = "f₂(x₂) = 2x₂²",
    color  = :blue, lw = 2,
    title  = "Funciones de 1 variable\n(todas convexas: curvas en forma de ∪)",
    xlabel = "x",
    ylabel = "f(x)")
plot!(p_1var, r, f4.(r),
    label = "f₄(x₅) = 2x₅²",
    color = :red, lw = 2, ls = :dash)
plot!(p_1var, r, f1.(r),
    label = "f₁(x₁) = 5x₁  (afín)",
    color = :gray, lw = 2, ls = :dot)
hline!(p_1var, [0], color = :black, lw = 1, label = "")

# ── Gráfico B: superficie f₃ ────────────────────────────────
Z3 = [f3(x3, x4) for x4 in r, x3 in r]
p_f3 = surface(r, r, Z3,
    xlabel = "x₃", ylabel = "x₄", zlabel = "f₃",
    title  = "f₃(x₃,x₄) = x₃²−3x₃x₄+4x₄²\n(cuenco → convexa)",
    c      = :viridis, alpha = 0.85, camera = (40, 35))

# ── Gráfico C: superficie f₅ ────────────────────────────────
Z5 = [f5(x5, x6) for x6 in r, x5 in r]
p_f5 = surface(r, r, Z5,
    xlabel = "x₅", ylabel = "x₆", zlabel = "f₅",
    title  = "f₅(x₅,x₆) = x₅²+3x₅x₆+3x₆²\n(cuenco → convexa)",
    c      = :plasma, alpha = 0.85, camera = (40, 35))

# ── Gráfico D: superficie f₆ ────────────────────────────────
Z6 = [f6(x6, x7) for x7 in r, x6 in r]
p_f6 = surface(r, r, Z6,
    xlabel = "x₆", ylabel = "x₇", zlabel = "f₆",
    title  = "f₆(x₆,x₇) = 3x₆²+3x₆x₇+x₇²\n(cuenco → convexa)",
    c      = :inferno, alpha = 0.85, camera = (40, 35))

# ── Gráfico E: verificación Jensen para f₃ ──────────────────
# f(λa+(1-λ)b) ≤ λf(a)+(1-λ)f(b)  para todo λ∈[0,1]
a3 = [2.0, -1.0]
b3 = [-1.0,  2.0]
λs_j = range(0, 1, length=200)
vals_f     = [f3((1-λ)*a3[1]+λ*b3[1], (1-λ)*a3[2]+λ*b3[2]) for λ in λs_j]
vals_jensen= [(1-λ)*f3(a3...) + λ*f3(b3...) for λ in λs_j]

p_jensen = plot(λs_j, vals_f,
    label  = "f₃(λb+(1-λ)a)  ← curva real",
    color  = :blue, lw = 2,
    title  = "Desigualdad de Jensen para f₃\nf(combinación) ≤ combinación(f)",
    xlabel = "λ",
    ylabel = "valor")
plot!(p_jensen, λs_j, vals_jensen,
    label = "λf₃(b)+(1-λ)f₃(a)  ← cuerda",
    color = :red, lw = 2, ls = :dash)
annotate!(p_jensen, 0.5, maximum(vals_jensen)*1.05,
    text("curva ≤ cuerda → convexa", :center, 9, :darkgreen))

# ── Gráfico F: curvas de nivel de f₃ ────────────────────────
p_contour = contourf(r, r, Z3,
    xlabel = "x₃", ylabel = "x₄",
    title  = "Curvas de nivel de f₃\n(elipses → mínimo global)",
    c      = :viridis, levels = 15)

# ── Layout final ─────────────────────────────────────────────
fig = plot(p_1var, p_f3, p_f5, p_f6, p_jensen, p_contour,
    layout     = (2, 3),
    size       = (1400, 800),
    plot_title = "Problema 12.2-8 — f(x) es convexa")

savefig(fig, joinpath(@__DIR__, "problema_12_2_8.png"))
println("Gráfico guardado: problema_12_2_8.png")
println()
println("="^65)
println("CONCLUSIÓN")
println("="^65)
println("""
f(x) = 5x₁ + 2x₂² + x₃²−3x₃x₄+4x₄² + 3x₅²+3x₅x₆+6x₆²+3x₆x₇+x₇²

Se descompone como suma de funciones convexas:

  f₁(x₁)     = 5x₁           → afín (lineal) ✓
  f₂(x₂)     = 2x₂²          → f''=4>0 ✓
  f₃(x₃,x₄)  = x₃²−3x₃x₄+4x₄²  → det(H₃)=7>0, λ>0 ✓
  f₄(x₅)     = 2x₅²          → f''=4>0 ✓
  f₅(x₅,x₆)  = x₅²+3x₅x₆+3x₆²  → det(H₅)=3>0, λ>0 ✓
  f₆(x₆,x₇)  = 3x₆²+3x₆x₇+x₇²  → det(H₆)=3>0, λ>0 ✓

Suma de funciones convexas es convexa  →  f(x) es CONVEXA ✓

(Verificación global: todos los valores propios de ∇²f son ≥ 0)
""")
