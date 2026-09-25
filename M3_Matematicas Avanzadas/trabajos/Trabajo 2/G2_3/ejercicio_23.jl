# =====================================================================
#  PROYECTOS DE RENOVACIÓN URBANA — 4 proyectos en 5 años
#
#  Datos:
#                Inicio  Terminación  Años activos      Costo($M)  Ing/año($M)
#     Proyecto 1:  1         3        {1,2,3}            5.0        0.05
#     Proyecto 2:  2         5        {2,3,4,5}          8.0        0.07
#     Proyecto 3:  1         5        {1,2,3,4,5}       15.0        0.15
#     Proyecto 4:  3         4        {3,4}              1.2        0.02
#     Presupuesto/año:        3.0     6.0     7.0     7.0     7.0
#
#  Reglas:
#    • Proyectos 1 y 4 deben completarse al 100%.
#    • Proyectos 2 y 3 deben completarse al menos 25% y a lo más 100%.
#    • La fracción x_{p,t} hecha en el año t empieza a producir ingreso
#      desde el año t+1 hasta el año 5.
#
#  VARIABLES (fracción del proyecto p hecha en el año t):
#    x[1,1], x[1,2], x[1,3]                       (proyecto 1)
#    x[2,2], x[2,3], x[2,4], x[2,5]               (proyecto 2)
#    x[3,1], x[3,2], x[3,3], x[3,4], x[3,5]       (proyecto 3)
#    x[4,3], x[4,4]                               (proyecto 4)
#
#  Requisitos:  julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

# ---------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------
costo   = Dict(1 => 5.0, 2 => 8.0,  3 => 15.0, 4 => 1.2)   # M$
ingreso = Dict(1 => 0.05, 2 => 0.07, 3 => 0.15, 4 => 0.02)  # M$/año
años_activos = Dict(1 => [1,2,3], 2 => [2,3,4,5],
                    3 => [1,2,3,4,5], 4 => [3,4])
debe_completarse = Dict(1 => true, 2 => false, 3 => false, 4 => true)
presupuesto = [3.0, 6.0, 7.0, 7.0, 7.0]

# ---------------------------------------------------------------------
# 1)  Modelo en JuMP/GLPK
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)

# Variables x[p,t] solo para los años activos de cada proyecto
@variable(modelo, x[p in 1:4, t in años_activos[p]] >= 0)

# Restricciones de finalización
for p in 1:4
    if debe_completarse[p]
        @constraint(modelo, sum(x[p,t] for t in años_activos[p]) == 1)
    else
        @constraint(modelo, sum(x[p,t] for t in años_activos[p]) >= 0.25)
        @constraint(modelo, sum(x[p,t] for t in años_activos[p]) <= 1.0)
    end
end

# Restricciones de presupuesto por año
for año in 1:5
    @constraint(modelo,
        sum(costo[p] * x[p, año] for p in 1:4 if año in años_activos[p])
        <= presupuesto[año])
end

# Función objetivo: ingreso total durante los 5 años
# La fracción x[p,t] genera (5 - t) años de ingreso = ingreso[p] * (5 - t)
@objective(modelo, Max,
    sum(ingreso[p] * (5 - t) * x[p,t]
        for p in 1:4 for t in años_activos[p]))

optimize!(modelo)

# ---------------------------------------------------------------------
# 2)  Reportar la solución
# ---------------------------------------------------------------------
println("="^65)
println(" 1) SOLUCIÓN ÓPTIMA (JuMP / GLPK)")
println("="^65)
println("Status:  ", termination_status(modelo))
println("Ingreso total Z* = \$$(round(objective_value(modelo), digits=4)) millones\n")

println("Fracciones de avance x[p,t]:")
println("  Proyecto |   t=1    t=2    t=3    t=4    t=5  | Total | Cumple?")
println("  ---------|---------------------------------------|-------|--------")
for p in 1:4
    row = [t in años_activos[p] ? round(value(x[p,t]), digits=4) : "   ·  " for t in 1:5]
    total = sum(t in años_activos[p] ? value(x[p,t]) : 0.0 for t in 1:5)
    cumple = debe_completarse[p] ? "100%" : "$(round(total*100,digits=1))% (≥25%)"
    println("     $p     | $(join([rpad(string(r),6) for r in row], " ")) | ",
            "$(rpad(round(total,digits=4),5)) | $cumple")
end

# ---------------------------------------------------------------------
# 3)  Gasto por año vs presupuesto
# ---------------------------------------------------------------------
println("\n", "="^65)
println(" 2) GASTO POR AÑO VS PRESUPUESTO")
println("="^65)
println("  Año | Gasto    | Presup.  | Holgura")
println("  ----|----------|----------|--------")
gasto_anual = zeros(5)
gasto_por_proy = zeros(4, 5)
for año in 1:5
    g = 0.0
    for p in 1:4
        if año in años_activos[p]
            v = costo[p] * value(x[p, año])
            g += v
            gasto_por_proy[p, año] = v
        end
    end
    gasto_anual[año] = g
    println("   $año  | $(rpad(round(g,digits=4),8)) | $(rpad(presupuesto[año],8)) | ",
            "$(round(presupuesto[año] - g, digits=4))")
