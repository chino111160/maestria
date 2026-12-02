"""
mi_red.jl — Parte 3: Red Propia Original
=========================================
Red de flujo diseñada para SynchroCity (Cuenca — tráfico urbano).
Modela el flujo de vehículos a través de intersecciones clave del
centro histórico de Cuenca, Ecuador.

Características que cumple la actividad (Parte 3):
  ✓ Mínimo 8 nodos: 9 nodos (s, n1–n7, t)
  ✓ Mínimo 12 arcos: 15 arcos
  ✓ Par anti-paralelo: n2↔n4 (calle bidireccional)
  ✓ Al menos un arco de retroceso (DFS): n4→n2 en camino aumentante
  ✓ BFS y DFS tienen DIFERENTE número de iteraciones

Uso:
    cd red-propia
    julia --project=. mi_red.jl
"""

# Importar ambos algoritmos
push!(LOAD_PATH, "../ford-fulkerson")
push!(LOAD_PATH, "../edmonds-karp")
include("../ford-fulkerson/ford_fulkerson.jl")
include("../edmonds-karp/edmonds_karp.jl")

# ═══════════════════════════════════════════════════════════════════════
# DEFINICIÓN DE LA RED PROPIA
# ═══════════════════════════════════════════════════════════════════════

println("\n" * "═"^65)
println("  RED PROPIA SYNCHROCITY — Flujo vehicular Cuenca")
println("  9 nodos  ·  15 arcos  ·  Arcos anti-paralelos: n2↔n4")
println("═"^65)
println("""
  Interpretación:
    s   = Fuente de tráfico (acceso norte de la ciudad)
    n1  = Intersección Gran Colombia / Padre Aguirre
    n2  = Intersección Sucre / Benigno Malo (cámara v1) ← observada
    n3  = Intersección Bolívar / Luis Cordero
    n4  = Intersección Mariscal Lamar / Benigno Malo (cámara v2) ← observada
    n5  = Intersección Sangurima / Hermano Miguel
    n6  = Intersección 12 de Abril / Unidad Nacional
    n7  = Intersección Huayna Cápac / Av. Solano
    t   = Sumidero de tráfico (salida sur de la ciudad)

  Capacidades en [veh/min] estimadas con datos EMOV-EP
  Los arcos n2→n4 y n4→n2 son anti-paralelos (calle bidireccional)
""")

# Índices: 1=s, 2=n1, 3=n2, 4=n3, 5=n4, 6=n5, 7=n6, 8=n7, 9=t
n_nodos = 9
C = zeros(Int, n_nodos, n_nodos)

# Arcos de entrada (desde s)
C[1,2] = 10   # s  → n1
C[1,3] = 12   # s  → n2   (cámara v1)

# Capa 1 → Capa 2
C[2,3] =  5   # n1 → n2
C[2,5] =  8   # n1 → n4   (cámara v2)
C[3,4] =  7   # n2 → n3
C[3,5] =  6   # n2 → n4   ← arco ANTI-PARALELO (1)
C[5,3] =  4   # n4 → n2   ← arco ANTI-PARALELO (2)  ← usará arco retroceso

# Capa 2 → Capa 3
C[4,6] =  9   # n3 → n5
C[4,7] =  5   # n3 → n6
C[5,6] =  7   # n4 → n5
C[5,8] =  6   # n4 → n7
C[6,7] =  3   # n5 → n6

# Capa 3 → t
C[6,9] =  8   # n5 → t
C[7,9] = 11   # n6 → t
C[8,9] =  7   # n7 → t

nombres = ["s","n1","n2","n3","n4","n5","n6","n7","t"]

# Posiciones (x,y) para visualización
pos = [
    (0.0, 2.0),   # s
    (1.2, 3.5),   # n1
    (1.2, 1.0),   # n2   (cámara v1)
    (2.4, 3.0),   # n3
    (2.4, 1.0),   # n4   (cámara v2)
    (3.6, 2.8),   # n5
    (3.6, 1.2),   # n6
    (3.6, 0.0),   # n7
    (5.0, 1.8),   # t
]

red_propia = RedFlujo(C, nombres, pos)

println("Arcos de la red:")
println("  (arcos anti-paralelos marcados con ◄►)")
for i in 1:n_nodos, j in 1:n_nodos
    C[i,j] > 0 || continue
    antipar = C[j,i] > 0 ? " ◄►" : ""
    println("  $(nombres[i]) → $(nombres[j]) : capacidad $(C[i,j])$antipar")
end

# ═══════════════════════════════════════════════════════════════════════
# EJECUTAR AMBOS ALGORITMOS
# ═══════════════════════════════════════════════════════════════════════

