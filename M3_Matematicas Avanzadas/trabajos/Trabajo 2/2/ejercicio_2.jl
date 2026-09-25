# =====================================================================
#  Función objetivo:  Z = 2x1 + 3x2     (Maximización)
#
#  a) Graficar las rectas Z = 6, Z = 12 y Z = 8
#  b) Forma pendiente-ordenada al origen y comparación
#
#  Requisitos:
#     julia> ] add Plots
# =====================================================================

using Plots
gr()

# ---------------------------------------------------------------------
# Forma pendiente-ordenada al origen:
#
#   2x1 + 3x2 = Z   =>   x2 = -(2/3)*x1 + Z/3
#
#   Pendiente m  = -2/3   (igual para las tres rectas → SON PARALELAS)
#   Intersección con eje x2 (b):
#        Z = 6   =>   b = 6/3  = 2
#        Z = 8   =>   b = 8/3  ≈ 2.667
#        Z = 12  =>   b = 12/3 = 4
# ---------------------------------------------------------------------

# Función x2 en términos de x1 para un Z dado
x2_de(Z, x1) = -(2/3)*x1 + Z/3

# Rango para graficar
xs = range(0, 7, length=200)

p = plot(xlabel="x₁", ylabel="x₂",
         title="Función objetivo Z = 2x₁ + 3x₂ — rectas de nivel",
         xlims=(0, 7), ylims=(0, 5),
         legend=:topright, framestyle=:origin,
         size=(800, 600))

# Recta Z = 6
plot!(p, xs, x2_de.(6, xs),  lw=2, color=:steelblue, label="Z = 6   →  x₂ = -2/3·x₁ + 2")

# Recta Z = 8
plot!(p, xs, x2_de.(8, xs),  lw=2, color=:orange,    label="Z = 8   →  x₂ = -2/3·x₁ + 8/3")

# Recta Z = 12
plot!(p, xs, x2_de.(12, xs), lw=2, color=:seagreen,  label="Z = 12 →  x₂ = -2/3·x₁ + 4")

# Marcar las intersecciones con el eje x2
scatter!(p, [0, 0, 0], [2, 8/3, 4], ms=6, color=:black, label="intersección eje x₂")
annotate!(p, 0.18, 2,    text("(0, 2)",   9, :left))
annotate!(p, 0.18, 8/3,  text("(0, 8/3)", 9, :left))

# Crear carpeta para guardar los gráficos
mkpath("graficos")

# Guardar el gráfico
savefig(p, "graficos/ejercicio_2.png")
annotate!(p, 0.18, 4,    text("(0, 4)",   9, :left))

# Vector gradiente (dirección de mayor crecimiento de Z) ∇Z = (2, 3)
quiver!(p, [3.5], [1.5], quiver=([2*0.4], [3*0.4]),
        color=:red, lw=2, label="")
annotate!(p, 4.6, 2.9, text("∇Z = (2, 3)", 9, :red))

savefig(p, "funcion_objetivo.png")
display(p)

# ---------------------------------------------------------------------
# Análisis numérico
# ---------------------------------------------------------------------
println("\n========== FORMA PENDIENTE-ORDENADA AL ORIGEN ==========")
println("Para Z = 2x₁ + 3x₂ ⇒ x₂ = -(2/3)·x₁ + Z/3\n")

for Z in (6, 8, 12)
    println("  Z = $Z   →   x₂ = -2/3 · x₁ + $(Z/3)")
end

println("""

========== COMPARACIÓN ==========
• Pendiente m = -2/3 ≈ -0.6667 para las TRES rectas → son PARALELAS.
• Las intersecciones con el eje x₂ son:
        Z = 6   →  b = 2
        Z = 8   →  b = 8/3 ≈ 2.667
        Z = 12  →  b = 4
  La intersección crece linealmente con Z (b = Z/3), por lo que
  a mayor Z la recta se aleja del origen.

CONCLUSIÓN:
• Como las pendientes son iguales, mover Z (incrementarlo o
  disminuirlo) sólo desplaza la recta paralelamente a sí misma.
• En un problema de maximización, el óptimo se halla "empujando"
  la recta lo más lejos posible del origen sin salir de la región
  factible — siempre en la dirección del gradiente ∇Z = (2, 3).
""")