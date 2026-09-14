# =====================================================================
#  INVERSIÓN EN DOS PLANES — Horizonte 3 años, capital \$100,000
#
#  Plan A:  Cada \$1 invertido al inicio del año t devuelve \$1.70 al final
#           de ese mismo año.  Ganancia neta = \$0.70 por dólar.
#  Plan B:  Cada \$1 invertido al inicio del año t devuelve \$3.00 al final
#           del año t+1 (lock-up de 2 años).  Ganancia neta = \$2.00.
#
#  Variables (en dólares):
#     A1, A2, A3  = monto invertido en Plan A al inicio del año 1, 2, 3.
#     B1, B2      = monto invertido en Plan B al inicio del año 1, 2.
#                   (No existe B3 porque vencería después del año 3.)
#
#  Flujo de efectivo:
#     • Inicio año 1: caja = \$100,000.
#       Invierto A1 + B1 (≤ 100,000).
#     • Inicio año 2: caja = 100,000 + 0.7·A1 − B1
#       (recupero 1.7·A1, B1 está bloqueado; el resto era el remanente).
#       Invierto A2 + B2.
#     • Inicio año 3: caja = c2 + 0.7·A2 + 3·B1 − B2
#       (recupero 1.7·A2, también 3·B1 que venció, B2 sigue bloqueado).
#       Invierto A3.
#     • Final año 3:  F = (c3 − A3) + 1.7·A3 + 3·B2
#                       = 100,000 + 0.7·(A1+A2+A3) + 2·(B1+B2)
#
#  Ganancia = F − 100,000 = 0.7·(A1+A2+A3) + 2·(B1+B2)
#
#  Requisitos:  julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

# ---------------------------------------------------------------------
# 1) Modelo en JuMP
# ---------------------------------------------------------------------
modelo = Model(GLPK.Optimizer)

@variable(modelo, A1 >= 0)
@variable(modelo, A2 >= 0)
@variable(modelo, A3 >= 0)
@variable(modelo, B1 >= 0)
@variable(modelo, B2 >= 0)

# Restricciones de caja (no invertir más de lo que se tiene)
@constraint(modelo, CAJA1, A1 + B1 <= 100_000)
@constraint(modelo, CAJA2, A2 + B2 - 0.7*A1 + B1 <= 100_000)
@constraint(modelo, CAJA3, A3 - 0.7*A1 - 0.7*A2 - 2*B1 + B2 <= 100_000)

# Función objetivo: maximizar la GANANCIA al final del año 3
@objective(modelo, Max, 0.7*(A1 + A2 + A3) + 2*(B1 + B2))

optimize!(modelo)

# ---------------------------------------------------------------------
# 2) Reportar la solución
# ---------------------------------------------------------------------
println("="^60)
println(" 1) SOLUCIÓN ÓPTIMA")
println("="^60)
println("Status:                ", termination_status(modelo))
println("Ganancia máxima Z* =  \$$(round(objective_value(modelo), digits=2))")
println("Capital final F   =  \$$(round(100_000 + objective_value(modelo), digits=2))\n")

vA = [value(A1), value(A2), value(A3)]
vB = [value(B1), value(B2)]
println("Inversiones óptimas:")
for t in 1:3
    println("  Año $t:  A$t = \$$(round(vA[t], digits=2))",
            t <= 2 ? "   B$t = \$$(round(vB[t], digits=2))" : "")
end

# Verificación de caja paso a paso
c1 = 100_000.0
c2 = c1 - vA[1] - vB[1] + 1.7*vA[1]
c3 = c2 - vA[2] - vB[2] + 1.7*vA[2] + 3*vB[1]
F  = c3 - vA[3] + 1.7*vA[3] + 3*vB[2]

println("\n", "="^60)
println(" 2) FLUJO DE CAJA AÑO POR AÑO")
println("="^60)
println(" Año │  Caja inicio  │  Invierte A  │  Invierte B  │  Devolución")
println("─────┼───────────────┼──────────────┼──────────────┼──────────────")
println("  1  │  \$$(rpad(round(c1,digits=2),11))  │  \$$(rpad(round(vA[1],digits=2),10))  │  \$$(rpad(round(vB[1],digits=2),10))  │  1.7·A1 = \$$(round(1.7*vA[1],digits=2))  (al fin)")
println("  2  │  \$$(rpad(round(c2,digits=2),11))  │  \$$(rpad(round(vA[2],digits=2),10))  │  \$$(rpad(round(vB[2],digits=2),10))  │  1.7·A2 = \$$(round(1.7*vA[2],digits=2)) + 3·B1 = \$$(round(3*vB[1],digits=2))")
println("  3  │  \$$(rpad(round(c3,digits=2),11))  │  \$$(rpad(round(vA[3],digits=2),10))  │     ---       │  1.7·A3 = \$$(round(1.7*vA[3],digits=2)) + 3·B2 = \$$(round(3*vB[2],digits=2))")
println("\nCapital final F = \$$(round(F, digits=2))")

