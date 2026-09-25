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
