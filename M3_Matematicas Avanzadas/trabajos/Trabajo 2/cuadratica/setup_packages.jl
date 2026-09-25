using Pkg
Pkg.Registry.update()
Pkg.add(["JuMP", "Ipopt", "Plots"])
Pkg.instantiate()
println("Setup complete")
