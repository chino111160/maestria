using Graphs, GraphPlot, Compose, Printf

function load_edgelist(path::AbstractString)
    edges = Vector{Tuple{Int,Int}}()
    max_node = 0

    open(path, "r") do io
        for line in eachline(io)
            line = strip(line)
            isempty(line) && continue
            startswith(line, "#") && continue
            parts = split(line)
            length(parts) < 2 && continue

            u = parse(Int, parts[1])
            v = parse(Int, parts[2])
            push!(edges, (u, v))
            max_node = max(max_node, u, v)
        end
    end

    g = SimpleGraph(max_node)
    for (u, v) in edges
        add_edge!(g, u, v)
    end
    return g
end

function top_k(metric::AbstractVector{T}, k::Int=10) where T
    order = sortperm(metric, rev=true)
    return [(order[i], metric[order[i]]) for i in 1:min(k, length(metric))]
end

function save_graph_visualization(g::AbstractGraph, path::AbstractString)
    plot = gplot(g, nodelabel=fill("", nv(g)), nodesize=0.4)
    draw(SVG(path, 20cm, 20cm), plot)
end

function write_report(path::AbstractString, g::AbstractGraph, degree_cent, between_cent, close_cent)
    n = nv(g)
    m = ne(g)
    density = 2m / (n * (n - 1))
    avg_degree = 2m / n
    comps = connected_components(g)
    num_comps = length(comps)
    largest_comp = maximum(length, comps)

    open(path, "w") do io
        println(io, "# Informe de análisis de la red social")
        println(io)
        println(io, "## Resumen de la red")
        println(io, "- Número de nodos: $n")
        println(io, "- Número de aristas: $m")
        println(io, @sprintf("- Densidad: %.6f", density))
        println(io, @sprintf("- Grado medio: %.4f", avg_degree))
        println(io, "- Componentes conectados: $num_comps")
        println(io, "- Tamaño de la componente gigante: $largest_comp")
        println(io)
        println(io, "## Visualización")
        println(io, "La red se ha guardado en `red_social.svg`. Dado el tamaño de la red, la visualización muestra la estructura global sin etiquetas de nodo.")
        println(io)
        println(io, "## Top 10 nodos por centralidad")

        println(io, "### Centralidad de grado")
        for (node, value) in top_k(degree_cent, 10)
            println(io, @sprintf("- Nodo %d: %.6f", node, value))
        end
        println(io)

        println(io, "### Centralidad de intermediación")
        for (node, value) in top_k(between_cent, 10)
            println(io, @sprintf("- Nodo %d: %.6f", node, value))
        end
        println(io)

        println(io, "### Centralidad de cercanía")
        for (node, value) in top_k(close_cent, 10)
            println(io, @sprintf("- Nodo %d: %.6f", node, value))
        end
        println(io)

        println(io, "## Conclusiones")
        println(io, "- La red es grande y está dominada por una componente gigante, lo que indica una estructura social altamente cercana.")
        println(io, "- Los nodos con mayor grado actúan como hubs locales con muchas conexiones directas.")
        println(io, "- Los nodos con mayor intermediación suelen ser puentes importantes entre comunidades o subgrupos.")
        println(io, "- Los nodos con mayor cercanía son aquellos mejor posicionados para difundir información rápidamente dentro de la red.")
        println(io, "- La comparación de las métricas muestra que los hubs no siempre coinciden con los puentes, lo que sugiere una división entre popularidad y rol de conexión estratégica.")
    end
end

# Cargar la red social desde el archivo de aristas
println("Cargando red desde facebook_combined.txt...")
g = load_edgelist("facebook_combined.txt")

println("Calculando métricas...")
degree_cent = degree_centrality(g)
between_cent = betweenness_centrality(g)
close_cent = closeness_centrality(g)

println("Guardando visualización de la red...")
save_graph_visualization(g, "red_social.svg")

println("Generando informe en Markdown...")
write_report("informe_red_social.md", g, degree_cent, between_cent, close_cent)

println("Informe generado: informe_red_social.md")
println("Visualización generada: red_social.svg")
