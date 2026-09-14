# ================================================================
# Problema 12.5-5 — Método de Búsqueda del Gradiente
# Maximizar f(x₁,x₂) = 4x₁ + 2x₂ + x₁² - x₁⁴ - 2x₁x₂ - x₂²
# Punto inicial: (x₁, x₂) = (0, 0)
# t* por bisección: 2 iteraciones, cotas t=0, t_up=1
# ================================================================

using Plots
using ForwardDiff

gr()

# ── Función objetivo ─────────────────────────────────────────────
f(x) = 4x[1] + 2x[2] + x[1]^2 - x[1]^4 - 2x[1]*x[2] - x[2]^2

# ── Gradiente automático ─────────────────────────────────────────
∇f(x) = ForwardDiff.gradient(f, x)

function main()

    # ════════════════════════════════════════════════════════════
    # PASO 1: Gradiente en el punto inicial
    # ════════════════════════════════════════════════════════════
    x0   = [0.0, 0.0]
    grad = ∇f(x0)   # = [4.0, 2.0]

    println("="^62)
    println("  PROBLEMA 12.5-5 — Método de Búsqueda del Gradiente")
    println("="^62)
    println("\n┌─ PASO 1: Calcular el gradiente ─────────────────────────┐")
    println("   Punto inicial  x⁰ = $x0")
    println("   f(x⁰)          = $(f(x0))")
    println()
    println("   ∂f/∂x₁ = 4 + 2x₁ - 4x₁³ - 2x₂")
    println("   ∂f/∂x₂ = 2 - 2x₁ - 2x₂")
    println()
    println("   ∇f(x⁰) = $grad  ← dirección de ascenso máximo")
    println("└─────────────────────────────────────────────────────────┘")

    # ════════════════════════════════════════════════════════════
    # PASO 2: Línea de búsqueda  x(t) = x⁰ + t·∇f(x⁰) = (4t, 2t)
    # ════════════════════════════════════════════════════════════
    g(t)  = f(x0 .+ t .* grad)
    dg(t) = ForwardDiff.derivative(g, t)

    println("\n┌─ PASO 2: Línea de búsqueda ─────────────────────────────┐")
    println("   x(t) = x⁰ + t·∇f(x⁰) = (4t, 2t)")
    println("   g(t) = f(4t, 2t) = 20t − 4t² − 256t⁴")
    println("   g′(t) = 20 − 8t − 1024t³")
    println("└─────────────────────────────────────────────────────────┘")

    # ════════════════════════════════════════════════════════════
    # PASO 3: Bisección (2 iteraciones) — buscar g′(t*) = 0
    # ════════════════════════════════════════════════════════════
    println("\n┌─ PASO 3: Bisección (2 iteraciones) ─────────────────────┐")

    t_low = 0.0
    t_up  = 1.0

    println("   Cotas iniciales:  t_low = $t_low,  t_up = $t_up")
    println("   g′($t_low) = $(dg(t_low))")
    println("   g′($t_up)  = $(dg(t_up))")
    println()

    bisect_tmid = Float64[]

    for k in 1:2
        t_mid  = (t_low + t_up) / 2
        dg_mid = dg(t_mid)
        push!(bisect_tmid, t_mid)

        println("   ── Iteración $k ──────────────────────────────────────")
        println("      t_mid  = ($t_low + $t_up)/2 = $t_mid")
        println("      g′($t_mid) = $(round(dg_mid, digits=4))")

        if dg_mid > 0
            t_low = t_mid
            println("      g′ > 0  →  nueva cota inferior = $t_low")
        else
            t_up = t_mid
            println("      g′ ≤ 0  →  nueva cota superior = $t_up")
        end
        println("      Intervalo: [$t_low, $t_up]")
        println()
    end

    t_star = (t_low + t_up) / 2
    println("   t* ≈ ($t_low + $t_up)/2 = $t_star")
    println("└─────────────────────────────────────────────────────────┘")

    # ════════════════════════════════════════════════════════════
    # PASO 4: Nuevo punto x¹ = x⁰ + t*·∇f(x⁰)
    # ════════════════════════════════════════════════════════════
    x1 = x0 .+ t_star .* grad

    println("\n┌─ RESULTADO DE LA ITERACIÓN ─────────────────────────────┐")
    println("   x¹ = x⁰ + t*·∇f(x⁰)")
    println("   x¹ = $x0 + $t_star × $grad = $(x1)")
    println()
    println("   f(x⁰) = $(f(x0))")
    println("   f(x¹) = $(round(f(x1), digits=6))")
    println("   Mejora Δf = $(round(f(x1) - f(x0), digits=6))")
    println("└─────────────────────────────────────────────────────────┘")

    # ════════════════════════════════════════════════════════════
    # GRÁFICOS
    # ════════════════════════════════════════════════════════════
    t_vec = range(0.0, 1.0, length=400)

    # ── Gráfico 1: g(t) ──────────────────────────────────────
    p1 = plot(t_vec, g.(t_vec),
        xlabel="t", ylabel="g(t)",
        title="g(t) = f(x⁰ + t·∇f)\n= 20t − 4t² − 256t⁴",
        lw=2.5, color=:royalblue, label="g(t)", legend=:topright,
        framestyle=:box)
    scatter!(p1, bisect_tmid, g.(bisect_tmid),
        color=[:darkorange, :green], markersize=9,
        label=["Iter 1: t=0.5" "Iter 2: t=0.25"])
    vline!(p1, [t_star], color=:crimson, linestyle=:dash, lw=2,
        label="t*≈$t_star")
    scatter!(p1, [t_star], [g(t_star)],
        color=:crimson, markersize=11, markershape=:star5,
        label="g(t*)=$(round(g(t_star), digits=3))")

    # ── Gráfico 2: g′(t) ─────────────────────────────────────
    p2 = plot(t_vec, dg.(t_vec),
        xlabel="t", ylabel="g′(t)",
        title="g′(t) = 20 − 8t − 1024t³\n(bisección busca g′(t)=0)",
        lw=2.5, color=:purple, label="g′(t)", legend=:topright,
        framestyle=:box)
    hline!(p2, [0.0], color=:black, lw=1.5, linestyle=:dot, label="g′=0")
    scatter!(p2, [bisect_tmid[1]], [dg(bisect_tmid[1])],
        color=:darkorange, markersize=9,
        label="Iter 1 (t=0.5): g′=$(round(dg(0.5), digits=1))")
    scatter!(p2, [bisect_tmid[2]], [dg(bisect_tmid[2])],
        color=:green, markersize=9,
        label="Iter 2 (t=0.25): g′=$(round(dg(0.25), digits=1))")
    vline!(p2, [t_star], color=:crimson, linestyle=:dash, lw=2,
        label="t*≈$t_star")

    # ── Gráfico 3: Curvas de nivel ────────────────────────────
    x1r = range(-1.0, 2.5, length=300)
    x2r = range(-1.0, 2.0, length=300)
    Z   = [f([xi, xj]) for xj in x2r, xi in x1r]

    p3 = contourf(x1r, x2r, Z,
        levels=25, c=:viridis,
        xlabel="x₁", ylabel="x₂",
        title="Curvas de nivel f(x₁,x₂)\n+ dirección del gradiente",
        colorbar_title="f(x)", framestyle=:box)
    t_line = range(0.0, 0.45, length=100)
    plot!(p3, t_line .* grad[1], t_line .* grad[2],
        color=:white, lw=2.5, linestyle=:dash, label="Dirección ∇f")
    norm_g = sqrt(grad[1]^2 + grad[2]^2)
    plot!(p3, [x0[1], x0[1] + 0.4*grad[1]/norm_g],
              [x0[2], x0[2] + 0.4*grad[2]/norm_g],
        arrow=(:arrow, 0.3), color=:white, lw=3, label="")
    scatter!(p3, [x0[1]], [x0[2]],
        color=:red, markersize=12, markershape=:circle,
        label="x⁰=(0,0)  f=$(f(x0))")
    scatter!(p3, [x1[1]], [x1[2]],
        color=:yellow, markersize=12, markershape=:star5,
        label="x¹=$(round.(x1, digits=2))  f=$(round(f(x1), digits=2))")

    # ── Gráfico 4: Superficie 3D ──────────────────────────────
    p4 = surface(x1r, x2r, Z,
        xlabel="x₁", ylabel="x₂", zlabel="f(x)",
        title="Superficie f(x₁,x₂)",
        c=:viridis, alpha=0.85, legend=false,
        camera=(40, 35))
    scatter!(p4, [x0[1]], [x0[2]], [f(x0)],
        color=:red, markersize=5)
    scatter!(p4, [x1[1]], [x1[2]], [f(x1)],
        color=:yellow, markersize=5)

    # ── Combinar ─────────────────────────────────────────────
    fig = plot(p1, p2, p3, p4,
        layout     = (2, 2),
        size       = (1200, 900),
        plot_title = "Problema 12.5-5 — Búsqueda del Gradiente",
        margin     = 5Plots.mm)

    savefig(fig, "gradiente_12_5_5.png")
    println("\n✓ Gráfico guardado: gradiente_12_5_5.png")
    display(fig)
end

main()
