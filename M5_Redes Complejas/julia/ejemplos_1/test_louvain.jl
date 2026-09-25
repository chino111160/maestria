using Graphs

g = star_graph(10)
partition = louvain(g)
println(typeof(partition))
println(partition)

println("Mod: ", modularity(g, partition))
