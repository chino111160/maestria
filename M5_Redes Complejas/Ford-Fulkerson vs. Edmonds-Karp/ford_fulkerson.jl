"""
ford_fulkerson.jl
=================
Implementación del método de Ford-Fulkerson con búsqueda DFS o BFS.
Incluye: traza de iteraciones, detección de corte mínimo, visualización
de la red de flujo y la red residual, animación GIF, y modo interactivo.

Uso:
    include("ford_fulkerson.jl")
    resultado = ford_fulkerson(red, s, t; metodo=:dfs)
    animar_ford_fulkerson(red, s, t; metodo=:dfs, archivo="ff_dfs.gif")
    ford_fulkerson_interactivo(red, s, t)

Autores: Efrain Adolfo Alvarado Plasencia — UCuenca 2026
"""

using DataStructures   # Queue para BFS
using Plots
using Printf

# ═══════════════════════════════════════════════════════════════════════
# ESTRUCTURA DE RED DE FLUJO
# ═══════════════════════════════════════════════════════════════════════

"""
    RedFlujo(C, nombres, pos)

Red de flujo dirigida.
- `C::Matrix{Int}`: Matriz de capacidades (n×n). C[i,j] = capacidad del arco i→j.
- `nombres::Vector{String}`: Etiqueta de cada nodo.
- `pos::Vector{Tuple{Float64,Float64}}`: Posición (x,y) de cada nodo para el grafo.
"""
struct RedFlujo
    C       :: Matrix{Int}          # capacidades originales
    nombres :: Vector{String}       # etiquetas de nodos
    pos     :: Vector{Tuple{Float64,Float64}}  # posiciones (x,y)
    n       :: Int                  # número de nodos

    function RedFlujo(C, nombres, pos)
        n = size(C, 1)
        @assert length(nombres) == n "Número de nombres debe coincidir con filas de C"
        @assert length(pos) == n "Número de posiciones debe coincidir con filas de C"
        new(C, nombres, pos, n)
    end
end

# ═══════════════════════════════════════════════════════════════════════
# BÚSQUEDA DE CAMINOS AUMENTANTES
# ═══════════════════════════════════════════════════════════════════════

"""
    buscar_camino_dfs(r_cap, s, t) → (camino, cuello_botella)

Búsqueda DFS de un camino aumentante en la red residual `r_cap`.
Devuelve el camino como lista de nodos y el cuello de botella Δ.
Si no existe camino, devuelve ([], 0).
"""
function buscar_camino_dfs(r_cap::Matrix{Int}, s::Int, t::Int)
    n = size(r_cap, 1)
    visitado = falses(n)
    padre = fill(-1, n)

    function dfs(u)
        visitado[u] = true
        u == t && return true
        for v in 1:n          # orden natural 1..n
            if !visitado[v] && r_cap[u,v] > 0
                padre[v] = u
                dfs(v) && return true
            end
        end
        return false
    end

    encontrado = dfs(s)
    !encontrado && return (Int[], 0)

    # reconstruir camino
    camino = Int[]
    v = t
    while v != -1
        pushfirst!(camino, v)
        v = padre[v]
    end

    Δ = minimum(r_cap[camino[i], camino[i+1]] for i in 1:length(camino)-1)
    return (camino, Δ)
end

"""
    buscar_camino_dfs_inverso(r_cap, s, t) → (camino, cuello_botella)

Variante DFS que explora vecinos en orden INVERSO (n:-1:1).
Esta modificación EMPEORA el comportamiento en la red zigzag,
porque prioriza el arco trampa antes que las rutas de capacidad M.
Usar para el experimento de la Parte 2 (pregunta 3).
"""
function buscar_camino_dfs_inverso(r_cap::Matrix{Int}, s::Int, t::Int)
    n = size(r_cap, 1)
    visitado = falses(n)
    padre = fill(-1, n)

    function dfs(u)
        visitado[u] = true
        u == t && return true
        for v in n:-1:1        # orden INVERSO
            if !visitado[v] && r_cap[u,v] > 0
                padre[v] = u
                dfs(v) && return true
            end
        end
        return false
    end

    encontrado = dfs(s)
    !encontrado && return (Int[], 0)

    camino = Int[]
    v = t
    while v != -1
        pushfirst!(camino, v)
        v = padre[v]
    end

    Δ = minimum(r_cap[camino[i], camino[i+1]] for i in 1:length(camino)-1)
    return (camino, Δ)
end

