"""
edmonds_karp.jl
===============
Implementación del algoritmo de Edmonds-Karp (1972).
Especialización de Ford-Fulkerson que SIEMPRE usa BFS para encontrar
el camino aumentante más corto (en número de arcos).

Características:
- Registro de niveles BFS (distancia d[v] desde s en red residual)
- Animación de la onda BFS capa por capa
- Tabla de longitudes de caminos aumentantes
- Demostración del lema: longitudes nunca decrecen
- Modo interactivo paso a paso

Uso:
    include("edmonds_karp.jl")
    resultado = edmonds_karp(red, s, t)
    animar_edmonds_karp(red, s, t; archivo="ek.gif")
    edmonds_karp_interactivo(red, s, t)

Autores: Efrain Adolfo Alvarado Plasencia — UCuenca 2026
"""

using DataStructures
using Plots
using Printf

# Reutilizamos la estructura RedFlujo definida en ford_fulkerson.jl
# Si no se cargó antes, la definimos aquí:
if !@isdefined(RedFlujo)
    struct RedFlujo
        C       :: Matrix{Int}
        nombres :: Vector{String}
        pos     :: Vector{Tuple{Float64,Float64}}
        n       :: Int
        function RedFlujo(C, nombres, pos)
            n = size(C, 1)
            new(C, nombres, pos, n)
        end
    end
end

# ═══════════════════════════════════════════════════════════════════════
# BFS CON NIVELES
# ═══════════════════════════════════════════════════════════════════════

"""
    bfs_con_niveles(r_cap, s, t) → (camino, Δ, niveles)

Ejecuta BFS en la red residual y devuelve:
- `camino`: camino más corto de s a t (lista de nodos)
- `Δ`: cuello de botella del camino
- `niveles`: vector d[v] = distancia BFS desde s (Inf si no alcanzable)
"""
function bfs_con_niveles(r_cap::Matrix{Int}, s::Int, t::Int)
    n = size(r_cap, 1)
    d = fill(Inf, n)
    d[s] = 0.0
    padre = fill(-1, n)
    padre[s] = s
    cola = Queue{Int}()
    enqueue!(cola, s)
    encontrado = false

    while !isempty(cola)
        u = dequeue!(cola)
        for v in 1:n
            if isinf(d[v]) && r_cap[u,v] > 0
                d[v] = d[u] + 1
                padre[v] = u
                if v == t
                    encontrado = true
                    break
                end
                enqueue!(cola, v)
            end
        end
        encontrado && break
    end

    !encontrado && return (Int[], 0, d)

    # reconstruir camino
    camino = Int[]
    v = t
    while v != padre[v]
        pushfirst!(camino, v)
        v = padre[v]
    end
    pushfirst!(camino, s)

    Δ = minimum(r_cap[camino[i], camino[i+1]] for i in 1:length(camino)-1)
    return (camino, Δ, d)
end

# ═══════════════════════════════════════════════════════════════════════
# ESTRUCTURA DE ITERACIÓN EK
# ═══════════════════════════════════════════════════════════════════════

struct IteracionEK
    num      :: Int
    camino   :: Vector{Int}
    longitud :: Int     # d(t) = número de arcos del camino
    delta    :: Int
    flujo_ac :: Int
    niveles  :: Vector{Float64}   # d[v] en esta iteración
    usa_retroceso :: Bool
end

# ═══════════════════════════════════════════════════════════════════════
# ALGORITMO DE EDMONDS-KARP
# ═══════════════════════════════════════════════════════════════════════

