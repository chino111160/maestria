using Graphs, GraphCommunities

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

g = load_edgelist("facebook_combined.txt")
communities_dict = compute(Louvain(), g)
communities = [communities_dict[i] for i in 1:nv(g)]

num_com = length(unique(communities))
modul = graph_modularity(g, communities)

println("Numero de comunidades: ", num_com)
println("Modularidad: ", modul)
