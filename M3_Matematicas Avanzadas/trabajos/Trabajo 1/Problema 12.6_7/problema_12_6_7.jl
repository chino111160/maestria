# Problema 12.6-7 — Programación No Lineal con Condiciones KKT
#
# Maximizar  f(x₁, x₂) = x₁ / (x₂ + 1)
# sujeta a:  x₁ − x₂ ≤ 2
#            x₁ ≥ 0,  x₂ ≥ 0

using JuMP, Ipopt, Plots, Printf
gr(size=(1300, 950), dpi=150)

f(x1, x2) = x1 / (x2 + 1)

# ============================================================
# PARTE a)  Demostrar que (4, 2) NO es óptimo via KKT
# ============================================================
println("=" ^ 62)
println("PARTE a)  Condiciones KKT en (x₁, x₂) = (4, 2)")
println("=" ^ 62)

# Lagrangiano:  L = x₁/(x₂+1) − μ(x₁ − x₂ − 2)
# ∂L/∂x₁ = 1/(x₂+1) − μ
# ∂L/∂x₂ = −x₁/(x₂+1)² + μ

x1a, x2a = 4.0, 2.0
println("\nPunto candidato: (x₁, x₂) = ($x1a, $x2a)")
println("f(4, 2) = $(f(x1a, x2a)) = 4/3")
println("Restricción:  x₁ − x₂ − 2 = $(x1a - x2a - 2)  (ACTIVA)")

# x₁ = 4 > 0  →  necesario  ∂L/∂x₁ = 0  →  μ = 1/(x₂+1)
mu_x1 = 1 / (x2a + 1)
# x₂ = 2 > 0  →  necesario  ∂L/∂x₂ = 0  →  μ = x₁/(x₂+1)²
mu_x2 = x1a / (x2a + 1)^2

@printf("\nDe (x₁ = 4 > 0) → ∂L/∂x₁ = 0:  μ = 1/(x₂+1) = 1/3 ≈ %.4f\n", mu_x1)
@printf("De (x₂ = 2 > 0) → ∂L/∂x₂ = 0:  μ = x₁/(x₂+1)² = 4/9 ≈ %.4f\n", mu_x2)
println("\n⚠  CONTRADICCIÓN: un solo μ no puede valer 1/3 y 4/9 a la vez.")
println("   ∴  (4, 2) viola las KKT  →  NO es óptimo global.  ∎")

# ============================================================
# PARTE b)  Derivar solución KKT
# ============================================================
println()
println("=" ^ 62)
println("PARTE b)  Búsqueda de solución KKT")
println("=" ^ 62)

println("""
Condiciones KKT a resolver:
  [1]  1/(x₂+1) − μ  ≤ 0,   x₁ ≥ 0,   x₁·[∂L/∂x₁] = 0
  [2]  −x₁/(x₂+1)² + μ ≤ 0,  x₂ ≥ 0,   x₂·[∂L/∂x₂] = 0
  [3]  μ ≥ 0,   μ·(x₁ − x₂ − 2) = 0

Caso 1: x₁>0, x₂>0, restricción activa
  [1]=0 → μ = 1/(x₂+1)
  [2]=0 → μ = x₁/(x₂+1)²  →  x₁ = x₂+1
  Combinado con x₁ − x₂ = 2  →  1 = 2  ✗ CONTRADICCIÓN

Caso 2: x₁>0, x₂=0, restricción activa (x₁ = 2)
  [1]=0 → μ = 1/(0+1) = 1  ≥ 0  ✓
  [2]   → ∂L/∂x₂ = −2/1 + 1 = −1  ≤ 0  ✓
          x₂=0  →  x₂·[∂L/∂x₂] = 0  ✓
  [3]   → μ·(2−0−2) = 0  ✓

Caso 3: μ=0, restricción inactiva, x₁>0, x₂>0
  [1]=0 → 1/(x₂+1) = 0  → imposible  ✗
""")

x1_opt, x2_opt, μ_opt = 2.0, 0.0, 1.0
println("─" ^ 50)
@printf("  ✅ SOLUCIÓN KKT:  (x₁*, x₂*) = (%.1f, %.1f)\n", x1_opt, x2_opt)
@printf("     μ* = %.1f,   f* = %.4f\n", μ_opt, f(x1_opt, x2_opt))
println("─" ^ 50)

# ============================================================
# Verificación numérica con JuMP + Ipopt
# ============================================================
println()
println("Verificación numérica (JuMP + Ipopt):")
model = Model(Ipopt.Optimizer)
set_silent(model)
@variable(model, x1v >= 0)
@variable(model, x2v >= 0)
@constraint(model, x1v - x2v <= 2)
@objective(model, Max, x1v / (x2v + 1))
optimize!(model)

@printf("  Estado : %s\n", termination_status(model))
@printf("  x₁*    = %.8f\n", value(x1v))
@printf("  x₂*    = %.8f\n", value(x2v))
@printf("  f*     = %.8f\n", objective_value(model))

# ============================================================
# GRÁFICAS
# ============================================================
N = 350
x1r = range(0, 5.5, length=N)
x2r = range(0, 4.5, length=N)

# Máscara: NaN fuera de la región factible
Z = [x1 - x2 <= 2.0 ? f(x1, x2) : NaN for x2 in x2r, x1 in x1r]

