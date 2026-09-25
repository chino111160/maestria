using Random

# Problema continuo: maximizar f(x) en [0, 31]
f(x) = 12x^5 - 975x^4 + 28000x^3 - 345000x^2 + 1800000x
const LO, HI = 0.0, 31.0

"""
ACO_R (Socha & Dorigo, 2008) para dominios continuos: archivo de K soluciones,
selección por pesos gaussianos según ranking y muestreo con kernel gaussiano.
"""
function aco_continuo(; N=20, G=100, K=10, q=0.2, xi=0.85, semilla=42)
    rng = MersenneTwister(semilla)
    ax = LO .+ (HI - LO) .* rand(rng, K)
    af = f.(ax)
    ord = sortperm(af, rev=true); ax = ax[ord]; af = af[ord]
    w = [exp(-(r - 1)^2 / (2 * (q * K)^2)) / (q * K * sqrt(2pi)) for r in 1:K]
    w ./= sum(w)
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        nuevos = Float64[]
        for _ in 1:N
            r = rand(rng); acum = 0.0; j = 1
            for (k, wk) in enumerate(w)
                acum += wk
                if r <= acum; j = k; break; end
            end
            sigma = xi * sum(abs.(ax .- ax[j])) / (K - 1)
            push!(nuevos, clamp(ax[j] + max(sigma, 1e-6) * randn(rng), LO, HI))
        end
        nf  = f.(nuevos)
        tx  = vcat(ax, nuevos); tf = vcat(af, nf)
        ord = sortperm(tf, rev=true)[1:K]
        ax = tx[ord]; af = tf[ord]
        push!(mejor_hist, af[1]); push!(prom_hist, sum(nf)/N)
    end
    return ax[1], af[1], mejor_hist, prom_hist
end

x, fx, _, _ = aco_continuo()
println("x* = ", x, "   f(x*) = ", fx)
