# =====================================================================
#  PROBLEMA 6 — Modelo de Reddy Mikks
#
#  Variables:
#     x1 = toneladas/día de pintura para EXTERIORES
#     x2 = toneladas/día de pintura para INTERIORES
#
#  Datos:
#     M1: 6x1 + 4x2 ≤ 24   (materia prima 1)
#     M2:  x1 + 2x2 ≤  6   (materia prima 2)
#     M3: -x1 +  x2 ≤  1   (mercado: interiores no excede exteriores
#                            por más de 1 tonelada)
#     M4:        x2 ≤  2   (mercado: demanda máx. de interiores)
#     x1, x2 ≥ 0
#
#  Utilidad (miles de $/ton): 5 para exteriores, 4 para interiores
#  Maximizar Z = 5x1 + 4x2
#
#  Requisitos:
#     julia> ] add JuMP GLPK Plots
# =====================================================================

using JuMP, GLPK, Plots
gr()

carpeta = "graficos"
isdir(carpeta) || mkpath(carpeta)

# =====================================================================
# 6.1 — MODELO BASE Y SOLUCIÓN ÓPTIMA
# =====================================================================
println("="^60)
println("6.1  MODELO REDDY MIKKS")
println("="^60)

modelo = Model(GLPK.Optimizer)
@variable(modelo, x1 >= 0)
@variable(modelo, x2 >= 0)
@constraint(modelo, M1, 6*x1 + 4*x2 <= 24)
@constraint(modelo, M2,   x1 + 2*x2 <=  6)
@constraint(modelo, M3,  -x1 +   x2 <=  1)
@constraint(modelo, M4,            x2 <=  2)
@objective(modelo, Max, 5*x1 + 4*x2)
optimize!(modelo)

println("Solución óptima:  x1* = ", value(x1),
        ", x2* = ", value(x2),
        ",  Z* = ", objective_value(modelo), " (miles \$)")

# Vértices de la región factible (analíticos)
vertices = [(0.0, 0.0), (4.0, 0.0), (3.0, 1.5), (2.0, 2.0), (1.0, 2.0), (0.0, 1.0)]

# Gráfica del modelo base
p1 = plot(xlabel="x₁ (exteriores)", ylabel="x₂ (interiores)",
          title="6.1  Reddy Mikks — Región factible y óptimo",
          xlims=(0,5.5), ylims=(0,3.5), legend=:topright,
          framestyle=:origin, size=(900, 700))

vx = [v[1] for v in vertices]; vy = [v[2] for v in vertices]
plot!(p1, Shape(vx, vy), fillalpha=0.25, lw=0, color=:purple, label="región factible")

xs = range(0, 5.5, length=200)
plot!(p1, xs, (24 .- 6 .*xs)./4,  lw=2, color=:steelblue, label="M1: 6x₁+4x₂=24")
plot!(p1, xs, (6  .-     xs)./2,  lw=2, color=:tomato,    label="M2: x₁+2x₂=6")
plot!(p1, xs, 1 .+ xs,            lw=2, color=:seagreen,  label="M3: -x₁+x₂=1")
hline!(p1, [2],                   lw=2, color=:darkorange, label="M4: x₂=2")

scatter!(p1, vx, vy, ms=6, color=:black, label="vértices")
for (a,b) in vertices
    z = 5a + 4b
    annotate!(p1, a+0.08, b+0.10, text("($(a),$(b))  Z=$(round(z,digits=1))", 8))
end
scatter!(p1, [3.0], [1.5], ms=12, color=:red, label="óptimo Z*=21")
plot!(p1, xs, (21 .- 5 .*xs)./4, lw=2, ls=:dash, color=:red, label="Z=21")

savefig(p1, joinpath(carpeta, "6_1_reddy_mikks.png"))