# ── Plot 1: Contornos en la región factible ───────────────
p1 = contourf(x1r, x2r, Z,
              levels=20, color=:plasma,
              xlabel="x₁", ylabel="x₂",
              title="Contornos de f = x₁/(x₂+1)\n(región factible sombreada)",
              legend=:topright, framestyle=:box)

# Frontera de restricción activa
x2_front = range(0.0, 4.5, length=200)
plot!(p1, x2_front .+ 2, x2_front,
      lw=2.5, ls=:dash, color=:white, label="x₁−x₂=2")

# Puntos clave
scatter!(p1, [4.0], [2.0],
         markersize=11, color=:tomato, markershape=:xcross,
         markerstrokewidth=3, label="(4,2) no KKT  [f=4/3≈1.33]")
scatter!(p1, [2.0], [0.0],
         markersize=12, color=:chartreuse, markershape=:star5,
         markerstrokewidth=1.5, label="(2,0) KKT óptimo [f=2]")

annotate!(p1, 4.3, 2.45, text("f=4/3", 10, :tomato, :left))
annotate!(p1, 2.3, 0.45, text("f=2★", 11, :chartreuse, :left))

# ── Plot 2: f a lo largo de la restricción activa ────────
x2_act = range(0, 5.5, length=300)
f_act  = (x2_act .+ 2) ./ (x2_act .+ 1)   # = 1 + 1/(x₂+1)

p2 = plot(x2_act, f_act,
          lw=2.5, color=:royalblue,
          xlabel="x₂  (con x₁ = x₂ + 2, restricción activa)",
          ylabel="f(x₁, x₂)",
          title="f sobre la frontera activa  x₁ = x₂ + 2",
          legend=:bottomright, ylims=(0.85, 2.15), framestyle=:box)
hline!(p2, [1.0], ls=:dot, lw=1.5, color=:gray, label="f → 1  (x₂ → ∞)")
scatter!(p2, [2.0], [f(4.0, 2.0)],
         markersize=10, color=:tomato, markershape=:xcross,
         markerstrokewidth=3, label="(4,2): f = 4/3")
scatter!(p2, [0.0], [f(2.0, 0.0)],
         markersize=12, color=:chartreuse, markershape=:star5,
         label="(2,0): f = 2  (máximo KKT)")
annotate!(p2, 0.25, 1.92, text("Óptimo global aquí", 9, :chartreuse, :left))

# ── Plot 3: Multiplicadores KKT — la contradicción visual ─
μ_de_x1 = 1 ./ (x2_act .+ 1)
μ_de_x2 = (x2_act .+ 2) ./ (x2_act .+ 1).^2

p3 = plot(x2_act, μ_de_x1, lw=2.5, color=:dodgerblue,
          label="μ = 1/(x₂+1)  [de ∂L/∂x₁=0]",
          xlabel="x₂  (con x₁ = x₂+2)",
          ylabel="μ",
          title="Multiplicador KKT sobre la restricción activa\n(las curvas nunca se cruzan → no hay KKT interior)",
          legend=:topright, framestyle=:box)
plot!(p3, x2_act, μ_de_x2, lw=2.5, color=:crimson, ls=:dash,
      label="μ = (x₂+2)/(x₂+1)²  [de ∂L/∂x₂=0]")

# En (4,2): x₂=2 — los dos μ distintos
scatter!(p3, [2.0], [1/3],
         markersize=9, color=:dodgerblue, markershape=:circle,
         label="μ=1/3 en (4,2) — de x₁")
scatter!(p3, [2.0], [4/9],
         markersize=9, color=:crimson, markershape=:circle,
         markerstrokewidth=2, label="μ=4/9 en (4,2) — de x₂")
vline!(p3, [2.0], lw=1.5, ls=:dashdot, color=:gray, label="x₂=2")
annotate!(p3, 2.15, 0.25, text("Conflicto:\nμ≠μ", 9, :darkred, :left))

# En (2,0): x₂=0, la condición [2] sólo requiere ≤0, no =0
scatter!(p3, [0.0], [1.0],
         markersize=12, color=:chartreuse, markershape=:star5,
         label="μ=1 en (2,0): KKT ✓")
annotate!(p3, 0.2, 1.08, text("x₂=0: solo\nnecesita ≤0", 9, :darkgreen, :left))

# ── Plot 4: Superficie 3D ─────────────────────────────────
x1_3d = range(0, 5,   length=70)
x2_3d = range(0, 4.5, length=70)
Z3d   = [x1 - x2 <= 2 ? f(x1, x2) : NaN for x2 in x2_3d, x1 in x1_3d]

p4 = surface(x1_3d, x2_3d, Z3d,
             color=:viridis, alpha=0.82,
             xlabel="x₁", ylabel="x₂", zlabel="f",
             title="Superficie f = x₁/(x₂+1)\n(región factible)",
             camera=(32, 38), legend=:none)
scatter!(p4, [4.0], [2.0], [f(4.0, 2.0)],
         markersize=6, color=:red,   label="(4,2)")
scatter!(p4, [2.0], [0.0], [f(2.0, 0.0)],
         markersize=8, color=:lime,  label="(2,0)★")

# ── Figura final ──────────────────────────────────────────
fig = plot(p1, p2, p3, p4,
           layout=(2, 2),
           size=(1300, 950),
           margin=6Plots.mm,
           plot_title="Problema 12.6-7 — KKT: Maximizar x₁/(x₂+1)")

savefig(fig, "kkt_12_6_7.png")
println("\nGráfica guardada: kkt_12_6_7.png")
display(fig)
