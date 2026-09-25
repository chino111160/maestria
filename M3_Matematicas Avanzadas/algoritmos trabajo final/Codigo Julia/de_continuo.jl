using Random

# Problema continuo: maximizar f(x) en [0, 31]
f(x) = 12x^5 - 975x^4 + 28000x^3 - 345000x^2 + 1800000x
const LO, HI = 0.0, 31.0

"DE/rand/1/bin clásico para maximizar f(x) con restricción de caja."
function de_continuo(; N=20, G=100, F=0.8, CR=0.9, semilla=42)
    rng = MersenneTwister(semilla)
    pop = LO .+ (HI - LO) .* rand(rng, N)
    fit = f.(pop)
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        for i in 1:N
            idx = shuffle(rng, setdiff(1:N, i))[1:3]
            u = pop[idx[1]] + F * (pop[idx[2]] - pop[idx[3]])
            rand(rng) < CR || (u = pop[i])
            u = clamp(u, LO, HI)
            fu = f(u)
            if fu >= fit[i]; pop[i] = u; fit[i] = fu; end
        end
        push!(mejor_hist, maximum(fit)); push!(prom_hist, sum(fit)/N)
    end
    ib = argmax(fit)
    return pop[ib], fit[ib], mejor_hist, prom_hist
end

x, fx, _, _ = de_continuo()
println("x* = ", x, "   f(x*) = ", fx)
