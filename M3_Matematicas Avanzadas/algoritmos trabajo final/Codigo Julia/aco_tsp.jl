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
