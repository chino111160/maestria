using Plots
using LaTeXStrings
using Printf

# ╔══════════════════════════════════════════════════════════════╗
#   CONDICIONES KKT — Ejemplo Capítulo 6.1
#   Maximizar  f(x) = ln(x₁ + 1) - x₂²
#   sujeta a   x₁ + 2x₂ ≤ 3,   x₁ ≥ 0,   x₂ ≥ 0
# ╚══════════════════════════════════════════════════════════════╝

# ──────────────────────────────────────────────────────────────
# 1. FUNCIONES
# ──────────────────────────────────────────────────────────────
f(x1, x2)  = log(x1 + 1) - x2^2          # objetivo
g(x1, x2)  = x1 + 2*x2 - 3               # restricción ≤ 0
∇f1(x1)    = 1 / (x1 + 1)               # ∂f/∂x₁
∇f2(x2)    = -2*x2                        # ∂f/∂x₂

# ──────────────────────────────────────────────────────────────
# 2. DERIVACIÓN KKT (imprimida paso a paso)
# ──────────────────────────────────────────────────────────────
println("="^60)
println("  CONDICIONES KKT")
println("="^60)

println("""
Lagrangiano (maximización):
  L = ln(x₁+1) - x₂² - λ(x₁ + 2x₂ - 3) + μ₁x₁ + μ₂x₂

KKT — Estacionariedad:
  ∂L/∂x₁ = 1/(x₁+1) - λ + μ₁ = 0    ...(1)
  ∂L/∂x₂ = -2x₂ - 2λ + μ₂  = 0    ...(2)

KKT — Holgura complementaria:
  λ·(x₁ + 2x₂ - 3) = 0,  λ ≥ 0     ...(3)
  μ₁·x₁ = 0,              μ₁ ≥ 0    ...(4)
  μ₂·x₂ = 0,              μ₂ ≥ 0    ...(5)
""")

println("─"^60)
println("ANÁLISIS:")
println("""
  De (2): μ₂ = 2x₂ + 2λ ≥ 0  (siempre satisfecho)
  De (5): x₂·(2x₂ + 2λ) = 0
          → x₂ = 0  (ya que λ ≥ 0, x₂ ≥ 0)

  Si λ = 0: de (1) → 1/(x₁+1) = 0  ✗ imposible.
  Por lo tanto λ > 0.

  De (3) con λ > 0: x₁ + 2(0) = 3  →  x₁ = 3

  Si x₁ = 3 > 0: μ₁ = 0
  De (1): λ = 1/(3+1) = 1/4
""")

x1_opt = 3.0
x2_opt = 0.0
λ_opt  = 1/4
μ2_opt = 2*λ_opt   # μ₂ = 2λ cuando x₂=0
f_opt  = f(x1_opt, x2_opt)

println("─"^60)
println("PUNTO KKT ÓPTIMO:")
@printf "  x₁* = %.4f\n"  x1_opt
@printf "  x₂* = %.4f\n"  x2_opt
@printf "  λ*  = %.4f  (restricción activa)\n"  λ_opt
@printf "  μ₁* = 0     (x₁ > 0, sin holgura en no-negatividad)\n"
@printf "  μ₂* = %.4f  (= 2λ*)\n"  μ2_opt
@printf "  f*  = ln(4) = %.6f\n"  f_opt
println()
println("Verificación (restricciones de signo, x ≥ 0, g ≤ 0):")
println("  λ  ≥ 0: ", λ_opt ≥ 0)
println("  μ₂ ≥ 0: ", μ2_opt ≥ 0)
println("  x₁ ≥ 0: ", x1_opt ≥ 0)
println("  x₂ ≥ 0: ", x2_opt ≥ 0)
println("  g(x*)≤ 0: ", g(x1_opt, x2_opt) ≤ 1e-10)
println("="^60)

# ──────────────────────────────────────────────────────────────
# 3. VERIFICACIÓN NUMÉRICA (búsqueda en grilla)
# ──────────────────────────────────────────────────────────────
function buscar_maximo(n=2000)
    x1v = range(0, 3, length=n)
    x2v = range(0, 1.5, length=n)
    best_f, best_x1, best_x2 = -Inf, 0.0, 0.0
    for x1 in x1v, x2 in x2v
        if g(x1, x2) ≤ 0
            val = f(x1, x2)
            if val > best_f
                best_f, best_x1, best_x2 = val, x1, x2
            end
        end
    end
    return best_x1, best_x2, best_f
end
bx1, bx2, bf = buscar_maximo()
println("\nVerificación numérica (grilla 2000×2000):")
@printf "  x₁ ≈ %.4f,  x₂ ≈ %.4f,  f ≈ %.6f\n" bx1 bx2 bf

# ──────────────────────────────────────────────────────────────
# 4. GRÁFICO 1 — Mapa de calor + curvas de nivel + región factible
# ──────────────────────────────────────────────────────────────
x1r = range(0, 4, length=400)
x2r = range(0, 2, length=400)

# f dentro de la región factible, NaN afuera
Z = [g(x1, x2) ≤ 0 ? f(x1, x2) : NaN for x2 in x2r, x1 in x1r]

p1 = contourf(x1r, x2r, Z;
    levels     = 20,
    color      = :viridis,
    xlabel     = L"x_1",
    ylabel     = L"x_2",
    title      = "Región factible y función objetivo\n" *
                 L"f(x)=\ln(x_1+1)-x_2^2",
    colorbar_title = "f(x₁,x₂)",
    size       = (750, 530),
    dpi        = 120,
    right_margin = 5Plots.mm)

