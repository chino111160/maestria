# Genera los archivos .jl por algoritmo
import os

TSP_COMMON = '''# Datos del TSP (Hillier & Lieberman, Figura 13.4): 7 ciudades, 13 aristas
using Random

const EDGES = [(1,2,12.0),(1,3,10.0),(1,7,12.0),(2,3,8.0),(2,4,12.0),(3,4,11.0),
               (3,5,3.0),(3,7,9.0),(4,5,11.0),(4,6,10.0),(5,6,6.0),(5,7,7.0),(6,7,9.0)]
const NC = 7

"Matriz de distancias mínimas vía Floyd-Warshall (el grafo no es completo)."
function matriz_distancias()
    D = fill(1e9, NC, NC)
    for i in 1:NC; D[i,i] = 0.0; end
    for (a,b,w) in EDGES; D[a,b] = w; D[b,a] = w; end
    for k in 1:NC, i in 1:NC, j in 1:NC
        D[i,j] = min(D[i,j], D[i,k] + D[k,j])
    end
    return D
end

const D = matriz_distancias()

"Costo del tour cerrado."
costo_tour(t) = sum(D[t[i], t[mod1(i+1, NC)]] for i in 1:NC)
'''

CONT_COMMON = '''using Random

# Problema continuo: maximizar f(x) en [0, 31]
f(x) = 12x^5 - 975x^4 + 28000x^3 - 345000x^2 + 1800000x
const LO, HI = 0.0, 31.0
'''

JL = {}

JL["de_tsp.jl"] = TSP_COMMON + '''
"""
DE adaptado al TSP mediante codificación random-keys:
cada individuo es un vector real; sortperm lo decodifica en una permutación.
"""
decodifica(v) = sortperm(v)

function de_tsp(; N=40, G=200, F=0.8, CR=0.9, semilla=42)
    rng = MersenneTwister(semilla)
    pop  = [rand(rng, NC) for _ in 1:N]
    cost = [costo_tour(decodifica(v)) for v in pop]
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        for i in 1:N
            idx = shuffle(rng, setdiff(1:N, i))[1:3]
            a, b, c = pop[idx[1]], pop[idx[2]], pop[idx[3]]
            v  = a .+ F .* (b .- c)                     # mutación diferencial
            jr = rand(rng, 1:NC)                        # cruce binomial
            u  = [ (rand(rng) < CR || j == jr) ? v[j] : pop[i][j] for j in 1:NC ]
            cu = costo_tour(decodifica(u))
            if cu <= cost[i]                            # selección greedy
                pop[i] = u; cost[i] = cu
            end
        end
        push!(mejor_hist, minimum(cost)); push!(prom_hist, sum(cost)/N)
    end
    ib = argmin(cost)
    return decodifica(pop[ib]), cost[ib], mejor_hist, prom_hist
end

function robustez(; corridas=30)
    finales = Float64[]
    for s in 1:corridas
        _, c, _, _ = de_tsp(semilla=s); push!(finales, c)
    end
    println("Aciertos a 63: ", count(==(63.0), finales), "/", corridas)
    println("min/prom/max: ", minimum(finales), " / ",
            sum(finales)/corridas, " / ", maximum(finales))
end

tour, costo, _, _ = de_tsp()
println("Tour: ", tour, "  costo: ", costo)
robustez()
'''

JL["de_continuo.jl"] = CONT_COMMON + '''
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
'''

JL["pbil_tsp.jl"] = TSP_COMMON + '''
"""
PBIL adaptado al TSP: en lugar de un vector de probabilidades binario se usa
una MATRIZ P (posición × ciudad). Las permutaciones se muestrean por ruleta
sin reemplazo y P se actualiza hacia el mejor individuo de cada generación.
"""
function muestrear_tour(P, rng)
    t = Int[]; disp = collect(1:NC)
    for pos in 1:NC
        p = P[pos, disp]; p ./= sum(p)
        r = rand(rng); acum = 0.0; k = 1
        for (j, pj) in enumerate(p)
            acum += pj
            if r <= acum; k = j; break; end
        end
        push!(t, disp[k]); deleteat!(disp, k)
    end
    return t
end

function pbil_tsp(; N=40, G=200, LR=0.1, pmut=0.02, shift=0.2, semilla=42)
    rng = MersenneTwister(semilla)
    P = fill(1.0/NC, NC, NC)
    mejor_t = Int[]; mejor_c = Inf
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        tours  = [muestrear_tour(P, rng) for _ in 1:N]
        costos = costo_tour.(tours)
        ib = argmin(costos)
        if costos[ib] < mejor_c; mejor_c = costos[ib]; mejor_t = tours[ib]; end
        M = zeros(NC, NC)                       # aprendizaje hacia el mejor
        for (pos, c) in enumerate(tours[ib]); M[pos, c] = 1.0; end
        P .= (1 - LR) .* P .+ LR .* M
        for i in eachindex(P)                   # mutación de la matriz
            if rand(rng) < pmut
                P[i] = (1 - shift) * P[i] + shift * rand(rng)
            end
        end
        P ./= sum(P, dims=2)                    # renormalizar filas
        push!(mejor_hist, mejor_c); push!(prom_hist, sum(costos)/N)
    end
    return mejor_t, mejor_c, mejor_hist, prom_hist
end

tour, costo, _, _ = pbil_tsp()
println("Tour: ", tour, "  costo: ", costo)
'''

