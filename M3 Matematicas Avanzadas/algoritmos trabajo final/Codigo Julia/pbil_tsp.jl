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
