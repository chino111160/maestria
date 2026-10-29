# Experimento: ¿qué pasa si al ARX de segundo orden de la posición se le quita el término de velocidad?
# Segundo orden:  x(k) = a1 x(k-1) + a2 x(k-2) + b1 u(k-1) + b2 u(k-2) + c
#              =  (a1+a2) x(k-1) + (-a2) [x(k-1)-x(k-2)] + b1 u(k-1) + b2 u(k-2) + c
#                                         ^^^^^^^^^^^^^^^ velocidad
# Quitar la velocidad = forzar a2 = 0 (queda x(k-1), u(k-1), u(k-2), constante).
# Modelos: A = 1er orden (x(k-1), u(k-2)); B = sin velocidad; C = 2do orden completo.

using DelimitedFiles, LinearAlgebra, Statistics, Printf

M = readdlm(joinpath("data", "valveProp.csv"), ',', Float64; skipstart=1)
u, x = M[:, 1], M[:, 3]
Ne, N, L = 350, 501, 20

regs(ylags, ulags, rows) = hcat([x[rows .- j] for j in ylags]..., [u[rows .- l] for l in ulags]..., ones(length(rows)))

function simfree(th, ylags, ulags, rows)
    yy = copy(x)
    for k in rows
        s = th[end]
        for (i, j) in enumerate(ylags); s += th[i] * yy[k - j]; end
        for (i, l) in enumerate(ulags); s += th[length(ylags) + i] * u[k - l]; end
        yy[k] = s
    end
    return yy[rows]
end

fitpct(y, yh) = 100 * (1 - norm(y - yh) / norm(y .- mean(y)))

function analizar(nombre, ylags, ulags)
    km = max(maximum(ylags), maximum(ulags)) + 1
    re, rv = km:Ne, (Ne + 1):N
    th = regs(ylags, ulags, re) \ x[re]
    e = x[rv] - regs(ylags, ulags, rv) * th
    Nv = length(e); e0 = e .- mean(e); band = 1.96 / sqrt(Nv)
    rho = [sum(e0[1+k:end] .* e0[1:end-k]) / sum(e0 .^ 2) for k in 1:L]
    Q = Nv * (Nv + 2) * sum(rho[k]^2 / (Nv - k) for k in 1:L)
    ut = u .- mean(u); se = sqrt(sum(e0 .^ 2) / Nv); su = sqrt(mean(ut .^ 2))
    c = [sum(e0[i] * ut[rv[i] - k] for i in 1:Nv) / (Nv * se * su) for k in 1:L]
    @printf("%-28s FIT val sim %5.1f  pred %5.1f | RMS res %.4f | rho(1) %5.2f | Q %6.1f (fuera %2d) | Qxc %5.1f (fuera %2d)\n",
            nombre, fitpct(x[rv], simfree(th, ylags, ulags, rv)), fitpct(x[rv], regs(ylags, ulags, rv) * th),
            sqrt(mean(e .^ 2)), rho[1], Q, count(abs.(rho) .> band), Nv * sum(c .^ 2), count(abs.(c) .> band))
    return th
end

println("Posición x; estimación 1..$Ne, validación $(Ne+1)..$N; Q crítico = 31.41\n")
thA = analizar("A: 1er orden", [1], [2])
thB = analizar("B: sin velocidad (a2=0)", [1], [1, 2])
thC = analizar("C: 2do orden completo", [1, 2], [1, 2])
println("\nCoeficientes: A = ", round.(thA, digits=5), "\n              B = ", round.(thB, digits=5), "\n              C = ", round.(thC, digits=5))