"""
    edmonds_karp(red, s, t; verbose=true)
        → (flujo_maximo, flujo_f, corte_min, iteraciones)

Ejecuta el algoritmo de Edmonds-Karp sobre la red `red`.
Idéntico a Ford-Fulkerson pero con BFS garantizado en cada iteración.
Complejidad: O(V · E²) — independiente de los valores de capacidad.
"""
function edmonds_karp(red::RedFlujo, s::Int, t::Int; verbose::Bool = true)
    n = red.n
    C = red.C
    r_cap = copy(C)
    flujo_f = zeros(Int, n, n)
    flujo_total = 0
    iteraciones = IteracionEK[]
    iter = 0

    if verbose
        println("\n" * "="^65)
        println("Edmonds-Karp (BFS garantizado)")
        println("Red: $(n) nodos, s=$(red.nombres[s]), t=$(red.nombres[t])")
        println("="^65)
        println("Iter │ Camino                     │Long│ Δ  │Flujo ac.│d(t)│")
        println("─"^65)
    end

    while true
        camino, Δ, niveles = bfs_con_niveles(r_cap, s, t)
        isempty(camino) && break
        iter += 1
        flujo_total += Δ

        usa_ret = any(C[camino[i], camino[i+1]] == 0 for i in 1:length(camino)-1)
        long = length(camino) - 1

        push!(iteraciones, IteracionEK(
            iter, copy(camino), long, Δ, flujo_total, niveles, usa_ret
        ))

        if verbose
            path_str = join(red.nombres[camino], "→")
            dt = Int(niveles[t])
            ret_str = usa_ret ? " ←RET" : ""
            @printf("  %3d │ %-27s│%4d│ %2d │%9d│%4d│%s\n",
                    iter, path_str, long, Δ, flujo_total, dt, ret_str)
        end

        for i in 1:length(camino)-1
            u, v = camino[i], camino[i+1]
            r_cap[u,v] -= Δ; r_cap[v,u] += Δ
            cancelar = min(Δ, flujo_f[v,u])
            flujo_f[v,u] -= cancelar
            flujo_f[u,v] += Δ - cancelar
        end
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
    S_set = findall(alcanzable); T_set = findall(.!alcanzable)

    if verbose
        println("─"^65)
        @printf("Flujo máximo |f*| = %d   (%d iteraciones)\n", flujo_total, iter)
        println("Corte mínimo: S={$(join(red.nombres[S_set], ","))} → T={$(join(red.nombres[T_set], ","))}")
        println("="^65)

        # Verificar propiedad de no-decrecimiento de longitudes
        longs = [it.longitud for it in iteraciones]
        if issorted(longs)
            println("✓ Lema verificado: longitudes de caminos NO DECRECEN: $(join(longs, " ≤ "))")
        else
            println("⚠ Advertencia: longitudes no monótonas (verificar): $(join(longs, ", "))")
        end
    end

    return (flujo_total, flujo_f, (S_set, T_set), iteraciones)
end

# ═══════════════════════════════════════════════════════════════════════
# VISUALIZACIÓN CON ONDA BFS
# ═══════════════════════════════════════════════════════════════════════

"""
    dibujar_ek(red, flujo_f, r_cap, camino, niveles, iter, flujo_total; ...)

Dibuja la red con los niveles BFS d[v] anotados bajo cada nodo.
Los nodos se colorean por nivel (capa BFS).
"""
function dibujar_ek(red::RedFlujo, flujo_f::Matrix{Int}, r_cap::Matrix{Int},
                    camino::Vector{Int}, niveles::Vector{Float64},
                    iter::Int, flujo_total::Int;
                    titulo::String = "",
                    corte::Union{Tuple, Nothing} = nothing)

    n = red.n
    xs = [p[1] for p in red.pos]
    ys = [p[2] for p in red.pos]

    # colores por nivel (onda BFS)
    niveles_finitos = filter(isfinite, niveles)
    max_nivel = isempty(niveles_finitos) ? 0 : Int(maximum(niveles_finitos))
    palette_bfs = cgrad(:blues, max_nivel + 2)

    plt = plot(; size=(900,600), background_color=:white,
               title = isempty(titulo) ? "Edmonds-Karp — iter $iter  |f|=$flujo_total" : titulo,
               titlefontsize=12, legend=false, axis=false, grid=false,
               xlims=(minimum(xs)-0.5, maximum(xs)+0.5),
               ylims=(minimum(ys)-0.55, maximum(ys)+0.4))

    # resaltar corte
    if !isnothing(corte)
        S_set, _ = corte
        for i in S_set
            scatter!(plt, [xs[i]], [ys[i]], ms=24,
                     color=RGBA(0.1,0.4,0.9,0.2), markerstrokewidth=0)
        end
    end

    camino_arcos = Set{Tuple{Int,Int}}()
    if length(camino) >= 2
        for i in 1:length(camino)-1
            push!(camino_arcos, (camino[i], camino[i+1]))
        end
    end

    # arcos
    for i in 1:n, j in 1:n
        (red.C[i,j] == 0 && r_cap[i,j] == 0) && continue
        x1, y1 = red.pos[i]; x2, y2 = red.pos[j]
        dx = x2-x1; dy = y2-y1; len = sqrt(dx^2+dy^2)+1e-9
        px = -dy/len*0.06; py = dx/len*0.06
        if red.C[j,i] > 0
            mx1=x1+px; my1=y1+py; mx2=x2+px; my2=y2+py
        else
            mx1=x1; my1=y1; mx2=x2; my2=y2
        end
        en_camino   = (i,j) in camino_arcos
        tiene_flujo = flujo_f[i,j] > 0
        es_retroceso = red.C[i,j] == 0
        color_arco = en_camino && es_retroceso ? :darkorange :
                     en_camino ? :crimson :
                     tiene_flujo ? :royalblue : :gray70
        grosor = en_camino ? 3.0 : (tiene_flujo ? 2.0 : 1.0)
        plot!(plt, [mx1,mx2], [my1,my2]; color=color_arco, linewidth=grosor, arrow=(:closed,0.4))
        mx = (mx1+mx2)/2 - dy/len*0.13
        my = (my1+my2)/2 + dx/len*0.13
        cap = red.C[i,j]; f = flujo_f[i,j]
        lbl = cap > 0 ? "$(f)/$(cap)" : "$(r_cap[i,j])*"
        annotate!(plt, mx, my, text(lbl, 8, color_arco, :center))
    end

    # nodos con color por nivel BFS
    for i in 1:n
        x, y = red.pos[i]
        en_cam = i in camino
        niv = Int(isfinite(niveles[i]) ? niveles[i] : -1)

        nc = if length(camino) > 0 && i == camino[1]
            :green3
        elseif length(camino) > 0 && i == camino[end]
            :firebrick
        elseif en_cam
            :salmon
        elseif niv >= 0
            palette_bfs[niv + 1]
        else
            :white
        end

        scatter!(plt, [x], [y]; ms=20, color=nc,
                 markerstrokecolor=:navy, markerstrokewidth=2)
        annotate!(plt, x, y, text(red.nombres[i], 9, :navy, :bold, :center))

        # mostrar d[v] bajo el nodo
        d_str = isfinite(niveles[i]) ? "d=$(Int(niveles[i]))" : "d=∞"
        annotate!(plt, x, y - 0.25, text(d_str, 8, :gray40, :center))
    end

    return plt