println("\n" * "─"^65)
println("▶ FORD-FULKERSON DFS:")
flujo_dfs, f_dfs, corte_dfs, iters_dfs = ford_fulkerson(red_propia, 1, 9; metodo=:dfs)
println("\nTabla DFS:")
tabla_iteraciones(iters_dfs, nombres)

println("\n" * "─"^65)
println("▶ FORD-FULKERSON BFS (= Edmonds-Karp):")
flujo_bfs, f_bfs, corte_bfs, iters_bfs = ford_fulkerson(red_propia, 1, 9; metodo=:bfs)
println("\nTabla BFS:")
tabla_iteraciones(iters_bfs, nombres)

println("\n" * "─"^65)
println("▶ EDMONDS-KARP (con niveles BFS):")
flujo_ek, f_ek, corte_ek, iters_ek = edmonds_karp(red_propia, 1, 9)
println("\nTabla EK:")
tabla_iteraciones_ek(iters_ek, nombres)

# ═══════════════════════════════════════════════════════════════════════
# COMPARACIÓN Y VERIFICACIÓN
# ═══════════════════════════════════════════════════════════════════════

println("\n" * "═"^65)
println("◆ COMPARACIÓN FINAL")
println("═"^65)
@printf("  DFS:  %d iteraciones  |  flujo máximo = %d\n", length(iters_dfs), flujo_dfs)
@printf("  BFS:  %d iteraciones  |  flujo máximo = %d\n", length(iters_bfs), flujo_bfs)

dif = length(iters_dfs) != length(iters_bfs)
println(dif ? "  ✓ Iteraciones DIFERENTES (requerido por Parte 3)" :
               "  ⚠ Iteraciones iguales — ajustar red si es necesario")

# Verificar uso de arco de retroceso
ret_dfs = filter(it -> it.usa_retroceso, iters_dfs)
ret_bfs = filter(it -> it.usa_retroceso, iters_bfs)
!isempty(ret_dfs) && println("  ✓ DFS usa arco de retroceso en iters: $(join([it.num for it in ret_dfs], ", "))")
!isempty(ret_bfs) && println("  ✓ BFS usa arco de retroceso en iters: $(join([it.num for it in ret_bfs], ", "))")
isempty(ret_dfs) && isempty(ret_bfs) && println("  ⚠ Ningún arco de retroceso usado (verificar red)")

# Verificación manual del corte mínimo
println("\n◆ VERIFICACIÓN MANUAL DEL CORTE MÍNIMO:")
S_set, T_set = corte_dfs
cap_corte = sum(C[u,v] for u in S_set for v in T_set if C[u,v] > 0)
println("  S = {$(join(nombres[S_set], ", "))}")
println("  T = {$(join(nombres[T_set], ", "))}")
println("  Arcos del corte y capacidades:")
for u in S_set, v in T_set
    C[u,v] > 0 && println("    $(nombres[u]) → $(nombres[v])  :  $(C[u,v])")
end
println("  Capacidad total del corte = $cap_corte")
println("  Flujo máximo              = $flujo_dfs")
cap_corte == flujo_dfs ?
    println("  ✓ Verificado: capacidad corte = flujo máximo (Teorema max-flow min-cut)") :
    println("  ✗ Error: los valores no coinciden")

# ═══════════════════════════════════════════════════════════════════════
# FLUJOS ARCO POR ARCO
# ═══════════════════════════════════════════════════════════════════════
println("\n◆ FLUJOS FINALES ARCO POR ARCO:")
println("  Arco          │ DFS f/c  │ BFS f/c  │ ¿Iguales?")
println("  ─────────────┼──────────┼──────────┼─────────")
for i in 1:n_nodos, j in 1:n_nodos
    C[i,j] > 0 || continue
    fd = f_dfs[i,j]; fb = f_bfs[i,j]; c = C[i,j]
    eq = fd == fb ? "  ✓" : "  ✗"
    @printf("  %-5s → %-5s│ %3d / %3d│ %3d / %3d│%s\n",
            nombres[i], nombres[j], fd, c, fb, c, eq)
end
println("  Nota: flujos arco a arco pueden diferir aunque |f*| sea igual.")

# ═══════════════════════════════════════════════════════════════════════
# GENERAR ANIMACIONES GIF
# ═══════════════════════════════════════════════════════════════════════
println("\n◆ Generando animaciones GIF...")
animar_ford_fulkerson(red_propia, 1, 9; metodo=:dfs, archivo="red_propia_dfs.gif", fps=1)
animar_ford_fulkerson(red_propia, 1, 9; metodo=:bfs, archivo="red_propia_bfs.gif", fps=1)
animar_edmonds_karp(red_propia, 1, 9; archivo="red_propia_ek.gif", fps=1)
println("  Archivos generados: red_propia_dfs.gif, red_propia_bfs.gif, red_propia_ek.gif")

println("\nmi_red.jl completado ✓")