"""
    buscar_camino_bfs(r_cap, s, t) → (camino, cuello_botella)

Búsqueda BFS de un camino aumentante (camino más corto en número de arcos).
Equivalente a Edmonds-Karp cuando se usa sistemáticamente.
"""
function buscar_camino_bfs(r_cap::Matrix{Int}, s::Int, t::Int)
    n = size(r_cap, 1)
    padre = fill(-1, n)
    padre[s] = s
    cola = Queue{Int}()
    enqueue!(cola, s)

    while !isempty(cola)
        u = dequeue!(cola)
        for v in 1:n
            if padre[v] == -1 && r_cap[u,v] > 0
                padre[v] = u
                v == t && @goto encontrado
                enqueue!(cola, v)
            end
        end
    end

    return (Int[], 0)   # sin camino

    @label encontrado
    camino = Int[]
    v = t
    while v != padre[v]
        pushfirst!(camino, v)
        v = padre[v]
    end
    pushfirst!(camino, s)

    Δ = minimum(r_cap[camino[i], camino[i+1]] for i in 1:length(camino)-1)
    return (camino, Δ)
end

# ═══════════════════════════════════════════════════════════════════════
# ALGORITMO DE FORD-FULKERSON
# ═══════════════════════════════════════════════════════════════════════

"""
    IteracionFF

Registro de una iteración del algoritmo.
"""
struct IteracionFF
    num      :: Int
    camino   :: Vector{Int}
    longitud :: Int        # número de arcos del camino
    delta    :: Int        # cuello de botella
    flujo_ac :: Int        # flujo acumulado después de esta iteración
    usa_retroceso :: Bool  # ¿el camino usa algún arco de retroceso?
end

"""
    ford_fulkerson(red, s, t; metodo=:dfs, verbose=true)
        → (flujo_maximo, flujo_f, corte_min, iteraciones)

Ejecuta Ford-Fulkerson sobre la red `red` desde la fuente `s` al sumidero `t`.

Parámetros:
- `metodo`: `:dfs` (predeterminado) o `:bfs`
- `verbose`: imprime traza en consola

Retorna:
- `flujo_maximo`: valor del flujo máximo |f*|
- `flujo_f`: matriz n×n del flujo en cada arco
- `corte_min`: (S, T) donde S es el conjunto alcanzable desde s en la red residual final
- `iteraciones`: vector de `IteracionFF` con el registro completo
"""
function ford_fulkerson(red::RedFlujo, s::Int, t::Int;
                        metodo::Symbol = :dfs,
                        verbose::Bool  = true,
                        usar_inverso::Bool = false)

    n = red.n
    C = red.C

    # Red residual: r_cap[i,j] = capacidad residual del arco i→j
    r_cap = copy(C)
    flujo_f = zeros(Int, n, n)

    flujo_total = 0
    iteraciones = IteracionFF[]
    iter = 0

    buscar = if usar_inverso
        (rc, s, t) -> buscar_camino_dfs_inverso(rc, s, t)
    elseif metodo == :dfs
        (rc, s, t) -> buscar_camino_dfs(rc, s, t)
    else
        (rc, s, t) -> buscar_camino_bfs(rc, s, t)
    end

    if verbose
        println("\n" * "="^60)
        println("Ford-Fulkerson  (método=$(metodo)$(usar_inverso ? "-inverso" : ""))")
        println("Red: $(n) nodos, s=$(red.nombres[s]), t=$(red.nombres[t])")
        println("="^60)
        println("Iter │ Camino                     │ Long │ Δ  │ Flujo ac.")
        println("─"^60)
    end

    while true
        camino, Δ = buscar(r_cap, s, t)
        isempty(camino) && break

        iter += 1
        flujo_total += Δ

        # ¿usa arco de retroceso? (arco i→j donde C[i,j]=0 pero C[j,i]>0)
        usa_ret = any(C[camino[i], camino[i+1]] == 0
                      for i in 1:length(camino)-1)

        push!(iteraciones, IteracionFF(
            iter,
            copy(camino),
            length(camino) - 1,
            Δ,
            flujo_total,
            usa_ret
        ))

        # Actualizar red residual y flujo
        for i in 1:length(camino)-1
            u, v = camino[i], camino[i+1]
            r_cap[u,v] -= Δ
            r_cap[v,u] += Δ
            # Cancelar primero el flujo existente en sentido opuesto (v→u) y
            # sólo el remanente sumarlo como flujo nuevo en u→v. Necesario para
            # que arcos anti-paralelos reales (C[u,v]>0 y C[v,u]>0 a la vez)
            # no terminen con flujo_f > capacidad.
            cancelar = min(Δ, flujo_f[v,u])
            flujo_f[v,u] -= cancelar
            flujo_f[u,v] += Δ - cancelar
        end

        if verbose
            path_str = join(red.nombres[camino], "→")
            ret_str  = usa_ret ? "  ← RETROCESO" : ""
            @printf("  %3d │ %-27s│ %4d │ %2d │ %6d%s\n",
                    iter, path_str, length(camino)-1, Δ, flujo_total, ret_str)
        end
    end

    # Detectar corte mínimo: nodos alcanzables desde s en red residual final
    alcanzable = falses(n)
    pila = [s]
    alcanzable[s] = true
    while !isempty(pila)
        u = pop!(pila)
        for v in 1:n
            if !alcanzable[v] && r_cap[u,v] > 0
                alcanzable[v] = true
                push!(pila, v)
            end
        end
    end

    S_set = findall(alcanzable)
    T_set = findall(.!alcanzable)

    if verbose
        println("─"^60)
        @printf("Flujo máximo |f*| = %d\n", flujo_total)
        println("Corte mínimo: S = {$(join(red.nombres[S_set], ","))}  →  T = {$(join(red.nombres[T_set], ","))}")
        arcos_corte = [(u,v,C[u,v]) for u in S_set for v in T_set if C[u,v] > 0]
        cap_corte = sum(c for (_,_,c) in arcos_corte)
        println("Arcos del corte: $(join(["$(red.nombres[u])→$(red.nombres[v]) ($(c))" for (u,v,c) in arcos_corte], ", "))")
        println("Capacidad del corte = $(cap_corte)  ✓ (debe = flujo máximo)")
        println("="^60)
    end

    return (flujo_total, flujo_f, (S_set, T_set), iteraciones)
