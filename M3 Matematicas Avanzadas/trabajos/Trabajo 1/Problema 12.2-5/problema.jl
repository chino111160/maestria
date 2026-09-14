# =====================================================================
#  Ejercicio 12.2-5  (Cap. 6 — Programación No Lineal)
#
#  f(x) = 240x - 300x² + 10x³
#
#  a) Encontrar máximos y mínimos LOCALES usando f' y f''.
#  b) Demostrar que NO hay máximos ni mínimos GLOBALES porque f no
#     es acotada en ambas direcciones.
#
#  Aplicando la teoría del cap. 6:
#     • Sección 6.3 — Optimización no restringida de una variable.
#     • Condición necesaria de primer orden:  f'(x*) = 0.
#     • Clasificación con f'': cóncava ⇒ máx;  convexa ⇒ mín.
#     • Para óptimo GLOBAL se requiere concavidad/convexidad
#       en TODO el dominio (slide 12).
#
#  Requisitos:  julia> ] add ForwardDiff Plots Roots
# =====================================================================

using ForwardDiff, Plots, Roots
gr()

# Función y sus derivadas (con diferenciación automática)
f(x)   = 240x - 300x^2 + 10x^3
fp(x)  = ForwardDiff.derivative(f,  x)
fpp(x) = ForwardDiff.derivative(fp, x)

# ---------------------------------------------------------------------
# PASO 1 — Aplicar condición necesaria de primer orden: f'(x*) = 0
# ---------------------------------------------------------------------
# Los ceros de f' se obtienen resolviendo  30x² - 600x + 240 = 0,
# es decir  x² - 20x + 8 = 0  →  x = 10 ± 2√23.
x1 = 10 - 2*sqrt(23)
x2 = 10 + 2*sqrt(23)

# Verificación numérica con Roots.jl
ceros = find_zeros(fp, -10, 30)

println("="^60)
println(" PASO 1 — Condición necesaria f'(x*) = 0")
println("="^60)
println("  Ecuación:  30x² - 600x + 240 = 0")
println("  Soluciones (analítico):  x = 10 ± 2√23")
println("    x₁ = 10 - 2√23 ≈ $(round(x1, digits=4))")
println("    x₂ = 10 + 2√23 ≈ $(round(x2, digits=4))")
println("  Soluciones (numérico):   $(round.(ceros, digits=4))")

# ---------------------------------------------------------------------
# PASO 2 — Clasificar con la segunda derivada
# ---------------------------------------------------------------------
println("\n", "="^60)
println(" PASO 2 — Clasificación con f''")
println("="^60)
for (i, xc) in enumerate(ceros)
    tipo = fpp(xc) < 0 ? "MÁXIMO local (f'' < 0, cóncava)" :
           fpp(xc) > 0 ? "MÍNIMO local (f'' > 0, convexa)" : "PUNTO SILLA"
    println("  x_$i ≈ $(round(xc, digits=4))  →  f = $(round(f(xc), digits=2))  ",
            "  f'' = $(round(fpp(xc), digits=2))  →  $tipo")
end

# ---------------------------------------------------------------------
# PASO 3 — Verificar concavidad/convexidad GLOBALES
# ---------------------------------------------------------------------
# f''(x) = 60x - 600 cambia de signo en x = 10
println("\n", "="^60)
println(" PASO 3 — Concavidad/Convexidad globales")
println("="^60)
println("  f''(x) = 60x - 600 = 60(x - 10)")
println("    Para x < 10  ⇒  f'' < 0  →  f es CÓNCAVA")
println("    Para x > 10  ⇒  f'' > 0  →  f es CONVEXA")
println("  → f NO es ni cóncava ni convexa en todo ℝ.")
println("  → Por el slide 12 del cap. 6, los óptimos locales NO son globales.")

# ---------------------------------------------------------------------
# PASO 4 — Demostrar no acotación
# ---------------------------------------------------------------------
println("\n", "="^60)
println(" PASO 4 — No acotación (inciso b)")
println("="^60)
xs_lejos = [-100, -50, -10, 30, 50, 100]
for x in xs_lejos
    println("  f($x) = $(f(x))   f'($x) = $(fp(x))")
end
println("\n  → lim x→+∞ f(x) = +∞   ⇒  NO hay máximo global")
println("  → lim x→-∞ f(x) = -∞   ⇒  NO hay mínimo global")
println("  → f es no acotada superior e inferiormente.")

# ---------------------------------------------------------------------
# PASO 5 — Gráficas
# ---------------------------------------------------------------------
carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

xs = range(-5, 25, length=600)

p_f   = plot(xs, f.(xs),   lw=2, color=:steelblue,
             title="f(x) = 240x − 300x² + 10x³", xlabel="x", ylabel="f(x)",
             legend=false)
scatter!(p_f, [x1, x2], [f(x1), f(x2)], ms=8, color=[:seagreen, :tomato])

p_fp  = plot(xs, fp.(xs),  lw=2, color=:tomato,
             title="f'(x)", xlabel="x", ylabel="f'(x)", legend=false)
hline!(p_fp, [0], color=:black, lw=0.8)
scatter!(p_fp, [x1, x2], [0, 0], ms=8, color=[:seagreen, :tomato])

p_fpp = plot(xs, fpp.(xs), lw=2, color=:purple,
             title="f''(x)", xlabel="x", ylabel="f''(x)", legend=false)
hline!(p_fpp, [0], color=:black, lw=0.8)
vline!(p_fpp, [10], color=:gray, ls=:dash, alpha=0.5)
scatter!(p_fpp, [x1, x2], [fpp(x1), fpp(x2)], ms=8, color=[:seagreen, :tomato])

P = plot(p_f, p_fp, p_fpp, layout=(3,1), size=(900, 900))
savefig(P, joinpath(carpeta, "cap6_julia.png"))
display(P)

println("\n✓ Gráfica guardada en: $(abspath(joinpath(carpeta, "cap6_julia.png")))")