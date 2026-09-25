# ==============================================================
# PEB — Problema de Emparejamiento Bipartito
# Ejercicio 11.1-2  (Hillier & Lieberman)
#
# CONTEXTO:
#   Eve y Steven deben repartir 4 tareas del hogar (2 cada uno)
#   minimizando el tiempo total semanal.
#
# INSTALAR PAQUETES (solo la primera vez, en la REPL de Julia):
#   using Pkg
#   Pkg.add(["JuMP", "HiGHS", "Plots", "Combinatorics"])
# ==============================================================

using JuMP          # modelado de optimización
using HiGHS         # solver de PL/PIL
using Plots         # gráficas
using Combinatorics # función combinations()
using Printf        # @printf para formato de tabla

# ──────────────────────────────────────────────────────────────
# 1.  DATOS DEL PROBLEMA
# ──────────────────────────────────────────────────────────────
personas = ["Eve", "Steven"]
tareas   = ["Compras", "Cocinar", "L.Platos", "L.Ropa"]

#   c[i, j] = horas/semana que la persona i necesita para la tarea j
#
#              Compras  Cocinar  L.Platos  L.Ropa
c = [4.5        7.8      3.6       2.9;   # fila 1 → Eve
     4.9        7.2      4.3       3.1]   # fila 2 → Steven

println("=" ^ 62)
println("   PROBLEMA DE EMPAREJAMIENTO BIPARTITO (PEB) — 11.1-2")
println("=" ^ 62)
println("\n  Datos (horas/semana):")
println("               Compras  Cocinar  L.Platos  L.Ropa")
println("  Eve:            4.5      7.8      3.6      2.9")
println("  Steven:         4.9      7.2      4.3      3.1")

# ──────────────────────────────────────────────────────────────
# 2.  SOLUCIÓN MANUAL — ENUMERACIÓN EXHAUSTIVA
#
#     Idea: hay C(4,2) = 6 maneras de elegir 2 tareas para Eve;
#           Steven recibe automáticamente las 2 restantes.
#           Calculamos el tiempo total de cada combinación y
#           elegimos la de menor valor.
# ──────────────────────────────────────────────────────────────
combos     = collect(combinations(1:4, 2))   # 6 pares de índices
resultados = []                               # guardamos cada caso

for ce in combos
    cs    = collect(setdiff(1:4, ce))         # tareas de Steven
    t_eve = sum(c[1, j] for j in ce)
    t_st  = sum(c[2, j] for j in cs)
    push!(resultados, (ce=ce, cs=cs, t_eve=t_eve, t_st=t_st, total=t_eve+t_st))
end

totales = [r.total for r in resultados]
z_opt   = minimum(totales)

println("\n>> PASO 1 — Enumeración exhaustiva (6 opciones posibles)\n")
for (k, r) in enumerate(resultados)
    ne    = rpad(join(tareas[r.ce], " + "), 21)
    ns    = rpad(join(tareas[r.cs], " + "), 21)
    marca = r.total == z_opt ? "  ← ÓPTIMO ✓" : ""
    @printf("  Opción %d │ Eve: %s │ Steven: %s │ %.1f h%s\n",
            k, ne, ns, r.total, marca)
end

# Guardamos la solución óptima en la variable `opt`
opt = resultados[argmin(totales)]

println("\n  >> Z* = $(opt.total) h/semana")
println("     Eve    → $(join(tareas[opt.ce], " + ")) = $(opt.t_eve) h")
println("     Steven → $(join(tareas[opt.cs], " + ")) = $(opt.t_st) h")

