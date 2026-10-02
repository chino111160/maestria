# Ejecuta los cuatro scripts en orden y genera todas las figuras en figs/
using Pkg
Pkg.activate(joinpath(@__DIR__, ".."))

for archivo in ("01_datos.jl", "02_identificacion_flujo.jl",
                "03_validacion_flujo.jl", "04_posicion_y_control.jl")
    println("\n\n" * "="^78)
    println("  Ejecutando ", archivo)
    println("="^78)
    include(joinpath(@__DIR__, archivo))
end

println("\n\nListo. Revisa la carpeta figs/.")
