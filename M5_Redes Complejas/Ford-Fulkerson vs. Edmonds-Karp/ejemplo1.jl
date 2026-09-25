"""
ejemplo1.jl — Ford-Fulkerson
============================
Ejecuta dos redes de ejemplo:
  1. Red clásica CLRS (Cormen et al.) — flujo máximo = 23
  2. Red zigzag con arco trampa para M ∈ {10, 100, 1000, 10000}

Uso:
    cd ford-fulkerson
    julia --project=. ejemplo1.jl
"""

include("ford_fulkerson.jl")

# ═══════════════════════════════════════════════════════════════════════
# 1. RED CLRS (Figura 26.1 de Cormen et al.)
# ═══════════════════════════════════════════════════════════════════════
println("\n" * "█"^60)
println("█  RED CLRS — Cormen et al. Fig. 26.1  (flujo máximo = 23)")
println("█"^60)

C_clrs = zeros(Int, 6, 6)
#          s  v1  v2  v3  v4   t
C_clrs[1,2] = 16  # s  → v1
C_clrs[1,3] = 13  # s  → v2
C_clrs[2,3] = 10  # v1 → v2
C_clrs[2,4] = 12  # v1 → v3
C_clrs[3,2] =  4  # v2 → v1  (arco anti-paralelo)
C_clrs[3,5] = 14  # v2 → v4
C_clrs[4,3] =  9  # v3 → v2
C_clrs[4,6] = 20  # v3 → t
C_clrs[5,4] =  7  # v4 → v3
C_clrs[5,6] =  4  # v4 → t

nombres_clrs = ["s", "v1", "v2", "v3", "v4", "t"]
pos_clrs = [
    (0.0, 1.5),   # s
    (1.5, 3.0),   # v1
    (1.5, 0.0),   # v2
    (3.0, 3.0),   # v3
    (3.0, 0.0),   # v4
    (4.5, 1.5),   # t
]

red_clrs = RedFlujo(C_clrs, nombres_clrs, pos_clrs)

# --- DFS ---
println("\n◆ Ford-Fulkerson DFS:")
flujo_dfs, f_dfs, corte_dfs, iters_dfs = ford_fulkerson(red_clrs, 1, 6; metodo=:dfs)
println("\nTabla detallada DFS:")
tabla_iteraciones(iters_dfs, nombres_clrs)

# --- BFS ---
println("\n◆ Ford-Fulkerson BFS:")
flujo_bfs, f_bfs, corte_bfs, iters_bfs = ford_fulkerson(red_clrs, 1, 6; metodo=:bfs)
println("\nTabla detallada BFS:")
tabla_iteraciones(iters_bfs, nombres_clrs)

# --- Comparación final ---
println("\n◆ Comparación DFS vs BFS — Red CLRS:")
println("  DFS: $(length(iters_dfs)) iteraciones, flujo = $flujo_dfs")
println("  BFS: $(length(iters_bfs)) iteraciones, flujo = $flujo_bfs")
println("  Corte mínimo DFS: S={$(join(nombres_clrs[corte_dfs[1]], ","))} → cap=$(sum(C_clrs[u,v] for u in corte_dfs[1] for v in corte_dfs[2] if C_clrs[u,v]>0))")
println("  Corte mínimo BFS: S={$(join(nombres_clrs[corte_bfs[1]], ","))} → cap=$(sum(C_clrs[u,v] for u in corte_bfs[1] for v in corte_bfs[2] if C_clrs[u,v]>0))")

# --- Generar GIFs ---
println("\n◆ Generando animaciones GIF...")
animar_ford_fulkerson(red_clrs, 1, 6; metodo=:dfs, archivo="ff_clrs_dfs.gif", fps=1)
animar_ford_fulkerson(red_clrs, 1, 6; metodo=:bfs, archivo="ff_clrs_bfs.gif", fps=1)
println("  Archivos: ff_clrs_dfs.gif, ff_clrs_bfs.gif")

# ═══════════════════════════════════════════════════════════════════════
# 2. RED ZIGZAG — Experimento Parte 2
# ═══════════════════════════════════════════════════════════════════════
println("\n" * "█"^60)
println("█  EXPERIMENTO ZIGZAG — Parte 2")
println("█"^60)
println("   Nodos: s, u, v, t")
println("   s→u: M,  s→v: M  (rutas de capacidad alta)")
println("   u→v: 1  (arco trampa de capacidad 1)")
println("   u→t: M,  v→t: M")

println("\n┌──────┬───────────┬───────────────┬─────────────────────────┐")
println("│  M   │  Método   │  Iteraciones  │  Observación            │")
println("├──────┼───────────┼───────────────┼─────────────────────────┤")