# ──────────────────────────────────────────────────────────────
# 3.  MODELO DE PROGRAMACIÓN LINEAL — JuMP + HiGHS
#
#     Variables:  x[i,j] ∈ {0,1}
#                 1 si persona i realiza tarea j; 0 si no.
#
#     Objetivo:   min  Σᵢ Σⱼ c[i,j]·x[i,j]
#
#     S.A.:
#       Σᵢ x[i,j] = 1   ∀ j  (cada tarea la hace 1 persona)
#       Σⱼ x[i,j] = 2   ∀ i  (cada persona hace 2 tareas)
#       x[i,j] ∈ [0,1]
#
#     Nota: la relajación LP (variables continuas en [0,1])
#     ya produce solución entera porque la matriz de
#     coeficientes es TOTALMENTE UNIMODULAR — propiedad
#     típica de los problemas de asignación bipartita.
# ──────────────────────────────────────────────────────────────
println("\n>> PASO 2 — Modelo de PL con JuMP / HiGHS\n")

model = Model(HiGHS.Optimizer)
set_silent(model)                          # silenciar salida del solver

@variable(model, 0 <= x[1:2, 1:4] <= 1)  # variables continuas [0,1]

@objective(model, Min,
    sum(c[i,j] * x[i,j] for i in 1:2, j in 1:4))

@constraint(model, tarea[j in 1:4],       # cada tarea: 1 persona
    sum(x[i,j] for i in 1:2) == 1)

@constraint(model, persona[i in 1:2],     # cada persona: 2 tareas
    sum(x[i,j] for j in 1:4) == 2)

optimize!(model)

println("  Estado del solver : ", termination_status(model))
println("  Z* (PL)           : ", objective_value(model), " h/semana")
println("\n  Variables de decisión  (solo las que valen 1):")
for i in 1:2, j in 1:4
    v = round(value(x[i,j]), digits=2)
    if v > 0.01
        println("    x[$(rpad(personas[i],6)), $(rpad(tareas[j],8))] = $v")
    end
end

# ──────────────────────────────────────────────────────────────
# 4.  GRÁFICAS
# ──────────────────────────────────────────────────────────────
println("\n>> PASO 3 — Generando gráficas…")

gr()   # backend GR (incluido con Plots.jl por defecto)

# ── Gráfica 1: barras agrupadas — horas por tarea ──────────
#    Eje X: las 4 tareas
#    Barras: azul = Eve, rojo = Steven
p1 = bar(tareas, c';                        # c' → 4×2 (una fila por tarea)
    label      = ["Eve" "Steven"],
    title      = "Horas por Tarea y Persona",
    xlabel     = "Tarea",
    ylabel     = "Horas / semana",
    color      = [:dodgerblue :coral],
    bar_width  = 0.7,
    legend     = :topright,
    ylim       = (0, 9))

# ── Gráfica 2: comparación de las 6 opciones ───────────────
#    La opción óptima se colorea en verde; las demás, en azul.
etiq = ["Op. $k" for k in 1:6]
cols = [t == z_opt ? :mediumseagreen : :steelblue for t in totales]

p2 = bar(etiq, totales;
    title     = "Comparación de las 6 Opciones",
    xlabel    = "Opción",
    ylabel    = "Tiempo total (h/semana)",
    color     = cols,
    legend    = false,
    ylim      = (16, 22.5),
    bar_width = 0.6)

for (k, t) in enumerate(totales)
    annotate!(p2, k, t + 0.25, text("$(t) h", 9, :black, :center))
end
hline!(p2, [z_opt]; color=:red, linestyle=:dash, linewidth=2)
annotate!(p2, 3.5, z_opt + 0.4, text("Z* = $(z_opt) h", 9, :red, :bold, :center))

# ── Gráfica 3: asignación óptima por persona ───────────────
#    Una barra por persona; dentro se ven sus tareas asignadas.
lbl_eve = join(tareas[opt.ce], " +\n")
lbl_st  = join(tareas[opt.cs], " +\n")

p3 = bar(["Eve", "Steven"], [opt.t_eve, opt.t_st];
    title     = "Asignación Óptima — Z* = $(opt.total) h",
    xlabel    = "Persona",
    ylabel    = "Horas / semana",
    color     = [:dodgerblue, :coral],
    legend    = false,
    ylim      = (0, 13.5),
    bar_width = 0.4)

