using Plots
gr()

# Ejercicio: Minimizar Z = x1^4 + 2 x2^2 sujeto a x1^2 + x2^2 >= 2

println("=== Solución analítica ===")
# Definición: sobre la frontera r^2 = 2 (porque la región es complementaria del disco)
# Sea t = x1^2, entonces x2^2 = 2 - t, con 0 <= t <= 2.
# Z = t^2 + 2(2 - t) = t^2 - 2t + 4 = (t-1)^2 + 3, mínimo en t = 1.

t_min = 1.0
println("t_min (x1^2) = ", t_min)
solutions = [(1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0)]
obj(x1, x2) = x1^4 + 2*x2^2
for (x1, x2) in solutions
    println("x = (", x1, ", ", x2, ") -> Z = ", obj(x1, x2))
end
println("Minimum Z = 3 at points with |x1|=|x2|=1")

println("\n=== Verificación numérica (sobre la frontera r = √2) ===")
r = sqrt(2.0)
fθ(θ) = (r*cos(θ))^4 + 2*(r*sin(θ))^2
thetas = range(0, 2*pi, length=2001)
vals = [fθ(θ) for θ in thetas]
idx = argmin(vals)
θmin = thetas[idx]
println("θ_min = ", θmin)
println("x_min (num) = (", r*cos(θmin), ", ", r*sin(θmin), ")")
println("Z_min (num) = ", vals[idx])

println("\n=== Generando gráficas ===")
# Grid para graficar contornos y región factible
xs = range(-2.5, 2.5, length=400)
ys = xs
Zmat = [x^4 + 2*y^2 for x in xs, y in ys]
mask = [ (x^2 + y^2 >= 2.0) for x in xs, y in ys ]
Zmasked = copy(Zmat)
for i in 1:length(xs), j in 1:length(ys)
    if !mask[i,j]
        Zmasked[i,j] = NaN
    end
end

using LaTeXStrings

# Construir la figura con argumentos explícitos de palabra clave
# Plot con paleta y mayor resolución
p = contour(xs, ys, Zmat'; levels=30, c=:viridis,
            title = "Contornos de Z y región factible",
            xlabel = L"x_1",
            ylabel = L"x_2",
            legend = :topright,
            linewidth = 0.8,
            framestyle = :box,
            grid = true,
            size = (2000, 1500))

contour!(xs, ys, Zmasked'; levels=30, fill=true, alpha=0.55, c=:viridis, label="Región factible")
# Dibujar la frontera r = √2
θ = range(0, 2*pi, length=600)
# Dibujar la frontera como texto simple (evitar escapes LaTeX complejos)
plot!(r*cos.(θ), r*sin.(θ); lc=:black, lw=2, label="Frontera r=√2")
# Marcar los mínimos analíticos
scatter!([1.0, -1.0, 1.0, -1.0], [1.0, 1.0, -1.0, -1.0]; markersize=10, markercolor=:red, label="Mínimos (±1,±1)")

# Anotar el valor mínimo cerca de un punto para mayor claridad
annotate!(1.05, 1.05, text("Z = 3", :red, 14))
annotate!(1.05, -0.95, text("Z = 3", :red, 14))
annotate!(-0.95, 1.05, text("Z = 3", :red, 14))
annotate!(-0.95, -0.95, text("Z = 3", :red, 14))

# Guardar en varios formatos (PNG tendrá mayor tamaño definido arriba)
savefig(p, "solution_plot.png")
savefig(p, "solution_plot.pdf")
savefig(p, "solution_plot.svg")
println("Gráficos guardados: solution_plot.png, solution_plot.pdf, solution_plot.svg")

println("\nNota: la región factible (x1^2 + x2^2 >= 2) no es convexa. Si tomas dos puntos exteriores al disco, su punto medio puede quedar dentro del disco.")
