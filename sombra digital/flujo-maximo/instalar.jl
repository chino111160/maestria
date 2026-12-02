"""
instalar.jl — Instala todas las dependencias necesarias
========================================================
Ejecutar UNA SOLA VEZ antes de correr los ejemplos:

    julia instalar.jl
"""

using Pkg

println("Instalando dependencias para ford-fulkerson...")
Pkg.activate("ford-fulkerson")
Pkg.instantiate()

println("\nInstalando dependencias para edmonds-karp...")
Pkg.activate("edmonds-karp")
Pkg.instantiate()

println("\nInstalando dependencias para red-propia...")
Pkg.activate("red-propia")
Pkg.instantiate()

println("\n✓ Todas las dependencias instaladas correctamente.")
println("""
Para ejecutar:
  cd ford-fulkerson  &&  julia --project=. ejemplo1.jl
  cd edmonds-karp    &&  julia --project=. ejemplo1.jl
  cd red-propia      &&  julia --project=. mi_red.jl
""")