for M in [10, 100, 1000, 10000]
    Cz = zeros(Int, 4, 4)
    Cz[1,2] = M   # s → u
    Cz[1,3] = M   # s → v
    Cz[2,3] = 1   # u → v  (arco trampa)
    Cz[2,4] = M   # u → t
    Cz[3,4] = M   # v → t

    red_z = RedFlujo(
        Cz,
        ["s","u","v","t"],
        [(0.0,1.0),(1.2,2.0),(1.2,0.0),(2.4,1.0)]
    )

    # DFS estándar
    fz_dfs, _, _, iz_dfs = ford_fulkerson(red_z, 1, 4; metodo=:dfs, verbose=false)
    n_dfs = length(iz_dfs)

    # DFS inverso
    fz_inv, _, _, iz_inv = ford_fulkerson(red_z, 1, 4; metodo=:dfs, verbose=false, usar_inverso=true)
    n_inv = length(iz_inv)

    # BFS (Edmonds-Karp)
    fz_bfs, _, _, iz_bfs = ford_fulkerson(red_z, 1, 4; metodo=:bfs, verbose=false)
    n_bfs = length(iz_bfs)

    # Peor caso teórico: selección ADVERSARIA de caminos aumentantes.
    # No es un DFS real — alterna a propósito s→u→v→t y s→v→u→t para
    # forzar que el arco trampa (capacidad 1) se recicle en cada paso,
    # obligando a 2M incrementos de tamaño Δ=1. Esto es lo que demuestra
    # la cota O(E·|f*|) de Ford-Fulkerson en el peor caso posible.
    rc_adv = copy(Cz)
    flujo_adv = 0
    n_adv = 0
    paridad = true
    while true
        camino = paridad ? [1,2,3,4] : [1,3,2,4]   # s-u-v-t  /  s-v-u-t
        Δ = minimum(rc_adv[camino[i], camino[i+1]] for i in 1:length(camino)-1)
        Δ <= 0 && break
        for i in 1:length(camino)-1
            uu, vv = camino[i], camino[i+1]
            rc_adv[uu,vv] -= Δ
            rc_adv[vv,uu] += Δ
        end
        flujo_adv += Δ
        n_adv += 1
        paridad = !paridad
    end

    @printf("│%6d│  DFS std  │  %12d │  flujo=%d\n", M, n_dfs, fz_dfs)
    @printf("│%6d│  DFS inv  │  %12d │  flujo=%d\n", M, n_inv, fz_inv)
    @printf("│%6d│  BFS(EK)  │  %12d │  inmune al arco trampa\n", M, n_bfs)
    @printf("│%6d│  ADVERSARIO│ %12d │  peor caso teórico, flujo=%d\n", M, n_adv, flujo_adv)
    println("├──────┼───────────┼───────────────┼─────────────────────────┤")
end

println("└──────┴───────────┴───────────────┴─────────────────────────┘")

println("""
◆ Análisis del experimento zigzag:
   • DFS estándar (orden de nodos 1..n): con esta red de 4 nodos, el
     DFS usa el arco trampa u→v UNA vez (camino s→u→v→t), pero en la
     siguiente iteración s→u sigue teniendo capacidad libre y, al
     encontrar u→v saturado, el DFS retrocede y toma el atajo u→t
     completo en un solo paso grande. Por eso el resultado empírico
     es constante (4 iteraciones), NO crece con M en esta red.
   • DFS inverso (orden n:-1:1): por la misma razón, converge incluso
     más rápido aquí (2 iteraciones), sin depender de M.
   • BFS (Edmonds-Karp): SIEMPRE usa solo 2 iteraciones, sin importar M.
     La razón: BFS encuentra caminos de longitud mínima. Los caminos
     directos s→u→t y s→v→t tienen longitud 2 (2 arcos), mientras
     que s→u→v→t tiene longitud 3. BFS nunca toca el arco trampa.
   • Peor caso ADVERSARIO (no es DFS real): la cota teórica de
     O(E·|f*|) de Ford-Fulkerson SÍ se alcanza, pero requiere una
     selección adversaria de caminos que alterna deliberadamente
     s→u→v→t y s→v→u→t. Cada paso B "recicla" la capacidad del arco
     trampa (cancela el flujo previo vía el arco residual v→u),
     permitiendo que el paso A lo vuelva a usar. Esto fuerza
     exactamente 2M iteraciones de Δ=1, confirmado arriba.
   • Conclusión: un DFS determinista con orden fijo de vecinos no
     necesariamente cae en el peor caso — depende de la estructura
     exacta de la red. Pero como Ford-Fulkerson admite CUALQUIER
     camino aumentante válido, su cota de peor caso O(E·|f*|) sigue
     siendo real (demostrada por el adversario), mientras que
     Edmonds-Karp la evita siempre gracias a su cota O(V·E²),
     independiente de las capacidades.
""")

println("ejemplo1.jl (Ford-Fulkerson) completado ✓")
