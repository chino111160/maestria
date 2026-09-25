using Plots, SymEngine

# Definir la variable simbólica
x = symbols("x")

# Definir las funciones del problema
funciones = Dict(
    "a) f(x) = 10x - x²" => (10*x - x^2, [-1, 11], "a_funcion"),
    "b) f(x) = x³ + 6x² + 12x" => (x^3 + 6*x^2 + 12*x, [-8, 2], "b_funcion"),
    "c) f(x) = 2x³ - 3x²" => (2*x^3 - 3*x^2, [-2, 3], "c_funcion"),
    "d) f(x) = x⁴ + x²" => (x^4 + x^2, [-2, 2], "d_funcion"),
    "e) f(x) = x³ + x⁴" => (x^3 + x^4, [-3, 2], "e_funcion")
)

# Configurar backend
gr()

# Crear carpeta para gráficos si no existe
mkpath("graficos")

# Analizar y graficar cada función
for (nombre, (f, rango, archivo)) in funciones
    println("\nCreando gráficos para: $(nombre)")
    
    # Calcular derivadas
    f_prima = diff(f, x)
    f_doble_prima = diff(f_prima, x)
    
    # Crear vector de puntos
    x_vals = range(rango[1], rango[2], length=200)
    
    # Evaluar funciones usando subs
    y_vals = Float64[]
    y_prima_vals = Float64[]
    y_doble_prima_vals = Float64[]
    
    for xv in x_vals
        try
            push!(y_vals, Float64(subs(f, x, xv)))
            push!(y_prima_vals, Float64(subs(f_prima, x, xv)))
            push!(y_doble_prima_vals, Float64(subs(f_doble_prima, x, xv)))
        catch e
            push!(y_vals, NaN)
            push!(y_prima_vals, NaN)
            push!(y_doble_prima_vals, NaN)
        end
    end
    
    # Plot 1: Función original
    plt1 = plot(x_vals, y_vals, 
                linewidth=3, 
                color=:blue,
                label="f(x)",
                legend=:topright,
                xlabel="x",
                ylabel="f(x)",
                title="Función Original: $(nombre)",
                grid=:on,
                gridstyle=:dash)
    
    # Plot 2: Primera derivada
    plt2 = plot(x_vals, y_prima_vals,
                linewidth=3,
                color=:green,
                label="f'(x)",
                legend=:topright,
                xlabel="x",
                ylabel="f'(x)",
                title="Primera Derivada",
                grid=:on,
                gridstyle=:dash)
    hline!([0], label="y=0", linewidth=2, color=:black, linestyle=:dash)
    
    # Plot 3: Segunda derivada
    plt3 = plot(x_vals, y_doble_prima_vals,
                linewidth=3,
                color=:red,
                label="f''(x)",
                legend=:topright,
                xlabel="x",
                ylabel="f''(x)",
                title="Segunda Derivada (Clave: Si > 0 → CONVEXA, Si < 0 → CÓNCAVA)",
                grid=:on,
                gridstyle=:dash)
    hline!([0], label="y=0", linewidth=2, color=:black, linestyle=:dash)
    
    # Combinar plots verticalmente
    plot_final = plot(plt1, plt2, plt3, layout=(3,1), size=(1200, 900))
    
    # Guardar gráfico
    savefig(plot_final, "graficos/$(archivo).png")
    println("✓ Gráfico guardado: graficos/$(archivo).png")
end

println("\n" * "="^80)
println("✓ Todos los gráficos han sido creados en la carpeta 'graficos/'")
println("="^80)