# ---------------------------------------------------------------------
# 3) Análisis: ¿hay múltiples óptimos?
# ---------------------------------------------------------------------
println("\n", "="^60)
println(" 3) MÚLTIPLES ÓPTIMOS")
println("="^60)
println("""
Re-parametrizando (con todo el capital invertido) se obtiene:
    Ganancia(a, b) = 410,000  -  0.11·b
donde  a = A1  (resto va a B1)  y  b = A2  (resto va a B2).

Conclusión: cualquier valor de A1 ∈ [0, 100000] es óptimo siempre que
A2 = 0.  El óptimo NO es único — hay un segmento de soluciones.

Ejemplos de óptimos:
   (1)  A1=100,000  B1=0       A2=0  B2=170,000  A3=0
   (2)  A1=0        B1=100,000 A2=0  B2=0        A3=300,000
   (3)  A1=50,000   B1=50,000  A2=0  B2=85,000   A3=150,000
   → todos dan ganancia = \$410,000.
""")

# ---------------------------------------------------------------------
# 4) GRÁFICAS
# ---------------------------------------------------------------------
# Para visualizar, mostraré la solución que entregó el solver
plan_A = vA
plan_B = [vB; 0]   # extiendo a 3 años (B en año 3 no existe)

# Gráfica 1 — Inversiones por año (apilado)
p1 = bar(1:3, plan_A, bar_width=0.55, color=:steelblue,
         label="Plan A (1-año, +0.7 por \$)",
         xlabel="Año", ylabel="Inversión (\$)",
         title="Distribución de inversiones por año",
         xticks=1:3, legend=:topright, size=(900, 520))
bar!(p1, 1:3, plan_B, bar_width=0.55, color=:tomato,
     bottom=plan_A, label="Plan B (2-años, +2 por \$)")
for t in 1:3
    total = plan_A[t] + plan_B[t]
    total > 100 && annotate!(p1, t, total + 5_000,
                              text("\$$(round(Int,total))", 9))
end
savefig(p1, joinpath(carpeta, "inv_dist.png"))

# Gráfica 2 — Capital al inicio de cada año + final
capital_t = [c1, c2, c3, F]
labels = ["Año 1\ninicio", "Año 2\ninicio", "Año 3\ninicio", "Año 3\nFINAL"]
colores = [:gray, :gray, :gray, :seagreen]

p2 = bar(1:4, capital_t, bar_width=0.55, color=colores,
         xlabel="Momento", ylabel="Caja disponible (\$)",
         title="Evolución del capital líquido",
         legend=false, xticks=(1:4, labels), size=(900, 520))
for t in 1:4
    annotate!(p2, t, capital_t[t] + 10_000,
              text("\$$(round(Int, capital_t[t]))", 10, :bold))
end
hline!(p2, [100_000], lw=1.5, ls=:dash, color=:red)
annotate!(p2, 4, 105_000, text("capital inicial \$100,000", 9, :red, :right))
savefig(p2, joinpath(carpeta, "inv_capital.png"))

# Gráfica 3 — Diagrama de flujo de fondos en el tiempo
p3 = plot(xlabel="Año", ylabel="Monto (\$)",
          title="Movimientos de dinero — flecha vertical = monto",
          xlims=(0.5, 3.7), ylims=(-200_000, 550_000), legend=:topright,
          framestyle=:origin, size=(950, 600))

# Flechas de inversión (hacia abajo: salida de caja)
inv_total_año = plan_A .+ plan_B
for t in 1:3
    plan_A[t] > 1 && (annotate!(p3, t-0.05, -plan_A[t]/2,
                                 text("A$t\n\$$(round(Int,plan_A[t]))", 9, :steelblue, :right));
                       quiver!(p3, [t-0.05], [0], quiver=([0], [-plan_A[t]]), color=:steelblue, lw=2))
    t <= 2 && plan_B[t] > 1 && (annotate!(p3, t+0.05, -plan_B[t]/2,
                                  text("B$t\n\$$(round(Int,plan_B[t]))", 9, :tomato, :left));
                       quiver!(p3, [t+0.05], [0], quiver=([0], [-plan_B[t]]), color=:tomato, lw=2))
end
# Devoluciones (hacia arriba)
ret_A = 1.7 .* plan_A
ret_B = [3*vB[1], 3*vB[2], 0]   # B1 vence en t=3 (al fin de año 2 → inicio año 3), B2 vence al fin de año 3
# Para simplificar, posicionamos: A_t devuelve al fin de año t (en x = t+0.4)
for t in 1:3
    ret_A[t] > 1 && (annotate!(p3, t+0.35, ret_A[t]/2,
                                text("1.7·A$t\n\$$(round(Int,ret_A[t]))", 8, :steelblue, :right));
                      quiver!(p3, [t+0.35], [0], quiver=([0], [ret_A[t]]), color=:steelblue, lw=2, ls=:dash))
end
vB[1] > 1 && (annotate!(p3, 2.55, 3*vB[1]/2,
                         text("3·B1\n\$$(round(Int,3*vB[1]))", 8, :tomato, :left));
              quiver!(p3, [2.55], [0], quiver=([0], [3*vB[1]]), color=:tomato, lw=2, ls=:dash))
vB[2] > 1 && (annotate!(p3, 3.55, 3*vB[2]/2,
                         text("3·B2\n\$$(round(Int,3*vB[2]))", 8, :tomato, :left));
              quiver!(p3, [3.55], [0], quiver=([0], [3*vB[2]]), color=:tomato, lw=2, ls=:dash))
savefig(p3, joinpath(carpeta, "inv_flujos.png"))

println("\n", "="^60)
println(" GRÁFICAS guardadas en '$(abspath(carpeta))'")
println("="^60)
println("    inv_dist.png       ← inversión por año en A y B")
println("    inv_capital.png    ← evolución del capital líquido")
println("    inv_flujos.png     ← diagrama de movimientos de dinero")