end

# ═══════════════════════════════════════════════════════════════════════
# ANIMACIÓN GIF
# ═══════════════════════════════════════════════════════════════════════

"""
    animar_edmonds_karp(red, s, t; archivo="ek.gif", fps=1)

Genera un GIF animado de Edmonds-Karp. Cada fotograma muestra:
- El camino aumentante actual (en rojo)
- Los niveles BFS d[v] bajo cada nodo
- El estado del flujo en cada arco
"""
function animar_edmonds_karp(red::RedFlujo, s::Int, t::Int;
                              archivo::String = "ek.gif",
                              fps::Int = 1)
    n = red.n
    r_cap = copy(red.C)
    flujo_f = zeros(Int, n, n)
    flujo_total = 0
    anim = Animation()

    # estado inicial
    _, _, d0 = bfs_con_niveles(r_cap, s, t)
    plt = dibujar_ek(red, flujo_f, r_cap, Int[], d0, 0, 0;
                     titulo="Edmonds-Karp — Estado inicial")
    frame(anim, plt)

    iter = 0
    while true
        camino, Δ, niveles = bfs_con_niveles(r_cap, s, t)
        isempty(camino) && break
        iter += 1
        flujo_total += Δ

        plt = dibujar_ek(red, flujo_f, r_cap, camino, niveles, iter, flujo_total;
                         titulo="EK iter $iter: $(join(red.nombres[camino],"→"))  d(t)=$(Int(niveles[t]))  Δ=$Δ  |f|=$flujo_total")
        frame(anim, plt)

        for i in 1:length(camino)-1
            u, v = camino[i], camino[i+1]
            r_cap[u,v] -= Δ; r_cap[v,u] += Δ
            cancelar = min(Δ, flujo_f[v,u])
            flujo_f[v,u] -= cancelar
            flujo_f[u,v] += Δ - cancelar
        end
    end

    # corte mínimo final
    alcanzable = falses(n); pila=[s]; alcanzable[s]=true
    while !isempty(pila)
        u=pop!(pila)
        for v in 1:n
            if !alcanzable[v] && r_cap[u,v]>0
                alcanzable[v]=true; push!(pila,v)
            end
        end
    end
    corte = (findall(alcanzable), findall(.!alcanzable))
    d_final = fill(Inf, n)

    plt = dibujar_ek(red, flujo_f, r_cap, Int[], d_final, iter, flujo_total;
                     titulo="EK FINAL  |f*|=$flujo_total  — Corte mínimo",
                     corte=corte)
    frame(anim, plt); frame(anim, plt)

    gif(anim, archivo; fps=fps)
    println("GIF guardado: $archivo")
end

# ═══════════════════════════════════════════════════════════════════════
# MODO INTERACTIVO
# ═══════════════════════════════════════════════════════════════════════

