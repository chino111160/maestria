using Graphs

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
c = label_propagation(g)[1]
println("Comunidades: ", length(unique(c)))
println("Modularidad: ", modularity(g, c))
