using Plots
using Printf

# ============================================================
#  Problema 12.4-1: Maximizar f(x) = x³ + 2x - 2x² - 0.25x⁴
# ============================================================

f(x)   =  x^3 + 2x - 2x^2 - 0.25x^4
df(x)  =  3x^2 + 2 - 4x - x^3        # f'(x): raíz = óptimo
d2f(x) =  6x - 4 - 3x^2              # f''(x): para Newton

# ─────────────────────────────────────────────────────────────
#  PARTE a) Bisección sobre f'(x) = 0
#  xL=0, xU=2.4, ε=0.04
# ─────────────────────────────────────────────────────────────
function biseccion(xL, xU, ε)
    iteraciones = []
    iter = 0

    while (xU - xL) > ε
        iter += 1
        xM = (xL + xU) / 2.0
        push!(iteraciones, (iter=iter, xL=xL, xU=xU, xM=xM,
                            dfxL=df(xL), dfxM=df(xM), fxM=f(xM),
                            ea=(xU - xL)))
        if df(xL) * df(xM) < 0
            xU = xM
        else
            xL = xM
        end
    end

    xM_final = (xL + xU) / 2.0
    push!(iteraciones, (iter=iter+1, xL=xL, xU=xU, xM=xM_final,
                        dfxL=df(xL), dfxM=df(xM_final), fxM=f(xM_final),
                        ea=(xU - xL)))
    return iteraciones
end

# ─────────────────────────────────────────────────────────────
#  PARTE b) Newton sobre f'(x) = 0
#  x₁=1.2, ε=0.001
# ─────────────────────────────────────────────────────────────
function newton_optim(x1, ε)
    iteraciones = []
    x = x1
    iter = 0

    while abs(df(x)) > ε
        iter += 1
        x_nuevo = x - df(x) / d2f(x)
        ea = abs((x_nuevo - x) / x_nuevo) * 100
        push!(iteraciones, (iter=iter, x=x, dfx=df(x), d2fx=d2f(x),
                            x_nuevo=x_nuevo, ea=ea))
        x = x_nuevo
    end

    push!(iteraciones, (iter=iter+1, x=x, dfx=df(x), d2fx=d2f(x),
                        x_nuevo=x, ea=0.0))
    return iteraciones
end

# ─────────────────────────────────────────────────────────────
#  Ejecutar
# ─────────────────────────────────────────────────────────────
iters_bis = biseccion(0.0, 2.4, 0.04)
iters_new = newton_optim(1.2, 0.001)

# ─────────────────────────────────────────────────────────────
#  Tabla Bisección
# ─────────────────────────────────────────────────────────────
println("=" ^ 75)
println("PARTE a) BISECCIÓN  (xL=0, xU=2.4, ε=0.04)")
println("=" ^ 75)
println(@sprintf("%-5s %-8s %-8s %-8s %-10s %-10s %-10s %-8s",
        "Iter","xL","xU","xM","f'(xL)","f'(xM)","f(xM)","xU-xL"))
println("-" ^ 75)
for r in iters_bis
    println(@sprintf("%-5d %-8.4f %-8.4f %-8.4f %-10.5f %-10.5f %-10.5f %-8.4f",
            r.iter, r.xL, r.xU, r.xM, r.dfxL, r.dfxM, r.fxM, r.ea))
end
xopt_bis = iters_bis[end].xM
println("=" ^ 75)
println("Resultado Bisección: x* ≈ $(round(xopt_bis, digits=4)),  f(x*) ≈ $(round(f(xopt_bis), digits=4))")

# ─────────────────────────────────────────────────────────────
#  Tabla Newton
# ─────────────────────────────────────────────────────────────
println()
println("=" ^ 65)
println("PARTE b) NEWTON  (x₁=1.2, ε=0.001)")
println("=" ^ 65)
println(@sprintf("%-5s %-10s %-10s %-10s %-10s %-8s",
        "Iter","x","f'(x)","f''(x)","x_nuevo","ea(%)"))
println("-" ^ 65)
for r in iters_new
    println(@sprintf("%-5d %-10.6f %-10.6f %-10.6f %-10.6f %-8.4f",
            r.iter, r.x, r.dfx, r.d2fx, r.x_nuevo, r.ea))
end
xopt_new = iters_new[end].x
println("=" ^ 65)
println("Resultado Newton: x* ≈ $(round(xopt_new, digits=6)),  f(x*) ≈ $(round(f(xopt_new), digits=6))")

# ─────────────────────────────────────────────────────────────
#  GRÁFICOS
# ─────────────────────────────────────────────────────────────
xs = range(-0.5, 3.0, length=400)

# Gráfico 1: f(x) con el máximo
p1 = plot(xs, f.(xs),
    label="f(x) = x³+2x−2x²−0.25x⁴",
    linewidth=2, color=:royalblue,
    xlabel="x", ylabel="f(x)",
    title="Función objetivo",
    legend=:topleft, grid=true)
hline!([0], color=:black, linewidth=0.5, label="")
vline!([xopt_new], color=:red, linestyle=:dash, linewidth=1.5,
    label="x* ≈ $(round(xopt_new, digits=4))")
scatter!([xopt_new], [f(xopt_new)],
    color=:red, markersize=8,
    label="Máximo ≈ $(round(f(xopt_new), digits=4))")

# Gráfico 2: f'(x) con la raíz y puntos de bisección
p2 = plot(xs, df.(xs),
    label="f'(x) = 3x²+2−4x−x³",
    linewidth=2, color=:darkorange,
    xlabel="x", ylabel="f'(x)",
    title="Derivada f'(x) = 0 → óptimo",
    legend=:topright, grid=true)
hline!([0], color=:black, linewidth=1, label="f'(x)=0")
xMs_bis = [r.xM for r in iters_bis]
scatter!(xMs_bis, df.(xMs_bis),
    color=:green, markersize=5, markershape=:diamond,
    label="Iteraciones bisección")
scatter!([xopt_new], [df(xopt_new)],
    color=:red, markersize=8,
    label="Raíz x* ≈ $(round(xopt_new, digits=4))")

# Gráfico 3: convergencia bisección
iters_num = [r.iter for r in iters_bis]
eas_bis   = [r.ea  for r in iters_bis]
p3 = plot(iters_num, eas_bis,
    marker=:circle, linewidth=2, color=:forestgreen,
    xlabel="Iteración", ylabel="xU − xL",
    title="Bisección: reducción del intervalo",
    label="xU − xL", grid=true)
hline!([0.04], color=:red, linestyle=:dash, label="ε = 0.04")

# Gráfico 4: convergencia Newton
iters_n = [r.iter for r in iters_new[1:end-1]]
eas_new  = [r.ea  for r in iters_new[1:end-1]]
p4 = plot(iters_n, eas_new,
    marker=:circle, linewidth=2, color=:purple,
    xlabel="Iteración", ylabel="Error relativo (%)",
    title="Newton: convergencia",
    label="|ea| %", grid=true)

# Panel combinado
fig = plot(p1, p2, p3, p4, layout=(2,2), size=(1000, 700),
    plot_title="Problema 12.4-1: Maximización por Bisección y Newton")

savefig(fig, "optimizacion_12_4_1.png")
println("\nGráfico guardado: optimizacion_12_4_1.png")
display(fig)