# Curvas de nivel adicionales (blancas)
contour!(p1, x1r, x2r, [f(x1,x2) for x2 in x2r, x1 in x1r];
    levels     = [0.0, 0.4, 0.8, 1.0, 1.2, 1.3, log(4)],
    color      = :white, linewidth = 1.2, linestyle = :dash,
    colorbar   = false, label = false)

# Restricción activa
x1_borde = range(0, 3, length=200)
x2_borde = @. (3 - x1_borde) / 2
plot!(p1, x1_borde, x2_borde;
    color = :red, linewidth = 2.5,
    label = L"x_1 + 2x_2 = 3")

# Sombrear fuera de la región factible
x1_poly = [3, 4, 4, 0, 0, 3]
x2_poly = [0, 0, 2, 2, 1.5, 0]
plot!(p1, x1_poly, x2_poly;
    fill = (0, 0.25, :red), linewidth=0, label = "Infactible",
    seriestype = :shape)

# Punto óptimo
scatter!(p1, [x1_opt], [x2_opt];
    color      = :yellow,
    markersize = 10,
    markerstrokecolor = :black,
    markerstrokewidth = 2,
    label      = L"x^* = (3,\ 0)")

annotate!(p1, x1_opt - 0.3, x2_opt + 0.12,
    text(L"f^* = \ln 4 \approx 1.386", 9, :white))

savefig(p1, joinpath(@__DIR__, "grafico1_region_factible.png"))
display(p1)

# ──────────────────────────────────────────────────────────────
# 5. GRÁFICO 2 — Superficie 3D
# ──────────────────────────────────────────────────────────────
x1s = range(0, 3.5, length=80)
x2s = range(0, 2.0, length=80)
Z3d = [f(x1, x2) for x2 in x2s, x1 in x1s]

p2 = surface(x1s, x2s, Z3d;
    xlabel     = L"x_1",
    ylabel     = L"x_2",
    zlabel     = "f(x)",
    title      = L"Superficie de $f(x_1, x_2) = \ln(x_1+1) - x_2^2$",
    color      = :viridis,
    alpha      = 0.85,
    size       = (750, 530),
    dpi        = 120)

# Plano de la restricción activa (x₁ + 2x₂ = 3)
x1p = range(0, 3, length=40)
x2p = range(0, 1.5, length=40)
Zp  = [f(x1, x2) for x2 in x2p, x1 in x1p]
surface!(p2, x1p, x2p, Zp; color=:reds, alpha=0.3, label=false)

scatter!(p2, [x1_opt], [x2_opt], [f_opt];
    color      = :red,
    markersize = 6,
    label      = L"x^*=(3,0),\ f^*=\ln 4")

savefig(p2, joinpath(@__DIR__, "grafico2_superficie_3d.png"))
display(p2)

# ──────────────────────────────────────────────────────────────
# 6. GRÁFICO 3 — f sobre la frontera x₁ + 2x₂ = 3
# ──────────────────────────────────────────────────────────────
x1_fr = range(0, 3, length=300)
f_fr  = [f(x1, (3 - x1)/2) for x1 in x1_fr]

p3 = plot(x1_fr, f_fr;
    xlabel    = L"x_1",
    ylabel    = L"f\left(x_1,\; \frac{3-x_1}{2}\right)",
    title     = "f evaluada en la restricción activa " *
                L"(x_1 + 2x_2 = 3)",
    linewidth = 2.5,
    color     = :dodgerblue,
    label     = "f en frontera",
    size      = (750, 430),
    dpi       = 120)

vline!(p3, [x1_opt];
    color = :red, linestyle = :dash, linewidth = 2,
    label = L"x_1^* = 3")

scatter!(p3, [x1_opt], [f_opt];
    color = :red, markersize = 8,
    label = L"f^* = \ln 4 \approx 1.386")

annotate!(p3, 2.1, f_opt - 0.05,
    text(L"\lambda^* = \frac{1}{4}", 11, :red))

savefig(p3, joinpath(@__DIR__, "grafico3_restriccion_activa.png"))
display(p3)

# ──────────────────────────────────────────────────────────────
# 7. GRÁFICO 4 — Sensibilidad del multiplicador λ
# ──────────────────────────────────────────────────────────────
# λ = 1/(x₁+1) a lo largo de la restricción
λ_vals = [1/(x1 + 1) for x1 in x1_fr]

p4 = plot(x1_fr, λ_vals;
    xlabel    = L"x_1",
    ylabel    = L"\lambda = \frac{1}{x_1+1}",
    title     = L"Multiplicador KKT $\lambda$ vs $x_1$ (sobre restricción activa)",
    linewidth = 2.5,
    color     = :purple,
    label     = L"\lambda(x_1)",
    size      = (750, 430),
    dpi       = 120)

scatter!(p4, [x1_opt], [λ_opt];
    color = :red, markersize = 8,
    label = L"\lambda^* = 1/4 = 0.25")

hline!(p4, [λ_opt];
    color = :red, linestyle = :dash, linewidth = 1.5, label = false)

vline!(p4, [x1_opt];
    color = :red, linestyle = :dash, linewidth = 1.5, label = false)

savefig(p4, joinpath(@__DIR__, "grafico4_multiplicador_kkt.png"))
display(p4)

println("\nGráficos guardados en el directorio del script:")
println("  • grafico1_region_factible.png")
println("  • grafico2_superficie_3d.png")
println("  • grafico3_restriccion_activa.png")
println("  • grafico4_multiplicador_kkt.png")
