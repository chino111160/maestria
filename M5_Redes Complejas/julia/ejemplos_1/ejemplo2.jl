# Ejemplo básico
using Graphs

function write_pajek(path::AbstractString, g::AbstractGraph)
    open(path, "w") do io
        println(io, "*Vertices ", nv(g))
        for v in vertices(g)
            println(io, Int(v), " \"", Int(v), "\"")
        end

        if is_directed(g)
            println(io, "*Arcs")
        else
            println(io, "*Edges")
        end

        for e in edges(g)
            println(io, Int(src(e)), " ", Int(dst(e)))
        end
    end
end

# Grafo no dirigido
g = SimpleGraph(5)
add_edge!(g, 1, 2)
add_edge!(g, 1, 3)
add_edge!(g, 2, 4)
add_edge!(g, 3, 5)
write_pajek("grafo_no_dirigido.net", g)
println("Exportado grafo no dirigido a grafo_no_dirigido.net")

# Grafo dirigido
h = SimpleDiGraph(5)
add_edge!(h, 1, 2)
add_edge!(h, 1, 3)
add_edge!(h, 2, 4)
add_edge!(h, 3, 5)
write_pajek("grafo_dirigido.net", h)
println("Exportado grafo dirigido a grafo_dirigido.net")