# =====================================================================
# 6.2 — DEFINIR Y EXPRESAR RESTRICCIONES (a)–(e)
# =====================================================================
println("\n", "="^60)
println("6.2  RESTRICCIONES NUEVAS — forma  LHS lineal  ≤/≥/= RHS const.")
println("="^60)
println("""
(a) Demanda interiores supera a exteriores por AL MENOS 1 ton:
        x₂ - x₁ ≥ 1            ⇔   x₁ - x₂ ≤ -1

(b) Consumo de M2 a lo más 6 y por lo menos 3
    (M2 usa  x₁ + 2x₂  toneladas):
        x₁ + 2x₂ ≤ 6
        x₁ + 2x₂ ≥ 3

(c) Demanda de interiores NO MENOR que la de exteriores:
        x₂ ≥ x₁                ⇔   x₁ - x₂ ≤ 0

(d) Producción total mínima de 3 toneladas:
        x₁ + x₂ ≥ 3            ⇔  -x₁ - x₂ ≤ -3

(e) Proporción de interiores sobre el total no excede 0.5:
        x₂ / (x₁ + x₂) ≤ 0.5
        2x₂ ≤ x₁ + x₂
        x₂ - x₁ ≤ 0           ⇔   -x₁ + x₂ ≤ 0
""")

# Gráfica ilustrativa de cada restricción nueva
restr = [
    ("a)  x₂ - x₁ ≥ 1",        x -> x + 1,        :above),
    ("b₁) x₁ + 2x₂ ≤ 6",       x -> (6 - x)/2,    :below),
    ("b₂) x₁ + 2x₂ ≥ 3",       x -> (3 - x)/2,    :above),
    ("c)  x₂ ≥ x₁",            x -> x,            :above),
    ("d)  x₁ + x₂ ≥ 3",        x -> 3 - x,        :above),
    ("e)  x₂/(x₁+x₂) ≤ 0.5",   x -> x,            :below),
]

plots_indiv = []
for (titulo, f, lado) in restr
    pp = plot(xlabel="x₁", ylabel="x₂", title=titulo,
              xlims=(0,6), ylims=(0,5), legend=false,
              framestyle=:origin, size=(450, 350))
    xs2 = range(0, 6, length=200)
    ys2 = [max(0.0, min(5.0, f(xi))) for xi in xs2]
    plot!(pp, xs2, [f(xi) for xi in xs2], lw=2, color=:steelblue)
    if lado == :above
        plot!(pp, xs2, ys2, fillrange=fill(5.0, length(xs2)),
              fillalpha=0.20, color=:purple, lw=0)
    else
        plot!(pp, xs2, ys2, fillrange=fill(0.0, length(xs2)),
              fillalpha=0.20, color=:purple, lw=0)
    end
    push!(plots_indiv, pp)
end
P62 = plot(plots_indiv..., layout=(2,3), size=(1300, 700))
savefig(P62, joinpath(carpeta, "6_2_restricciones.png"))

# =====================================================================
# 6.3 — MEJOR SOLUCIÓN FACTIBLE ENTRE LAS DADAS
# =====================================================================
println("="^60)
println("6.3  MEJOR SOLUCIÓN FACTIBLE")
println("="^60)

candidatos = [("a",1.0,4.0), ("b",2.0,2.0), ("c",3.0,1.5), ("d",2.0,1.0), ("e",2.0,-1.0)]

function chequear(x1, x2)
    razones = String[]
    x1 < 0       && push!(razones, "x₁<0")
    x2 < 0       && push!(razones, "x₂<0")
    6x1+4x2 > 24 && push!(razones, "M1 viola: 6x₁+4x₂=$(6x1+4x2) > 24")
    x1+2x2  > 6  && push!(razones, "M2 viola: x₁+2x₂=$(x1+2x2) > 6")
    -x1+x2  > 1  && push!(razones, "M3 viola: -x₁+x₂=$(-x1+x2) > 1")
    x2      > 2  && push!(razones, "M4 viola: x₂=$x2 > 2")
    return (isempty(razones), razones)
end

println("\n  Candidato      | Factible? | Z = 5x₁+4x₂ | Motivo de infactibilidad")
println("  ---------------|-----------|-------------|--------------------------")
mejor = (-Inf, ("",0.0,0.0))
for (nom, a, b) in candidatos
    global mejor
    fact, razones = chequear(a, b)
    z = fact ? 5a + 4b : NaN
    estado = fact ? "SÍ" : "NO"
    if fact && z > mejor[1]; mejor = (z, (nom, a, b)); end
    motivo = fact ? "—" : join(razones, "; ")
    println("  ($nom) ($a, $b)  |    $estado     | $(rpad(string(z),11)) | $motivo")
end
println("\n  ⇒ MEJOR SOLUCIÓN FACTIBLE: ($(mejor[2][1])) x₁=$(mejor[2][2]), x₂=$(mejor[2][3]), Z=$(mejor[1])")

