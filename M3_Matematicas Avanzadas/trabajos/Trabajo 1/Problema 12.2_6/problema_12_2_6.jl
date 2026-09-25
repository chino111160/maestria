using Plots

# ================================================================
# Problema 12.2-6
# Determinar si cada función es convexa, cóncava o ninguna.
#
# Criterio (segunda derivada):
#   f''(x) > 0  para todo x  →  CONVEXA  (curva hacia arriba)
#   f''(x) < 0  para todo x  →  CÓNCAVA  (curva hacia abajo)
#   f''(x) cambia de signo   →  NINGUNA  (tiene punto de inflexión)
# ================================================================

# ── Funciones originales ──────────────────────────────────────
f_a(x) = 10x - x^2
f_b(x) = x^4 + 6x^2 + 12x
f_c(x) = 2x^3 - 3x^2
f_d(x) = x^4 + x^2
f_e(x) = x^3 + x^4

# ── Segundas derivadas (calculadas a mano) ────────────────────
# a)  f'  = 10 - 2x       →  f'' = -2
# b)  f'  = 4x³ + 12x + 12  →  f'' = 12x² + 12
# c)  f'  = 6x² - 6x      →  f'' = 12x - 6
# d)  f'  = 4x³ + 2x      →  f'' = 12x² + 2
# e)  f'  = 3x² + 4x³     →  f'' = 6x + 12x²

f2_a(x) = -2.0
f2_b(x) = 12x^2 + 12
f2_c(x) = 12x - 6
f2_d(x) = 12x^2 + 2
f2_e(x) = 6x + 12x^2    # = 6x(1 + 2x), raíces en x=0 y x=-1/2

# ── Resultados en consola ─────────────────────────────────────
println("=" ^ 60)
println("  Problema 12.2-6: Convexidad y Concavidad de Funciones")
println("=" ^ 60)

datos = [
    ("a) f(x) = 10x - x²",
     "f''(x) = -2",
     "f''(x) = -2 < 0  para todo x",
     "CÓNCAVA"),

    ("b) f(x) = x⁴ + 6x² + 12x",
     "f''(x) = 12x² + 12",
     "f''(x) = 12(x²+1) ≥ 12 > 0  para todo x",
     "CONVEXA"),

    ("c) f(x) = 2x³ - 3x²",
     "f''(x) = 12x - 6",
     "f''(x) < 0 si x < 1/2  y  f''(x) > 0 si x > 1/2  →  cambia signo",
     "NINGUNA (punto de inflexión en x = 1/2)"),

    ("d) f(x) = x⁴ + x²",
     "f''(x) = 12x² + 2",
     "f''(x) = 12x²+2 ≥ 2 > 0  para todo x",
     "CONVEXA"),

    ("e) f(x) = x³ + x⁴",
     "f''(x) = 6x + 12x² = 6x(1 + 2x)",
     "cambia signo en x = 0 y x = -1/2  →  puntos de inflexión",
     "NINGUNA"),
]

for (func, deriv, razon, tipo) in datos
    println("\n  $func")
    println("    $deriv")
    println("    → $razon")
    println("    ★ RESULTADO: $tipo")
end

println("\n" * "=" ^ 60)

# ── Gráficas ──────────────────────────────────────────────────
# Color del título según tipo
color_titulo = Dict(
    "CÓNCAVA"  => :red,
    "CONVEXA"  => :dodgerblue,
    "NINGUNA"  => :darkorange,
)

info = [
    (f_a, f2_a, (-2.0, 12.0),  "a) 10x - x²",      "CÓNCAVA"),
    (f_b, f2_b, (-2.0,  2.0),  "b) x⁴+6x²+12x",    "CONVEXA"),
    (f_c, f2_c, (-1.0,  2.5),  "c) 2x³ - 3x²",      "NINGUNA"),
    (f_d, f2_d, (-2.0,  2.0),  "d) x⁴ + x²",        "CONVEXA"),
    (f_e, f2_e, (-1.5,  1.5),  "e) x³ + x⁴",        "NINGUNA"),
]

subplots = []
for (f, f2, (a, b), nombre, tipo) in info
    x = range(a, b, length=400)

    p = plot(x, f.(x);
        label  = "f(x)",
        lw     = 2.5,
        color  = :steelblue,
        title  = "$nombre\n→ $tipo",
        titlefontcolor = color_titulo[tipo],
        titlefontsize  = 9,
        xlabel = "x",
        ylabel = "y",
        legend = :topleft,
        legendfontsize = 7,
        framestyle = :box,
    )

    plot!(p, x, f2.(x);
        label     = "f''(x)",
        lw        = 2,
        color     = color_titulo[tipo],
        linestyle = :dash,
    )

    hline!(p, [0]; color = :black, lw = 0.8, linestyle = :dot, label = "")

    push!(subplots, p)
end

# Sexto panel: leyenda/resumen
p_leyenda = plot(; framestyle = :none, title = "Resumen", titlefontsize = 10)
annotate!(p_leyenda, 0.5, 0.8, text("● CONVEXA:  f'' > 0 ∀x", :dodgerblue, 10, :center))
annotate!(p_leyenda, 0.5, 0.6, text("● CÓNCAVA:  f'' < 0 ∀x", :red, 10, :center))
annotate!(p_leyenda, 0.5, 0.4, text("● NINGUNA:  f'' cambia signo", :darkorange, 10, :center))
annotate!(p_leyenda, 0.5, 0.15,
    text("a) Cóncava  b) Convexa  c) Ninguna\nd) Convexa  e) Ninguna", :black, 9, :center))
xlims!(p_leyenda, 0, 1); ylims!(p_leyenda, 0, 1)

figura = plot(subplots..., p_leyenda;
    layout     = (2, 3),
    size       = (1300, 800),
    plot_title = "Problema 12.2-6 — Convexidad y Concavidad",
    margin     = 4Plots.mm,
)

savefig(figura, "convexidad_12_2_6.png")
println("  Gráfica guardada: convexidad_12_2_6.png")
