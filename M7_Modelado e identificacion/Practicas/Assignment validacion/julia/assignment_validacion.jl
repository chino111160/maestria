# Assignment de 07_ModelValidation.pdf (slide 20) - Validacion cruzada y analisis de residuos
# Misma logica que matlab/assignment_validacion.m. Solo biblioteca estandar (Smart App Control
# bloquea Plots.jl): exporta CSV a ./datos/ y graficas_validacion.py genera las figuras.

using DelimitedFiles, LinearAlgebra, Printf, Statistics

M = readdlm(joinpath("data", "valveProp.csv"), ',', Float64; skipstart=1)
u = M[:, 1]; Y = [M[:, 2], M[:, 3]]
nombres = ["Flujo q", "Posicion x"]; clave = ["q", "x"]
N = length(u); Ne = floor(Int, 0.7 * N); Nv = N - Ne; L = 20; chi2crit = 31.4104
@printf("N = %d: estimacion 1..%d (%d), validacion %d..%d (%d). Banda 95%% = +-%.4f. chi2(20, 0.95) = %.2f\n\n",
        N, Ne, Ne, Ne + 1, N, Nv, 1.96 / sqrt(Nv), chi2crit)

function regs(y, u, na, nb, d, rows)
    Phi = zeros(length(rows), na + nb + 1)
    for j in 1:na; Phi[:, j] = y[rows .- j]; end
    for j in 1:nb; Phi[:, na + j] = u[rows .- j .- d]; end
    Phi[:, end] .= 1.0
    return Phi
end

function simfree(th, y, u, na, nb, d, rows)
    yy = copy(y)
    for k in rows
        s = th[end]
        for j in 1:na; s += th[j] * yy[k - j]; end
        for j in 1:nb; s += th[na + j] * u[k - j - d]; end
        yy[k] = s
    end
    return yy[rows]
end

function acfn(e, L)
    e = e .- mean(e); r0 = sum(e .^ 2)
    return [sum(e[1+k:end] .* e[1:end-k]) / r0 for k in 1:L]
end

function xcfn(e, u, rows, L)
    e = e .- mean(e); ut = u .- mean(u); n = length(e)
    se = sqrt(sum(e .^ 2) / n); su = sqrt(mean(ut .^ 2))
    return [sum(e[i] * ut[rows[i] - k] for i in 1:n) / (n * se * su) for k in 1:L]
end

fitpct(y, yh) = 100 * (1 - norm(y - yh) / norm(y .- mean(y)))

function evaluar(y, u, n, Ne, L)
    N = length(y); best = Inf; bd = 0
    for d in 0:8
        re = (n + d + 1):Ne
        th = regs(y, u, n, n, d, re) \ y[re]
        J = sum((y[re] - regs(y, u, n, n, d, re) * th) .^ 2)
        if J < best; best = J; bd = d; end
    end
    d = bd; re = (n + d + 1):Ne; rv = (Ne + 1):N
    th = regs(y, u, n, n, d, re) \ y[re]
    Pe = regs(y, u, n, n, d, re) * th; Pv = regs(y, u, n, n, d, rv) * th
    Se = simfree(th, y, u, n, n, d, re); Sv = simfree(th, y, u, n, n, d, rv)
    e = y[rv] - Pv; Nv = length(e); band = 1.96 / sqrt(Nv)
    r = acfn(e, L); c = xcfn(e, u, rv, L)
    return (n=n, d=d, th=th, fe_s=fitpct(y[re], Se), fe_p=fitpct(y[re], Pe),
            fv_s=fitpct(y[rv], Sv), fv_p=fitpct(y[rv], Pv), r=r, c=c,
            Q=Nv * (Nv + 2) * sum(r[k]^2 / (Nv - k) for k in 1:L), Qc=Nv * sum(c .^ 2),
            exc_r=count(abs.(r) .> band), exc_c=count(abs.(c) .> band), ysim=Sv, ypred=Pv)
end

res = Matrix{Any}(undef, 2, 3)
for s in 1:2
    println("=== ", nombres[s], " ===")
    println("n  d | FIT est (sim/pred) | FIT val (sim/pred) |   Q_LB  exc_rho |  Q_xc exc_xc")
    for n in 1:3
        R = evaluar(Y[s], u, n, Ne, L); res[s, n] = R
        @printf("%d  %d |  %5.1f / %5.1f    |  %5.1f / %5.1f    | %6.1f  %3d     | %5.1f  %3d\n",
                n, R.d, R.fe_s, R.fe_p, R.fv_s, R.fv_p, R.Q, R.exc_r, R.Qc, R.exc_c)
    end
    println()
end

nimp = 2
for s in 1:2, n in (1, nimp)
    R = res[s, n]
    println(clave[s], " n=", n, " d=", R.d, ": theta = ", round.(R.th, sigdigits=5))
end

mkpath("datos")
rv = (Ne + 1):N
cabr = ["tau"]; cols = Any[collect(1:L)]
for s in 1:2, n in (1, nimp)
    push!(cabr, "$(clave[s])_n$(n)_rho", "$(clave[s])_n$(n)_xcorr")
    push!(cols, res[s, n].r, res[s, n].c)
end
writedlm(joinpath("datos", "residuos.csv"), vcat(permutedims(cabr), hcat(cols...)), ',')

cabv = ["k"]; colv = Any[collect(rv)]
for s in 1:2
    push!(cabv, "$(clave[s])_dato"); push!(colv, Y[s][rv])
    for n in (1, nimp)
        push!(cabv, "$(clave[s])_n$(n)_sim", "$(clave[s])_n$(n)_pred")
        push!(colv, res[s, n].ysim, res[s, n].ypred)
    end
end
writedlm(joinpath("datos", "validacion.csv"), vcat(permutedims(cabv), hcat(colv...)), ',')

open(joinpath("datos", "meta.csv"), "w") do io
    println(io, "Nv,band,chi2crit"); @printf(io, "%d,%.6f,%.4f\n", Nv, 1.96 / sqrt(Nv), chi2crit)
end
println("\nListo. CSV en ./datos/ (graficar con graficas_validacion.py)")
