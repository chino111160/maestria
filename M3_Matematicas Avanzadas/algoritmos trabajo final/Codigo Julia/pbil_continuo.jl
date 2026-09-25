using Random

# Problema continuo: maximizar f(x) en [0, 31]
f(x) = 12x^5 - 975x^4 + 28000x^3 - 345000x^2 + 1800000x
const LO, HI = 0.0, 31.0

"""
PBIL clásico (binario): x se codifica con NB bits y el vector de
probabilidades p se actualiza hacia el mejor individuo de cada generación.
"""
const NB = 20
decodifica(bits) = LO + (HI - LO) * foldl((a,b) -> 2a + b, bits) / (2^NB - 1)

function pbil_continuo(; N=20, G=100, LR=0.1, pmut=0.02, shift=0.05, semilla=42)
    rng = MersenneTwister(semilla)
    p = fill(0.5, NB)
    mejor_x = 0.0; mejor_f = -Inf
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        pop = [Int.(rand(rng, NB) .< p) for _ in 1:N]
        xs  = decodifica.(pop); fs = f.(xs)
        ib  = argmax(fs)
        if fs[ib] > mejor_f; mejor_f = fs[ib]; mejor_x = xs[ib]; end
        p .= (1 - LR) .* p .+ LR .* pop[ib]
        for j in 1:NB
            if rand(rng) < pmut
                p[j] = (1 - shift) * p[j] + shift * rand(rng)
            end
        end
        push!(mejor_hist, mejor_f); push!(prom_hist, sum(fs)/N)
    end
    return mejor_x, mejor_f, mejor_hist, prom_hist
end

x, fx, _, _ = pbil_continuo()
println("x* = ", x, "   f(x*) = ", fx)