end

# ═══════════════════════════════════════════════════════════════════════
# VISUALIZACIÓN
# ═══════════════════════════════════════════════════════════════════════

"""
    dibujar_red(red, flujo_f, r_cap, camino_actual, iteracion, flujo_total;
                titulo="", resaltar_corte=nothing)

Dibuja la red de flujo con el estado actual.
- Arcos activos (con flujo > 0): color azul.
- Arcos de retroceso en el camino actual: naranja.
- Camino actual: rojo/naranja.
- Nodos fuente y sumidero: colores especiales.
"""
function dibujar_red(red::RedFlujo, flujo_f::Matrix{Int}, r_cap::Matrix{Int},
                     camino::Vector{Int}, iteracion::Int, flujo_total::Int;
                     titulo::String = "",
                     C_orig::Union{Matrix{Int}, Nothing} = nothing,
                     corte::Union{Tuple, Nothing} = nothing)

    n = red.n
    xs = [p[1] for p in red.pos]
    ys = [p[2] for p in red.pos]

    plt = plot(; size=(900,600), background_color=:white,
               title = isempty(titulo) ? "Ford-Fulkerson — iter. $iteracion   |f|=$flujo_total" : titulo,
               titlefontsize=12, legend=false, axis=false, grid=false,
               xlims=(minimum(xs)-0.4, maximum(xs)+0.4),
               ylims=(minimum(ys)-0.4, maximum(ys)+0.4))

    # Resaltar conjuntos del corte mínimo
    if !isnothing(corte)
        S_set, T_set = corte
        for i in S_set
            scatter!(plt, [xs[i]], [ys[i]], marker=:circle, ms=22,
                     color=RGBA(0.1,0.4,0.8,0.25), markerstrokewidth=0)
        end
    end

    # arcos del camino actual
    camino_arcos = Set{Tuple{Int,Int}}()
    if length(camino) >= 2
        for i in 1:length(camino)-1
            push!(camino_arcos, (camino[i], camino[i+1]))
        end
    end

    C_ref = isnothing(C_orig) ? red.C : C_orig

    # dibujar arcos
    for i in 1:n, j in 1:n
        (C_ref[i,j] == 0 && r_cap[i,j] == 0) && continue
        x1, y1 = red.pos[i]
        x2, y2 = red.pos[j]

        # desplazamiento para evitar solapamiento en arcos anti-paralelos
        dx = x2 - x1; dy = y2 - y1
        len = sqrt(dx^2 + dy^2) + 1e-9
        px = -dy/len * 0.06; py = dx/len * 0.06
        if C_ref[j,i] > 0   # arco anti-paralelo existe
            mx1 = x1 + px; my1 = y1 + py
            mx2 = x2 + px; my2 = y2 + py
        else
            mx1 = x1; my1 = y1; mx2 = x2; my2 = y2
        end

        es_retroceso = (C_ref[i,j] == 0)  # arco de retroceso puro
        en_camino    = (i,j) in camino_arcos
        tiene_flujo  = flujo_f[i,j] > 0

        color_arco = if en_camino && es_retroceso
            :darkorange
        elseif en_camino
            :crimson
        elseif tiene_flujo
            :royalblue
        else
            :gray70
        end

        grosor = en_camino ? 3.0 : (tiene_flujo ? 2.0 : 1.0)

        plot!(plt, [mx1, mx2], [my1, my2];
              color=color_arco, linewidth=grosor, arrow=(:closed,0.4))

        # etiqueta f(u,v)/c(u,v)
        mx = (mx1 + mx2)/2 - dy/len*0.13
        my = (my1 + my2)/2 + dx/len*0.13
        cap = C_ref[i,j]
        f   = flujo_f[i,j]
        label_txt = cap > 0 ? "$(f)/$(cap)" : "$(r_cap[i,j])*"
        annotate!(plt, mx, my, text(label_txt, 8, color_arco, :center))
    end

    # dibujar nodos
    for i in 1:n
        x, y = red.pos[i]
        en_cam = i in camino

        if length(camino)>0 && i == camino[1]
            nc = :green3
        elseif length(camino)>0 && i == camino[end]
            nc = :firebrick
        elseif en_cam
            nc = :salmon
        else
            nc = :white
        end

        scatter!(plt, [x], [y]; ms=18, color=nc, markerstrokecolor=:navy, markerstrokewidth=2)
        annotate!(plt, x, y, text(red.nombres[i], 9, :navy, :bold, :center))
    end

    return plt