JL["pbil_continuo.jl"] = CONT_COMMON + '''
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
'''

JL["aco_tsp.jl"] = TSP_COMMON + '''
"""
Ant System con refuerzo elitista: construcción probabilística de tours
usando feromona tau y visibilidad eta = 1/d, evaporación y depósito.
"""
function aco_tsp(; N=40, G=200, alfa=1.0, beta=2.0, rho=0.5, Q=100.0, semilla=42)
    rng = MersenneTwister(semilla)
    tau = ones(NC, NC)
    eta = [i == j ? 0.0 : 1.0 / D[i,j] for i in 1:NC, j in 1:NC]
    mejor_t = Int[]; mejor_c = Inf
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        tours = Vector{Vector{Int}}(); costos = Float64[]
        for _ in 1:N
            t = [rand(rng, 1:NC)]
            disp = setdiff(collect(1:NC), t)
            while !isempty(disp)
                i = t[end]
                w = [tau[i,j]^alfa * eta[i,j]^beta for j in disp]
                w ./= sum(w)
                r = rand(rng); acum = 0.0; k = 1
                for (j, wj) in enumerate(w)
                    acum += wj
                    if r <= acum; k = j; break; end
                end
                push!(t, disp[k]); deleteat!(disp, k)
            end
            push!(tours, t); push!(costos, costo_tour(t))
        end
        ib = argmin(costos)
        if costos[ib] < mejor_c; mejor_c = costos[ib]; mejor_t = tours[ib]; end
        tau .*= (1 - rho)                                  # evaporación
        for (t, c) in zip(tours, costos)                   # depósito
            for i in 1:NC
                a, b = t[i], t[mod1(i+1, NC)]
                tau[a,b] += Q / c; tau[b,a] += Q / c
            end
        end
        for i in 1:NC                                      # refuerzo elitista
            a, b = mejor_t[i], mejor_t[mod1(i+1, NC)]
            tau[a,b] += Q / mejor_c; tau[b,a] += Q / mejor_c
        end
        push!(mejor_hist, mejor_c); push!(prom_hist, sum(costos)/N)
    end
    return mejor_t, mejor_c, mejor_hist, prom_hist
end

tour, costo, _, _ = aco_tsp()
println("Tour: ", tour, "  costo: ", costo)
'''

JL["aco_continuo.jl"] = CONT_COMMON + '''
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
'''

JL["pso_tsp.jl"] = TSP_COMMON + '''
"""
PSO adaptado al TSP mediante codificación random-keys (sortperm decodifica
la posición continua en una permutación) más un operador de turbulencia
que reinicializa partículas con probabilidad pequeña para mantener diversidad.
"""
decodifica(v) = sortperm(v)

function pso_tsp(; N=40, G=200, w=0.7, c1=1.5, c2=1.5, preinit=0.05, semilla=42)
    rng = MersenneTwister(semilla)
    X = [rand(rng, NC) for _ in 1:N]
    V = [0.4 .* rand(rng, NC) .- 0.2 for _ in 1:N]
    costo = [costo_tour(decodifica(x)) for x in X]
    Pb = deepcopy(X); Pc = copy(costo)
    ig = argmin(costo); Gb = copy(X[ig]); Gc = costo[ig]
    mejor_hist = Float64[]; prom_hist = Float64[]
    for g in 1:G
        for i in 1:N
            r1, r2 = rand(rng, NC), rand(rng, NC)
            V[i] = w .* V[i] .+ c1 .* r1 .* (Pb[i] .- X[i]) .+ c2 .* r2 .* (Gb .- X[i])
            X[i] = X[i] .+ V[i]
            if rand(rng) < preinit                       # turbulencia
                X[i] = rand(rng, NC); V[i] = 0.4 .* rand(rng, NC) .- 0.2
            end
            c = costo_tour(decodifica(X[i]))
            if c < Pc[i]; Pb[i] = copy(X[i]); Pc[i] = c; end
        end
        ig = argmin(Pc)
        if Pc[ig] < Gc; Gb = copy(Pb[ig]); Gc = Pc[ig]; end
        push!(mejor_hist, Gc)
        push!(prom_hist, sum(costo_tour(decodifica(x)) for x in X)/N)
    end
    return decodifica(Gb), Gc, mejor_hist, prom_hist
end

tour, costo, _, _ = pso_tsp()
println("Tour: ", tour, "  costo: ", costo)
'''

JL["pso_continuo.jl"] = CONT_COMMON + '''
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
'''

os.makedirs("julia", exist_ok=True)
for name, code in JL.items():
    with open(os.path.join("julia", name), "w") as fh:
        fh.write(code)
print("OK:", sorted(os.listdir("julia")))