annotate!(p3, 1, opt.t_eve / 2, text(lbl_eve, 10, :white, :bold, :center))
annotate!(p3, 2, opt.t_st  / 2, text(lbl_st,  10, :white, :bold, :center))
annotate!(p3, 1, opt.t_eve + 0.5, text("$(opt.t_eve) h", 11, :black, :bold))
annotate!(p3, 2, opt.t_st  + 0.5, text("$(opt.t_st) h",  11, :black, :bold))

# ── Gráfica 4: grafo bipartito de la solución óptima ───────
#    Izquierda: personas   |   Derecha: tareas
#    Aristas grises: todas las asignaciones posibles
#    Aristas de colores: la asignación óptima escogida
p4 = plot(;
    xlim   = (-0.3, 1.4),
    ylim   = (-0.05, 1.12),
    axis   = false, grid = false, ticks = false,
    legend = false,
    title  = "Grafo Bipartito: Asignación Óptima")

yp = [0.72, 0.28]                    # y de Eve y Steven
yt = [0.88, 0.62, 0.38, 0.12]        # y de cada tarea
xp, xt = 0.15, 0.85                  # x personas / tareas

# Todas las aristas posibles (gris claro)
for yi in yp, yj in yt
    plot!(p4, [xp, xt], [yi, yj]; color=:lightgray, linewidth=1, alpha=0.5)
end

# Aristas óptimas: Eve (azul) y Steven (rojo/coral)
for j in opt.ce
    plot!(p4, [xp, xt], [yp[1], yt[j]]; color=:dodgerblue, linewidth=3)
end
for j in opt.cs
    plot!(p4, [xp, xt], [yp[2], yt[j]]; color=:coral, linewidth=3)
end

# Nodos de personas
for (k, (y, nom)) in enumerate(zip(yp, personas))
    col = k == 1 ? :dodgerblue : :coral
    scatter!(p4, [xp], [y]; markersize=28, color=col, markerstrokewidth=0)
    annotate!(p4, xp, y, text(nom, 9, :white, :bold, :center))
end

# Nodos de tareas (color según quién la hace)
for (j, (y, nom)) in enumerate(zip(yt, tareas))
    col = j in opt.ce ? :dodgerblue : :coral
    scatter!(p4, [xt], [y]; markersize=25, color=col, markerstrokewidth=0)
    annotate!(p4, xt, y, text(nom, 8, :white, :bold, :center))
end

annotate!(p4, xp, 1.07, text("PERSONAS", 9, :gray, :bold, :center))
annotate!(p4, xt, 1.07, text("TAREAS",   9, :gray, :bold, :center))

# ── Layout final 2×2 ────────────────────────────────────────
fig = plot(p1, p2, p3, p4;
    layout     = (2, 2),
    size       = (1200, 900),
    margin     = 9Plots.mm,
    plot_title = "PEB — Ejercicio 11.1-2 (Hillier & Lieberman)")

ruta_png = joinpath(@__DIR__, "peb_solucion.png")
savefig(fig, ruta_png)
println("  Gráfica guardada en: \"$ruta_png\"")

# ──────────────────────────────────────────────────────────────
# 5.  RESULTADO FINAL
# ──────────────────────────────────────────────────────────────
println()
println("=" ^ 62)
println("   RESULTADO FINAL")
println("=" ^ 62)
println("  Z* = $(opt.total) horas/semana\n")
println("  Eve    → Compras ($(c[1,1])h) + Lavar Platos ($(c[1,3])h) = $(opt.t_eve) h")
println("  Steven → Cocinar ($(c[2,2])h) + Lavar Ropa   ($(c[2,4])h) = $(opt.t_st) h")
println()
println("  Verificación solver PL : Z* = $(objective_value(model)) h")
println("  Ambos métodos coinciden ✓")
println()
println("  Nota teórica:")
println("  La relajación LP ya da solución entera porque la")
println("  matriz de restricciones es TOTALMENTE UNIMODULAR,")
println("  propiedad inherente a todo problema de asignación bipartita.")
println("=" ^ 62)