end

# ═══════════════════════════════════════════════════════════════════════
# ANIMACIÓN GIF
# ═══════════════════════════════════════════════════════════════════════

"""
    animar_ford_fulkerson(red, s, t; metodo=:dfs, archivo="ff.gif", fps=1)

Ejecuta Ford-Fulkerson y genera un GIF animado con un fotograma por iteración.
El último fotograma muestra el corte mínimo.
"""
function animar_ford_fulkerson(red::RedFlujo, s::Int, t::Int;
                                metodo::Symbol = :dfs,
                                archivo::String = "ff.gif",
                                fps::Int = 1,
                                usar_inverso::Bool = false)

    n = red.n
    r_cap = copy(red.C)
    flujo_f = zeros(Int, n, n)
    flujo_total = 0

    buscar = if usar_inverso
        (rc, s, t) -> buscar_camino_dfs_inverso(rc, s, t)
    elseif metodo == :dfs
        (rc, s, t) -> buscar_camino_dfs(rc, s, t)
    else
        (rc, s, t) -> buscar_camino_bfs(rc, s, t)
    end

    anim = Animation()

    # fotograma inicial (sin flujo)
    plt = dibujar_red(red, flujo_f, r_cap, Int[], 0, 0;
                      titulo="Ford-Fulkerson ($(metodo)) — Estado inicial")
    frame(anim, plt)

    iter = 0
    while true
        camino, Δ = buscar(r_cap, s, t)
        isempty(camino) && break
        iter += 1
        flujo_total += Δ

        # fotograma ANTES de actualizar (muestra el camino encontrado)
        plt = dibujar_red(red, flujo_f, r_cap, camino, iter, flujo_total;
                          titulo="Iter $iter: $(join(red.nombres[camino],"→"))  Δ=$Δ  |f|=$flujo_total")
        frame(anim, plt)

        for i in 1:length(camino)-1
            u, v = camino[i], camino[i+1]
            r_cap[u,v] -= Δ; r_cap[v,u] += Δ
            cancelar = min(Δ, flujo_f[v,u])
            flujo_f[v,u] -= cancelar
            flujo_f[u,v] += Δ - cancelar
        end
    end

    # detectar corte mínimo
    alcanzable = falses(n)
    pila = [s]; alcanzable[s] = true
    while !isempty(pila)
        u = pop!(pila)
        for v in 1:n
            if !alcanzable[v] && r_cap[u,v] > 0
                alcanzable[v] = true; push!(pila, v)
            end
        end
    end
    corte = (findall(alcanzable), findall(.!alcanzable))

    # fotograma final con corte mínimo
    plt = dibujar_red(red, flujo_f, r_cap, Int[], iter, flujo_total;
                      titulo="FINAL  |f*|=$flujo_total  |  Corte mínimo resaltado",
                      corte=corte)
    frame(anim, plt)
    frame(anim, plt)  # extra para que se vea el último fotograma

    gif(anim, archivo; fps=fps)
    println("GIF guardado en: $archivo")
    return archivo
