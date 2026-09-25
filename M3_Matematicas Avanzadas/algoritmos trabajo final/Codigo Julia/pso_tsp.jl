# Datos del TSP (Hillier & Lieberman, Figura 13.4): 7 ciudades, 13 aristas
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
