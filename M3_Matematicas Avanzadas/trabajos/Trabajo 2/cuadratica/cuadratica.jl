using JuMP, Ipopt, Plots, LinearAlgebra

# Modelo
model = Model(Ipopt.Optimizer)

# Variables
@variable(model, x1 >= 0)
@variable(model, x2 >= 0)

# Restricciones
@constraint(model, 2x1 + x2 <= 6)
@constraint(model, x1 - 4x2 <= 0)

# Función objetivo cuadrática: 0.5*x'*Q*x + c'*x
Q = [2 -2; -2 4]
c = [-4, 0]

@objective(model, Min, 0.5 * (Q[1,1]*x1^2 + (Q[1,2]+Q[2,1])*x1*x2 + Q[2,2]*x2^2) + c[1]*x1 + c[2]*x2)

# Resolver
optimize!(model)

# Resultados
x1_sol = value(x1)
x2_sol = value(x2)
f_sol = objective_value(model)

println("x1* = ", x1_sol)
println("x2* = ", x2_sol)
println("f_min = ", f_sol)

# Comparación con solución teórica
println("Error relativo x1: ", abs(x1_sol - 32/13)/(32/13)*100, "%")
println("Error relativo x2: ", abs(x2_sol - 14/13)/(14/13)*100, "%")
# Región factible
x = 0:0.05:4
y = 0:0.05:3

# Restricciones
rest1(x) = 6 .- 2x
rest2(x) = x/4

plot(xlim=(0,4), ylim=(0,3), legend=:topleft, xlabel="x1", ylabel="x2", title="Conjunto factible")

# Rellenar región factible
for i in 1:length(x)
    for j in 1:length(y)
        if (2x[i] + y[j] <= 6) && (x[i] - 4y[j] <= 0) && (y[j] >= 0)
            scatter!([x[i]], [y[j]], color=:lightblue, markersize=1, label="")
        end
    end
end

# Líneas de restricción
plot!(x, rest1, linewidth=2, label="2x1 + x2 = 6", color=:red)
plot!(x, rest2, linewidth=2, label="x1 - 4x2 = 0", color=:green)
plot!([0,0], [0,3], linewidth=2, label="x1 = 0", color=:black, linestyle=:dash)
plot!([0,4], [0,0], linewidth=2, label="x2 = 0", color=:black, linestyle=:dash)

# Punto óptimo
scatter!([x1_sol], [x2_sol], label="Óptimo (x1*, x2*)", color=:red, markersize=6)

savefig("region_factible.png")  # Guardar gráfico