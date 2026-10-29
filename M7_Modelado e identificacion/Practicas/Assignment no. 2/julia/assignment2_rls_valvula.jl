# Assignment no. 2 (item 4) - Minimos cuadrados RECURSIVOS (RLS) sobre la valvula
# Misma logica que matlab/assignment2_rls_valvula.m. Solo biblioteca estandar; escribe CSV en ./datos/
# (las figuras de esta parte las produce el script de MATLAB).
#   y_k = a1*y_{k-1} + b1*u_{k-1-d} + c        RLS con factor de olvido lambda y P0 inicial grande

using DelimitedFiles, LinearAlgebra, Printf

M = readdlm(joinpath("data", "valveProp.csv"), ',', Float64; skipstart=1)
u, q, x = M[:, 1], M[:, 2], M[:, 3]
N = length(u)

function rls(Phi, Y, lambda, P0)
    n = size(Phi, 2); Nn = size(Phi, 1)
    th = zeros(n); P = P0 * Matrix{Float64}(I, n, n)
    TH = zeros(Nn, n); E = zeros(Nn)
    for k in 1:Nn
        phi = Phi[k, :]
        E[k] = Y[k] - dot(phi, th)
        K = P * phi / (lambda + dot(phi, P * phi))
        th = th + K * E[k]
        P = (P - K * phi' * P) / lambda
        TH[k, :] = th
    end
    return TH, E
end

sal = [("Posicion x", x, 1), ("Flujo q", q, 5)]
mkpath("datos")
@printf("%-12s %-8s %-9s %-9s %-9s | %-9s %-9s %-9s | %s\n", "salida", "lambda", "a1", "b1", "c", "dif a1", "dif b1", "dif c", "RMS error 1 paso")
for (nombre, y, d) in sal
    km = d + 2; rows = km:N
    Phi = hcat(y[rows .- 1], u[rows .- 1 .- d], ones(length(rows)))
    Y = y[rows]
    th_ls = Phi \ Y
    @printf("%-12s %-8s %-9.5f %-9.5f %-9.5f | LS de lote con los %d datos\n", nombre, "LS", th_ls..., length(Y))
    for lam in (1.0, 0.98)
        TH, E = rls(Phi, Y, lam, 1e3)
        thF = TH[end, :]
        @printf("%-12s %-8g %-9.5f %-9.5f %-9.5f | %-9.1e %-9.1e %-9.1e | %.4f\n", nombre, lam, thF..., abs.(thF .- th_ls)..., sqrt(sum(E .^ 2) / length(E)))
        writedlm(joinpath("datos", "rls_" * replace(nombre, " " => "_") * "_lambda" * string(lam) * ".csv"), hcat(collect(rows), TH, E), ',')
    end
    println()
end
println("Diferencia RLS(lambda=1) - LS en la posicion segun P0:")
y = x; d = 1; rows = (d + 2):N
Phi = hcat(y[rows .- 1], u[rows .- 1 .- d], ones(length(rows))); Y = y[rows]; th_ls = Phi \ Y
for P0 in (1.0, 1e2, 1e4, 1e6)
    TH, _ = rls(Phi, Y, 1.0, P0)
    @printf("  P0 = %-8g  max |dif| = %.2e\n", P0, maximum(abs.(TH[end, :] .- th_ls)))
end
