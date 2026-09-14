# =====================================================================
#  Ecuación de la recta:   60·x1 + 40·x2 = 600
#
#  a) Forma pendiente-ordenada al origen
#  b) Identificar pendiente e intersección con eje x2
#  c) Graficar la recta (gráficos guardados en carpeta externa)
#
#  Requisitos:
#     julia> ] add Plots
# =====================================================================

using Plots
gr()

# ---------------------------------------------------------------------
# a) DESPEJE — Forma pendiente-ordenada al origen
#
#   60·x1 + 40·x2 = 600
#   40·x2 = 600 - 60·x1
#   x2 = (600 - 60·x1)/40
#   x2 = 15 - (3/2)·x1
#   x2 = -(3/2)·x1 + 15        ← forma y = m·x + b
# ---------------------------------------------------------------------

# b) Pendiente e intersección con eje x2
m = -3/2          # pendiente
b = 15            # intersección con eje x2  (cuando x1 = 0)

# Intersección con eje x1  (cuando x2 = 0)
x1_int = 600/60   # = 10

println("a) Forma pendiente-ordenada al origen:")
println("       x₂ = -(3/2)·x₁ + 15\n")
println("b) Pendiente:                  m = $m  (= -3/2)")
println("   Intersección con eje x₂:    b = $b")
println("   Intersección con eje x₁:        x₁ = $x1_int  (cuando x₂ = 0)")

# ---------------------------------------------------------------------
# c) GRÁFICA — guardar en carpeta externa "graficos/"
# ---------------------------------------------------------------------
carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)   # crea la carpeta si no existe

xs = range(0, 12, length=200)
ys = m .* xs .+ b

p = plot(xs, ys,
         lw=2.5, color=:steelblue,
         xlabel="x₁", ylabel="x₂",
         title="60x₁ + 40x₂ = 600   ⟺   x₂ = -(3/2)x₁ + 15",
         xlims=(0, 12), ylims=(0, 17),
         legend=:topright, framestyle=:origin,
         size=(800, 600),
         label="x₂ = -(3/2)·x₁ + 15")

# Marcar intersecciones con los ejes
scatter!(p, [0, x1_int], [b, 0], ms=7, color=:red, label="intersecciones con ejes")
annotate!(p, 0.4, b,         text("(0, 15)", 10, :left))
annotate!(p, x1_int + 0.2, 0.4, text("(10, 0)", 10, :left))

# Triángulo de pendiente (Δx=2, Δy=-3) para visualizar m = -3/2
x0 = 2.0
y0 = m*x0 + b           # punto sobre la recta en x1 = 2
plot!(p, [x0, x0+2, x0+2, x0], [y0, y0, y0-3, y0],
      color=:gray, lw=1.5, ls=:dash, label="triángulo de pendiente")
annotate!(p, x0 + 1, y0 + 0.4,    text("Δx = 2", 9, :gray))
annotate!(p, x0 + 2.2, y0 - 1.5,  text("Δy = -3", 9, :gray))

ruta = joinpath(carpeta, "recta_60x1_40x2.png")
savefig(p, ruta)
display(p)

println("\n✓ Gráfica guardada en: $(abspath(ruta))")

# ---------------------------------------------------------------------
# Análisis
# ---------------------------------------------------------------------
println("""

========== INTERPRETACIÓN ==========
• Pendiente m = -3/2 ⇒ por cada unidad que x₁ aumenta, x₂ disminuye 1.5
  unidades. La recta es DESCENDENTE.
• Intersección con eje x₂ en (0, 15): la recta corta el eje vertical en
  x₂ = 15 cuando x₁ = 0.
• Intersección con eje x₁ en (10, 0): la recta corta el eje horizontal en
  x₁ = 10 cuando x₂ = 0.
• Para dibujarla a mano: marca los dos puntos (0, 15) y (10, 0), y une
  con una línea recta — esos dos puntos definen unívocamente la recta.
""")