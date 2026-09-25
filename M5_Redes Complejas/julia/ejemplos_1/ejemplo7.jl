using Graphs, StatsBase

# --- Cargar edgelist 0-indexado ---
function load_edgelist(filename::String)
    edge_set = Set{Tuple{Int,Int}}()
    max_node = 0
    open(filename, "r") do io
        for line in eachline(io)
            parts = split(strip(line))
            length(parts) >= 2 || continue
            u = parse(Int, parts[1]) + 1
            v = parse(Int, parts[2]) + 1
            push!(edge_set, (min(u,v), max(u,v)))
            max_node = max(max_node, u, v)
        end
    end
    g = SimpleGraph(max_node)
    for (u, v) in edge_set
        add_edge!(g, u, v)
    end
    return g
end

# Cargar el dataset de Facebook
g = load_edgelist("facebook_combined.txt")

# Calcular distribución de grados
grados = degree(g)
hist = fit(Histogram, grados)
freq = hist.weights

# Visualizar en escala logarítmica
using Plots
p = scatter(log.(1:length(freq)), log.(freq), 
        xlabel="log(k)", ylabel="log(P(k))",
        title="Distribución de grados (escala log-log)",
        legend=false)

savefig(p, "distribucion_grados.png")
println("Gráfica guardada en distribucion_grados.png")