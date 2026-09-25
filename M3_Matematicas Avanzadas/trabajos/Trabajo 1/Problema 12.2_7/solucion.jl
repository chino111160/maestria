using Plots, SymEngine

# Definir la variable simbólica
x = symbols("x")

# Definir las funciones del problema
funciones = Dict(
    "a) f(x) = 10x - x²" => 10*x - x^2,
    "b) f(x) = x³ + 6x² + 12x" => x^3 + 6*x^2 + 12*x,
    "c) f(x) = 2x³ - 3x²" => 2*x^3 - 3*x^2,
    "d) f(x) = x⁴ + x²" => x^4 + x^2,
    "e) f(x) = x³ + x⁴" => x^3 + x^4
)

println("="^80)
println("ANÁLISIS DE CONVEXIDAD/CONCAVIDAD - Problema 12.2-6")
println("="^80)

# Analizar cada función
resultados = []

for (nombre, f) in funciones
    println("\n$(nombre)")
    println("-"^80)
    
    # Calcular primera derivada
    f_prima = diff(f, x)
    println("f'(x) = $(f_prima)")
    
    # Calcular segunda derivada
    f_doble_prima = diff(f_prima, x)
    println("f''(x) = $(f_doble_prima)")
    
    # Determinar convexidad analizando f''(x)
    println("\nAnálisis:")
    
    # Casos especiales
    if f_doble_prima == 0
        tipo = "LINEAL (convexa y cóncava a la vez)"
    else
        # Convertir a String para análisis
        str_doble_prima = string(f_doble_prima)
        
        # Probar si es un número positivo o negativo constante
        try
            val_const = Float64(f_doble_prima)
            if val_const > 0
                tipo = "CONVEXA (f''(x) = $(f_doble_prima) > 0 siempre)"
            elseif val_const < 0
                tipo = "CÓNCAVA (f''(x) = $(f_doble_prima) < 0 siempre)"
            else
                tipo = "LINEAL (f''(x) = 0)"
            end
        catch
            # Para funciones más complejas, probar algunos puntos
            puntos_prueba = [-10.0, -5.0, -1.0, 0.0, 1.0, 5.0, 10.0]
            valores = Float64[]
            
            for pt in puntos_prueba
                try
                    # Usar subs para evaluar
                    val_subs = subs(f_doble_prima, x, pt)
                    val_float = Float64(val_subs)
                    push!(valores, val_float)
                catch
                    nothing
                end
            end
            
            if length(valores) > 0
                if all(v >= -1e-10 for v in valores)
                    tipo = "CONVEXA (f''(x) ≥ 0 en el dominio analizado)"
                elseif all(v <= 1e-10 for v in valores)
                    tipo = "CÓNCAVA (f''(x) ≤ 0 en el dominio analizado)"
                else
                    tipo = "NINGUNA (f''(x) cambia de signo)"
                end
            else
                tipo = "No determinado"
            end
        end
    end
    
    println("Conclusión: $(tipo)")
    push!(resultados, (nombre, f, f_doble_prima, tipo))
end

println("\n" * "="^80)
println("RESUMEN FINAL")
println("="^80)
for (nombre, _, _, tipo) in resultados
    println("$(nombre) → $(tipo)")
end
