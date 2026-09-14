# Verificar dependencias y dar instrucciones si faltan
function __check_deps__()
    try
        @eval using JuMP, HiGHS
    catch e
        println("Paquetes faltantes: `JuMP` o `HiGHS` no están disponibles en el entorno actual.")
        println("Instálalos ejecutando desde este directorio:")
        println("  julia install_packages.jl")
        println("o ejecuta con el proyecto activado:")
        println("  julia --project=. install_packages.jl")
        rethrow(e)
    end
end

__check_deps__()

# Crear el modelo
model = Model(HiGHS.Optimizer)

# Variables binarias
@variable(model, x1, Bin)  # Fábrica Los Ángeles
@variable(model, x2, Bin)  # Fábrica San Francisco
@variable(model, x3, Bin)  # Almacén Los Ángeles
@variable(model, x4, Bin)  # Almacén San Francisco

# Función objetivo
@objective(model, Max,
    9x1 + 5x2 + 6x3 + 4x4
)

# Restricción de capital
@constraint(model,
    6x1 + 3x2 + 5x3 + 2x4 <= 10
)

# Solo un almacén
@constraint(model,
    x3 + x4 <= 1
)

# Resolver el modelo
optimize!(model)

# Mostrar resultados
println("Estado: ", termination_status(model))
println()

println("Solución óptima:")
println("Fábrica Los Ángeles (x1): ", value(x1))
println("Fábrica San Francisco (x2): ", value(x2))
println("Almacén Los Ángeles (x3): ", value(x3))
println("Almacén San Francisco (x4): ", value(x4))

println()
println("Valor óptimo Z = ", objective_value(model))