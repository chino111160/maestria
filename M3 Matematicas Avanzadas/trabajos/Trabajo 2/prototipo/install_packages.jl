using Pkg
Pkg.activate(".")
Pkg.Registry.update()
Pkg.add(["JuMP", "HiGHS"])
Pkg.instantiate()