end

# ═══════════════════════════════════════════════════════════════════════
# MODO INTERACTIVO
# ═══════════════════════════════════════════════════════════════════════

"""
    ford_fulkerson_interactivo(red, s, t; metodo=:dfs)

Modo interactivo paso a paso. Cada vez que presionas [Enter] avanza al
siguiente fotograma y muestra la información de esa iteración.
Ideal para discutir en pareja antes de ver el siguiente paso.
"""
function ford_fulkerson_interactivo(red::RedFlujo, s::Int, t::Int;
                                     metodo::Symbol = :dfs)
    n = red.n
    r_cap = copy(red.C)
    flujo_f = zeros(Int, n, n)
    flujo_total = 0
    iter = 0

    buscar = metodo == :dfs ? buscar_camino_dfs : buscar_camino_bfs

    println("\nMODO INTERACTIVO — Ford-Fulkerson ($(metodo))")
    println("Presiona [Enter] para avanzar, 'q' + Enter para salir.")
    println("─"^50)

    # Estado inicial
    plt = dibujar_red(red, flujo_f, r_cap, Int[], 0, 0;
                      titulo="Estado inicial")
    display(plt)
    print("  → [Enter] para la primera iteración...")
    readline() == "q" && return

    while true
        camino, Δ = buscar(r_cap, s, t)
        isempty(camino) && break
        iter += 1
        flujo_total += Δ

        usa_ret = any(red.C[camino[i], camino[i+1]] == 0 for i in 1:length(camino)-1)

        println("\n  Iteración $iter:")
        println("    Camino: $(join(red.nombres[camino], " → "))")
        println("    Longitud (arcos): $(length(camino)-1)")
        println("    Cuello de botella Δ = $Δ")
        println("    Flujo acumulado |f| = $flujo_total")
        usa_ret && println("    ⚠ USA ARCO DE RETROCESO")

        plt = dibujar_red(red, flujo_f, r_cap, camino, iter, flujo_total)
        display(plt)

        for i in 1:length(camino)-1
            u, v = camino[i], camino[i+1]
            r_cap[u,v] -= Δ; r_cap[v,u] += Δ
            cancelar = min(Δ, flujo_f[v,u])
            flujo_f[v,u] -= cancelar
            flujo_f[u,v] += Δ - cancelar
        end

        print("  → [Enter] continúa, 'q' sale...")
        readline() == "q" && return
    end

    # Corte mínimo
    alcanzable = falses(n)
    pila = [s]; alcanzable[s] = true
    while !isempty(pila)
        u = pop!(pila)
        for v in 1:n
            if !alcanzable[v] && r_cap[u,v] > 0
                alcanzable[v] = true; push!(pila, v)
            end
        end
    end
    corte = (findall(alcanzable), findall(.!alcanzable))
    println("\n  TERMINADO. |f*| = $flujo_total")
    println("  Corte mínimo: S={$(join(red.nombres[corte[1]], ","))} → T={$(join(red.nombres[corte[2]], ","))}")

    plt = dibujar_red(red, flujo_f, r_cap, Int[], iter, flujo_total;
                      titulo="FINAL |f*|=$flujo_total — Corte mínimo", corte=corte)
    display(plt)
end

# ═══════════════════════════════════════════════════════════════════════
# TABLA COMPARATIVA
# ═══════════════════════════════════════════════════════════════════════

"""
    tabla_iteraciones(iteraciones, nombres)

Imprime la tabla completa de iteraciones con camino, longitud, Δ y flujo.
"""
function tabla_iteraciones(iters::Vector{IteracionFF}, nombres::Vector{String})
    println("\n┌───┬─────────────────────────────────┬──────┬────┬──────────┬───────────┐")
    println("│Iter│ Camino aumentante               │ Long │ Δ  │ Flujo ac.│ Retroceso │")
    println("├───┼─────────────────────────────────┼──────┼────┼──────────┼───────────┤")
    for it in iters
        path = join(nombres[it.camino], "→")
        ret  = it.usa_retroceso ? "  SÍ ←" : "       "
        @printf("│%3d│ %-32s│ %4d │ %2d │ %8d │%s│\n",
                it.num, path, it.longitud, it.delta, it.flujo_ac, ret)
    end
    println("└───┴─────────────────────────────────┴──────┴────┴──────────┴───────────┘")
end

println("ford_fulkerson.jl cargado correctamente ✓")
