using Random

# Problema continuo: maximizar f(x) en [0, 31]
f(x) = 12x^5 - 975x^4 + 28000x^3 - 345000x^2 + 1800000x
const LO, HI = 0.0, 31.0

"PSO estándar (inercia + componente cognitiva y social) para maximizar f(x)."
function pso_continuo(; N=20, G=100, w=0.7, c1=1.5, c2=1.5, semilla=42)
    rng = MersenneTwister(semilla)
    X = LO .+ (HI - LO) .* rand(rng, N)
    V = 6.0 .* rand(rng, N) .- 3.0
    fit = f.(X)
    Pb = copy(X); Pf = copy(fit)
    ig = argmax(fit); Gb = X[ig]; Gf = fit[ig]
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        for i in 1:N
            r1, r2 = rand(rng), rand(rng)
            V[i] = w * V[i] + c1 * r1 * (Pb[i] - X[i]) + c2 * r2 * (Gb - X[i])
            X[i] = clamp(X[i] + V[i], LO, HI)
            fit[i] = f(X[i])
            if fit[i] > Pf[i]; Pb[i] = X[i]; Pf[i] = fit[i]; end
        end
        ig = argmax(Pf)
        if Pf[ig] > Gf; Gb = Pb[ig]; Gf = Pf[ig]; end
        push!(mejor_hist, Gf); push!(prom_hist, sum(fit)/N)
    end
    return Gb, Gf, mejor_hist, prom_hist
end

x, fx, _, _ = pso_continuo()
println("x* = ", x, "   f(x*) = ", fx)
