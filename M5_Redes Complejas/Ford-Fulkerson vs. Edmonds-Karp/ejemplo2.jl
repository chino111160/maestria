"""
ejemplo1.jl — Edmonds-Karp
===========================
Ejecuta:
  1. Red clásica CLRS — flujo máximo = 23
  2. Red zigzag con arco trampa (M ∈ {10, 100, 1000, 10000})

Uso:
    cd edmonds-karp
    julia --project=. ejemplo1.jl
"""

include("edmonds_karp.jl")

# ═══════════════════════════════════════════════════════════════════════
# 1. RED CLRS
# ═══════════════════════════════════════════════════════════════════════
println("\n" * "█"^60)
println("█  RED CLRS — Edmonds-Karp  (flujo máximo esperado = 23)")
println("█"^60)

C_clrs = zeros(Int, 6, 6)
C_clrs[1,2]=16; C_clrs[1,3]=13
C_clrs[2,3]=10; C_clrs[2,4]=12
C_clrs[3,2]= 4; C_clrs[3,5]=14
C_clrs[4,3]= 9; C_clrs[4,6]=20
C_clrs[5,4]= 7; C_clrs[5,6]= 4

nombres_clrs = ["s","v1","v2","v3","v4","t"]
pos_clrs = [(0.0,1.5),(1.5,3.0),(1.5,0.0),(3.0,3.0),(3.0,0.0),(4.5,1.5)]
red_clrs = RedFlujo(C_clrs, nombres_clrs, pos_clrs)

flujo_ek, f_ek, corte_ek, iters_ek = edmonds_karp(red_clrs, 1, 6)

println("\nTabla de iteraciones Edmonds-Karp — Red CLRS:")
tabla_iteraciones_ek(iters_ek, nombres_clrs)

# ═══════════════════════════════════════════════════════════════════════
# 2. ZIGZAG — Parte 2
# ═══════════════════════════════════════════════════════════════════════
println("\n" * "█"^60)
println("█  ZIGZAG — Edmonds-Karp vs Ford-Fulkerson DFS")
println("█"^60)

println("\n┌──────┬─────────────┬─────────────┬───────────────────────────────┐")
println("│  M   │  EK (BFS)   │  FF (DFS)   │  Observación                  │")
println("├──────┼─────────────┼─────────────┼───────────────────────────────┤")

for M in [10, 100, 1000, 10000]
    Cz = zeros(Int, 4, 4)
    Cz[1,2]=M; Cz[1,3]=M
    Cz[2,3]=1; Cz[2,4]=M; Cz[3,4]=M

    red_z = RedFlujo(Cz, ["s","u","v","t"],
                     [(0.0,1.0),(1.2,2.0),(1.2,0.0),(2.4,1.0)])

    fek, _, _, iz_ek = edmonds_karp(red_z, 1, 4; verbose=false)

    # Simular DFS simple
    function ff_dfs_simple(C, s, t)
        n = size(C,1); rc = copy(C); iters = 0
        function dfs(rc, u, t, visitado, padre)
            visitado[u]=true; u==t && return true
            for v in 1:n
                if !visitado[v] && rc[u,v]>0
                    padre[v]=u; dfs(rc,v,t,visitado,padre) && return true
                end
            end
            return false
        end
        while true
            visitado=falses(n); padre=fill(-1,n); padre[s]=s
            !dfs(rc,s,t,visitado,padre) && break
            iters+=1
            v=t; Δ=typemax(Int)
            while v!=padre[v]; u=padre[v]; Δ=min(Δ,rc[u,v]); v=u; end
            v=t
            while v!=padre[v]; u=padre[v]; rc[u,v]-=Δ; rc[v,u]+=Δ; v=u; end
        end
        return iters
    end

    n_dfs = ff_dfs_simple(Cz, 1, 4)
    n_ek  = length(iz_ek)
    obs = "EK: $(n_ek) iters (constante)  |  DFS: $(n_dfs) iters (constante en esta red)"

    @printf("│%6d│  %9d  │  %9d  │  %-31s│\n", M, n_ek, n_dfs, obs)
end
println("└──────┴─────────────┴─────────────┴───────────────────────────────┘")

println("""
◆ Conclusión del experimento zigzag:
  Edmonds-Karp siempre converge en 2 iteraciones para esta red,
  SIN IMPORTAR el valor de M (confirmado arriba).

  El DFS simple (orden de nodos 1..n) usa el arco trampa u→v UNA
  vez (camino s→u→v→t), pero en la siguiente iteración s→u sigue
  teniendo capacidad libre y, al encontrar u→v saturado, retrocede
  y toma el atajo u→t completo en un solo paso grande. Por eso el
  resultado empírico es constante (4 iteraciones) y NO crece con M
  en esta red concreta — el DFS determinista no cae automáticamente
  en el peor caso.

  El verdadero peor caso teórico de O(E·|f*|) SÍ existe, pero requiere
  una selección ADVERSARIA de caminos que alterne deliberadamente
  s→u→v→t y s→v→u→t (cada paso recicla la capacidad del arco trampa
  vía el arco residual), forzando 2M iteraciones de Δ=1. Ver la
  demostración explícita de este caso en ejemplo1.jl.

  ¿Por qué EK es inmune?
  El BFS encuentra el camino s→u→t (longitud 2) y s→v→t (longitud 2)
  ANTES de considerar s→u→v→t (longitud 3). El arco trampa solo
  aparece en caminos de longitud 3, que BFS pospone hasta que los
  de longitud 2 estén saturados.

  Relación con la cota O(V·E²):
  EK garantiza que la longitud de los caminos no decrece entre
  iteraciones (lema de monotonicidad). Esto limita el número de
  veces que cada arco puede ser el cuello de botella a O(V),
  y como hay O(E) arcos, el total de iteraciones es O(V·E).
  Junto con el costo O(E) por BFS, la complejidad total es O(V·E²).
""")

# GIF
println("◆ Generando GIF de Edmonds-Karp sobre red CLRS...")
animar_edmonds_karp(red_clrs, 1, 6; archivo="ek_clrs.gif", fps=1)

println("\nejemplo1.jl (Edmonds-Karp) completado ✓")
