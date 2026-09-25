using Graphs, SimpleWeightedGraphs
using Statistics, Clustering

# Función para cargar edgelist y sumar 1 a los índices (0-indexado a 1-indexado)
function load_edgelist(filename::String)
    edges = Tuple{Int, Int}[]
    max_node = 0
    for line in eachline(filename)
        startswith(line, "#") && continue
        isempty(strip(line)) && continue
        parts = split(line)
        u = parse(Int, parts[1]) + 1
        v = parse(Int, parts[2]) + 1
        push!(edges, (u, v))
        max_node = max(max_node, u, v)
    end
    g = SimpleGraph(max_node)
    for (u, v) in edges
        add_edge!(g, u, v)
    end
    return g
end

# Cargar dataset
g = load_edgelist("facebook_combined.txt")

# Detectar comunidades (clusters) usando label_propagation (algoritmo nativo de Graphs.jl)
communities = label_propagation(g)[1]
communities_dict = Dict(i => communities[i] for i in 1:nv(g))

println("Comunidades detectadas por nodo: ", communities_dict )

println("Modularidad: $(modularity(g, communities))")