"""
    edmonds_karp_interactivo(red, s, t)

Modo interactivo paso a paso para Edmonds-Karp.
Muestra d[v] bajo cada nodo y avanza con [Enter].
"""
function edmonds_karp_interactivo(red::RedFlujo, s::Int, t::Int)
    n = red.n
    r_cap = copy(red.C)
    flujo_f = zeros(Int, n, n)
    flujo_total = 0
    iter = 0
    longs_prev = Int[]

    println("\nMODO INTERACTIVO — Edmonds-Karp")
    println("  d[v] = distancia BFS (nodos más cercanos a s se procesan primero)")
    println("  El camino siempre tiene exactamente d(t) arcos.")
    println("  Presiona [Enter] para avanzar, 'q' para salir.")
    println("─"^55)

    _, _, d0 = bfs_con_niveles(r_cap, s, t)
    plt = dibujar_ek(red, flujo_f, r_cap, Int[], d0, 0, 0; titulo="Estado inicial")
    display(plt)
    print("→ [Enter]..."); readline() == "q" && return

    while true
        camino, Δ, niveles = bfs_con_niveles(r_cap, s, t)
        isempty(camino) && break
        iter += 1
        flujo_total += Δ
        long = length(camino)-1
        push!(longs_prev, long)
        usa_ret = any(red.C[camino[i], camino[i+1]] == 0 for i in 1:length(camino)-1)

        println("\n  Iter $iter:")
        println("    Camino: $(join(red.nombres[camino], " → "))")
        println("    d(t) = $(Int(niveles[t])) arcos (longitud del camino)")
        println("    Δ = $Δ  |  Flujo acumulado = $flujo_total")
        println("    Niveles BFS: $(join(["$(red.nombres[i])=d$(isfinite(niveles[i]) ? Int(niveles[i]) : "∞")" for i in 1:n], ", "))")
        usa_ret && println("    ⚠ USA ARCO DE RETROCESO")
        if length(longs_prev) > 1
            issorted(longs_prev) ?
                println("    ✓ Longitud no decrece: $(join(longs_prev, " ≤ "))") :
                println("    ! Longitudes: $(join(longs_prev, ", "))")
        end

        plt = dibujar_ek(red, flujo_f, r_cap, camino, niveles, iter, flujo_total)
        display(plt)

        for i in 1:length(camino)-1
            u,v=camino[i],camino[i+1]
            r_cap[u,v]-=Δ; r_cap[v,u]+=Δ
            cancelar = min(Δ, flujo_f[v,u])
            flujo_f[v,u] -= cancelar
            flujo_f[u,v] += Δ - cancelar
        end

        print("→ [Enter]..."); readline() == "q" && return
    end

    alcanzable=falses(n); pila=[s]; alcanzable[s]=true
    while !isempty(pila)
        u=pop!(pila)
        for v in 1:n
            if !alcanzable[v] && r_cap[u,v]>0; alcanzable[v]=true; push!(pila,v); end
        end
    end
    corte=(findall(alcanzable), findall(.!alcanzable))
    println("\n  TERMINADO. |f*| = $flujo_total  ($iter iteraciones)")
    println("  Corte mínimo: S={$(join(red.nombres[corte[1]], ","))} → T={$(join(red.nombres[corte[2]], ","))}")

    plt = dibujar_ek(red, flujo_f, r_cap, Int[], fill(Inf,n), iter, flujo_total;
                     titulo="FINAL |f*|=$flujo_total", corte=corte)
    display(plt)
end

# ═══════════════════════════════════════════════════════════════════════
# TABLA
# ═══════════════════════════════════════════════════════════════════════

function tabla_iteraciones_ek(iters::Vector{IteracionEK}, nombres::Vector{String})
    println("\n┌───┬─────────────────────────────────┬──────┬────┬──────────┬───────┐")
    println("│Iter│ Camino aumentante               │d(t)  │ Δ  │ Flujo ac.│ Retr. │")
    println("├───┼─────────────────────────────────┼──────┼────┼──────────┼───────┤")
    for it in iters
        path = join(nombres[it.camino], "→")
        ret  = it.usa_retroceso ? " SÍ ←" : "      "
        @printf("│%3d│ %-32s│ %4d │ %2d │ %8d │%s│\n",
                it.num, path, it.longitud, it.delta, it.flujo_ac, ret)
    end
    println("└───┴─────────────────────────────────┴──────┴────┴──────────┴───────┘")

    longs = [it.longitud for it in iters]
    println("Longitudes: $(join(longs, ", "))")
    issorted(longs) && println("✓ Propiedad verificada: longitudes no decrecen.")
end

println("edmonds_karp.jl cargado correctamente ✓")