# Gráfica con los 5 candidatos sobre la región factible
p3 = deepcopy(p1)
title!(p3, "6.3  Candidatos sobre la región factible")
colores63 = Dict("a"=>:red, "b"=>:green, "c"=>:blue, "d"=>:orange, "e"=>:magenta)
for (nom, a, b) in candidatos
    fact, _ = chequear(a, b)
    sym = fact ? :circle : :xcross
    scatter!(p3, [a], [b], ms=10, color=colores63[nom], markershape=sym,
             label="($nom) ($a, $b)" * (fact ? "" : " ✗"))
end
savefig(p3, joinpath(carpeta, "6_3_candidatos.png"))

# =====================================================================
# 6.4 — CANTIDADES NO USADAS DE M1 Y M2 EN x1=2, x2=2
# =====================================================================
println("\n", "="^60)
println("6.4  HOLGURAS PARA x₁=2, x₂=2")
println("="^60)
x1v, x2v = 2.0, 2.0
m1_uso = 6*x1v + 4*x2v
m2_uso =   x1v + 2*x2v
println("Materia prima M1:  uso = 6(2)+4(2) = $m1_uso  | disp. 24  | NO USADA = $(24 - m1_uso) ton")
println("Materia prima M2:  uso = 1(2)+2(2) = $m2_uso  | disp.  6  | NO USADA = $( 6 - m2_uso) ton")
println("\n→ M2 está totalmente consumida (holgura = 0); M1 tiene 4 toneladas sin usar.")

# =====================================================================
# 6.5 — FUNCIÓN OBJETIVO CON DESCUENTO POR VOLUMEN
# =====================================================================
println("\n", "="^60)
println("6.5  PRECIO DE EXTERIORES CON DESCUENTO")
println("="^60)
println("""
Datos:
  • Si x₁ ≤ 2  ⇒  utilidad de exteriores = \$5000 por tonelada
  • Si x₁ > 2  ⇒  utilidad de exteriores = \$4500 por tonelada
  • Interiores: \$4000 por tonelada (sin cambio)

Función objetivo (en \$):
                ⎧  5000·x₁ + 4000·x₂   si  x₁ ≤ 2
       Z(x₁,x₂)= ⎨
                ⎩  4500·x₁ + 4000·x₂   si  x₁ > 2

¿ES LINEAL?  NO.
Razones:
  1. Es una función POR TRAMOS (piecewise): el coeficiente de x₁
     cambia de 5000 a 4500 al cruzar x₁ = 2.
  2. Hay una DISCONTINUIDAD en x₁ = 2:
       Z(2)   = 5000(2) = 10000
       Z(2⁺)  = 4500(2) =  9000
     (vender un poquito más de 2 ton baja la utilidad de golpe)
  3. Una función lineal exige coeficientes CONSTANTES en todo el
     dominio; aquí no se cumple.

Implicación: el problema deja de ser un PL puro y debe formularse,
por ejemplo, con programación lineal entera mixta usando una
variable binaria que active uno u otro tramo.
""")

# Gráfica de la función objetivo Z(x₁) con x₂=0 fijo (corte 1D)
xx = range(0, 4, length=400)
zz = [xi <= 2 ? 5000*xi : 4500*xi for xi in xx]
p5 = plot(xx, zz, lw=2.5, color=:steelblue,
          xlabel="x₁ (toneladas de exteriores)", ylabel="Z (\$, con x₂=0)",
          title="6.5  Función objetivo con descuento — NO lineal",
          legend=:topleft, label="Z(x₁) = utilidad exterior",
          xlims=(0,4), framestyle=:origin, size=(800, 500))
# Marcar la discontinuidad
scatter!(p5, [2.0], [5000*2], ms=8, color=:steelblue, label="Z(2)=10000")
scatter!(p5, [2.001], [4500*2], ms=8, color=:white,   markerstrokecolor=:steelblue,
         label="Z(2⁺)=9000  (salto)")
savefig(p5, joinpath(carpeta, "6_5_objetivo_descuento.png"))

println("\n✓ Gráficas guardadas en la carpeta '$(abspath(carpeta))':")
println("    6_1_reddy_mikks.png")
println("    6_2_restricciones.png")
println("    6_3_candidatos.png")
println("    6_5_objetivo_descuento.png")