end

# ---------------------------------------------------------------------
# 4)  Ingreso por año
# ---------------------------------------------------------------------
println("\n", "="^65)
println(" 3) INGRESO POR AÑO  (proporcional a la fracción ya terminada)")
println("="^65)
ingreso_anual = zeros(5)
for año in 2:5
    g = 0.0
    for p in 1:4
        # Cantidad acumulada terminada al final del año (año-1)
        acumulado = sum(t in años_activos[p] && t <= año - 1 ? value(x[p,t]) : 0.0
                        for t in 1:5)
        g += ingreso[p] * acumulado
    end
    ingreso_anual[año] = g
end
println("  Año |  Ingreso (\$M)")
println("  ----|---------------")
for año in 1:5
    println("   $año  |  $(round(ingreso_anual[año], digits=4))")
end
println("  Tot |  $(round(sum(ingreso_anual), digits=4))   ← debe coincidir con Z*")

# =====================================================================
# 5)  GRÁFICAS
# =====================================================================

# --- Gráfica 1: cronograma de proyectos (Gantt con fracciones) ---
p1 = plot(title="Cronograma de avance — fracciones x[p,t]",
          xlabel="Año", ylabel="Proyecto",
          xticks=(1:5), yticks=(1:4, ["P1","P2","P3","P4"]),
          ylims=(0.4, 4.6), xlims=(0.5, 5.5),
          legend=false, size=(900, 500))

colores_p = Dict(1=>:steelblue, 2=>:tomato, 3=>:seagreen, 4=>:darkorange)
for p in 1:4, t in años_activos[p]
    frac = value(x[p, t])
    if frac > 1e-6
        # Dibujar un rectángulo con altura proporcional a la fracción
        h = frac * 0.8
        plot!(p1, Shape([t-0.4, t+0.4, t+0.4, t-0.4],
                        [p-h/2,   p-h/2, p+h/2,  p+h/2]),
              color=colores_p[p], fillalpha=0.7, lw=1)
        annotate!(p1, t, p, text(string(round(frac,digits=3)), 8, :white, :bold))
    end
end
savefig(p1, joinpath(carpeta, "proyectos_cronograma.png"))

# --- Gráfica 2: gasto anual por proyecto vs presupuesto (barra apilada) ---
p2 = plot(title="Gasto anual por proyecto vs presupuesto",
          xlabel="Año", ylabel="Gasto (M\$)",
          xticks=(1:5), legend=:topleft, size=(900, 500))

acum = zeros(5)
for p in 1:4
    vals = [gasto_por_proy[p, año] for año in 1:5]
    bar!(p2, 1:5, vals, bar_width=0.55, label="Proyecto $p",
         fillcolor=colores_p[p], bottom=acum, lw=0)
    acum .+= vals
end
plot!(p2, 1:5, presupuesto, lw=2, ls=:dash, color=:red, marker=:diamond,
      label="Presupuesto")

savefig(p2, joinpath(carpeta, "proyectos_gasto.png"))

# --- Gráfica 3: ingreso anual y acumulado ---
p3 = plot(title="Ingreso anual y acumulado",
          xlabel="Año", ylabel="Ingreso (M\$)", xticks=(1:5),
          legend=:topleft, size=(900, 500))
bar!(p3, 1:5, ingreso_anual, bar_width=0.55, label="Ingreso del año",
     color=:steelblue, lw=0)
plot!(p3, 1:5, cumsum(ingreso_anual), lw=2.5, color=:tomato,
      marker=:circle, label="Ingreso acumulado")
for año in 1:5
    annotate!(p3, año, ingreso_anual[año] + 0.005,
              text(string(round(ingreso_anual[año], digits=3)), 8))
end
savefig(p3, joinpath(carpeta, "proyectos_ingreso.png"))

println("\n", "="^65)
println(" 4) GRÁFICAS GUARDADAS EN '$(abspath(carpeta))'")
println("="^65)
println("   proyectos_cronograma.png  ← Gantt con fracciones x[p,t]")
println("   proyectos_gasto.png       ← gasto anual vs presupuesto")
println("   proyectos_ingreso.png     ← ingreso anual y acumulado")

println("""

========== INTERPRETACIÓN ==========
• El modelo decide cuánto de cada proyecto hacer en cada año respetando
  el presupuesto anual y las fechas de inicio/terminación.
• Los proyectos 1 y 4 SE COMPLETAN POR FUERZA. El modelo decide
  cuánto hacer de los proyectos 2 y 3 (entre 25% y 100%).
• El proyecto 3 es el de mayor rentabilidad por año (\$0.15M/año), pero
  también el más caro (\$15M) y limitado por el presupuesto de los primeros
  años. El modelo lo empuja al máximo dado el efectivo disponible.
• El ingreso aparece desde el año 2 (fracciones terminadas en el año 1
  producen renta a partir del año siguiente).
""")
