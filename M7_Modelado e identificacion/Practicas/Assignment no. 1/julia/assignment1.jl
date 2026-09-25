#=
Assignment no. 1 - 02_LTI_systems.pdf (Minchala, M7 - Modelado e Identificacion)
9 problemas: series de tiempo/autocorrelacion (P1), simulacion AR(2) y
ACF (P2), propiedades de sistemas (P3), convolucion/respuesta al
escalon (P4), ecuacion en diferencias (P5), periodicidad de
exponenciales complejas (P6), respuesta en frecuencia (P7), y
transformada de Fourier de ventanas rectangular y coseno-realzada (P8-P9).

Los problemas 3 y 6, y las partes de derivacion cerrada de 4/5/7/8/9,
son analiticos: se resuelven en los println() de cada seccion, no
requieren simulacion. Donde tiene sentido, se verifica numericamente
el resultado analitico.

Paquetes necesarios: ] add Statistics Random Printf Plots
=#

using Statistics
using Random
using Printf
using Plots

isdir("figs") || mkdir("figs")

# ============================ Funciones auxiliares ============================

function simulate_ar2(phi1::Float64, phi2::Float64, N::Int, burn::Int, rng::AbstractRNG)
    Nt = N + burn
    a = randn(rng, Nt)
    z = zeros(Nt)
    for k in 3:Nt
        z[k] = phi1 * z[k-1] + phi2 * z[k-2] + a[k]
    end
    return z[burn+1:end]
end

function acf_est(x::Vector{Float64}, pmax::Int)
    N = length(x)
    mu = mean(x)
    c = zeros(pmax + 1)
    for k in 0:pmax
        c[k+1] = sum((x[1:N-k] .- mu) .* (x[1+k:N] .- mu)) / N
    end
    return c ./ c[1]
end

function eval_R(w::Float64, M::Int)
    if abs(sin(w / 2)) < 1e-12
        return ComplexF64(M + 1)
    else
        return exp(-im * w * M / 2) * sin(w * (M + 1) / 2) / sin(w / 2)
    end
end

# ================================= Problema 1 =================================

z = Float64[200, 202, 208, 204, 204, 207, 207, 204, 202, 199, 201, 198, 200,
            202, 203, 205, 207, 211, 204, 206, 203, 203, 201, 198, 200, 206,
            207, 206, 200, 203, 203, 200, 200, 195, 202, 204, 207, 206, 200]
N1 = length(z)
t1 = 1:N1

# a) graficar la serie de tiempo
plt_p1a = plot(t1, z, marker=:circle, lw=1.5, legend=false,
               xlabel="t (min)", ylabel="z_t (temperatura)", title="P1a: Serie de tiempo del reactor")
savefig(plt_p1a, "figs/P1a_serie.png")

# b) z_{t+1} vs z_t     c) z_{t+2} vs z_t
p1b = scatter(z[1:end-1], z[2:end], legend=false, xlabel="z_t", ylabel="z_{t+1}", title="P1b: z_{t+1} vs z_t")
p1c = scatter(z[1:end-2], z[3:end], legend=false, xlabel="z_t", ylabel="z_{t+2}", title="P1c: z_{t+2} vs z_t")
savefig(plot(p1b, p1c, layout=(1, 2), size=(900, 400)), "figs/P1bc_dispersion.png")

# d) inspeccion visual: en el scatter z_{t+1} vs z_t se ve una tendencia
# positiva clara (nube alargada en diagonal) -> sugiere autocorrelacion
# positiva en el rezago 1; en z_{t+2} vs z_t la nube es mas dispersa/menos
# alineada -> la correlacion decae con el rezago. Se confirma numericamente
# en e).

# e) c0, c1, c2, c3 (autocovarianzas, estimador clasico /N) y r1, r2, r3
maxlag = 3
r_full = acf_est(z, maxlag)
c0 = var(z; corrected=false)
c_all = c0 .* r_full

println("--- Problema 1 ---")
@printf("c0 = %.4f, c1 = %.4f, c2 = %.4f, c3 = %.4f\n", c_all[1], c_all[2], c_all[3], c_all[4])
@printf("r1 = %.4f, r2 = %.4f, r3 = %.4f\n", r_full[2], r_full[3], r_full[4])
ci1 = 2 / sqrt(N1)
if abs(r_full[2]) > ci1
    @printf("r1 excede aprox. +-2/sqrt(N)=%.3f -> serie SI autocorrelacionada en el rezago 1\n", ci1)
else
    @printf("r1 no excede +-2/sqrt(N)=%.3f -> sin evidencia fuerte de autocorrelacion en el rezago 1\n", ci1)
end

# f) graficar r_k, k=0,1,2,3
plt_p1f = bar(0:maxlag, r_full, legend=false, xlabel="Rezago k", ylabel="r_k",
              title="P1f: Funcion de autocorrelacion muestral (k=0..3)")
savefig(plt_p1f, "figs/P1f_acf.png")

# ================================= Problema 2 =================================
# z_t + 0.35 z_{t-1} - 0.20 z_{t-2} = a_t  ->  z_t = -0.35 z_{t-1} + 0.20 z_{t-2} + a_t
# Nota: el enunciado simula N=300 en (a) pero pide comparar con N=200 en
# (b) sin haberlo generado antes -- discrepancia del enunciado. Se generan
# N=70 y N=200 (ademas de N=300) para que la comparacion de (b) tenga sentido
# tal como esta escrita.
rng = MersenneTwister(2)
phi1, phi2 = -0.35, 0.20

z300 = simulate_ar2(phi1, phi2, 300, 100, rng)
z200 = simulate_ar2(phi1, phi2, 200, 100, rng)
z70 = simulate_ar2(phi1, phi2, 70, 100, rng)

pmax2 = 15
r300 = acf_est(z300, pmax2)
r200 = acf_est(z200, pmax2)
r70 = acf_est(z70, pmax2)

ci300 = 1.96 / sqrt(300)
plt_p2a = bar(0:pmax2, r300, legend=false, xlabel="Rezago k", ylabel="r_k",
              title="P2a: ACF de la serie AR(2) simulada, N=300")
hline!(plt_p2a, [ci300, -ci300], ls=:dash, color=:red)
savefig(plt_p2a, "figs/P2a_acf_N300.png")

ci70 = 1.96 / sqrt(70)
ci200 = 1.96 / sqrt(200)
p2b1 = bar(0:pmax2, r70, legend=false, xlabel="Rezago k", ylabel="r_k", title="P2b: ACF con N=70")
hline!(p2b1, [ci70, -ci70], ls=:dash, color=:red)
p2b2 = bar(0:pmax2, r200, legend=false, xlabel="Rezago k", ylabel="r_k", title="P2b: ACF con N=200")
hline!(p2b2, [ci200, -ci200], ls=:dash, color=:red)
savefig(plot(p2b1, p2b2, layout=(2, 1)), "figs/P2b_acf_N70_N200.png")

println("\n--- Problema 2 ---")
@printf("r1,r2 (N=300) = %.3f, %.3f\n", r300[2], r300[3])
@printf("r1,r2 (N=200) = %.3f, %.3f\n", r200[2], r200[3])
@printf("r1,r2 (N=70)  = %.3f, %.3f\n", r70[2], r70[3])
@printf("Banda de confianza 95%%: N=70 -> +-%.3f, N=200 -> +-%.3f, N=300 -> +-%.3f\n", ci70, ci200, ci300)
println("Con N=70 la ACF estimada es visiblemente mas ruidosa (banda de confianza mas ancha,")
println("mas rezagos \"significativos\" por azar) que con N=200; ambas deberian oscilar en torno")
println("a la ACF teorica del AR(2) con phi1=-0.35, phi2=0.20, pero N=200 la aproxima mejor.")

# ================================= Problema 3 =================================
# Analisis de propiedades (estabilidad, causalidad, linealidad,
# invarianza en el tiempo, memoria) -- puramente analitico, sin datos que
# graficar. Ver justificacion completa en el informe / comentarios.
println("\n--- Problema 3 ---")
println("a) T(x[n]) = g[n]*x[n], g[n] dado:")
println("   Lineal: SI (T(a*x1+b*x2)=g[n](a*x1+b*x2)=a*T(x1)+b*T(x2))")
println("   Invariante en el tiempo: NO en general (solo si g[n] es constante)")
println("   Causal: SI (y[n] depende solo de x[n])")
println("   Sin memoria: SI (y[n] depende solo de x[n], mismo instante)")
println("   Estable (BIBO): SI si y solo si g[n] esta acotada (sup|g[n]|<Inf)")
println("b) T(x[n]) = x[n] + 3*u[n+1]:")
println("   Lineal: NO (T(0)[n]=3*u[n+1]~=0 para n>=-1, viola T(0)=0 -> es afin, no lineal)")
println("   Invariante en el tiempo: NO (el termino 3*u[n+1] no se desplaza junto con x[n])")
println("   Causal: SI (y[n] depende solo de x[n])")
println("   Sin memoria: SI (y[n] depende solo de x[n], mismo instante)")
println("   Estable (BIBO): SI (si x[n] acotada, x[n]+3*u[n+1] tambien lo esta, acotado por |x|max+3)")

# ================================= Problema 4 =================================
# h[n] = a^(-n) * u[-n], 0<a<1  (anti-causal, decae para n->-infinito)
# Respuesta al escalon: s[n] = sum_{k=-inf}^{n} h[k]
# Derivacion cerrada (ver informe):
#   s[n] = 1/(1-a)            para n >= 0
#   s[n] = a^(-n) / (1-a)     para n <  0
a4 = 0.6
nmin, nmax = -60, 20
n4 = nmin:nmax
h4 = [ni <= 0 ? a4^(-ni) : 0.0 for ni in n4]

s4_numeric = cumsum(h4)
s4_analytic = [ni >= 0 ? 1 / (1 - a4) : a4^(-ni) / (1 - a4) for ni in n4]

println("\n--- Problema 4 (a=$(a4)) ---")
println("Formula cerrada: s[n] = 1/(1-a) para n>=0 ; s[n] = a^(-n)/(1-a) para n<0")
@printf("1/(1-a) = %.4f\n", 1 / (1 - a4))
@printf("Maxima diferencia numerico vs. analitico (rango truncado): %.2e\n", maximum(abs.(s4_numeric .- s4_analytic)))

p4a = bar(collect(n4), h4, legend=false, xlabel="n", ylabel="h[n]", title="P4: h[n] = a^{-n}u[-n], a=$(a4)")
p4b = plot(collect(n4), s4_numeric, marker=:circle, label="numerico (suma truncada)", xlabel="n", ylabel="s[n]",
           title="P4: Respuesta al escalon (s[n] = h[n]*u[n])")
plot!(p4b, collect(n4), s4_analytic, ls=:dash, lw=2, label="formula cerrada")
savefig(plot(p4a, p4b, layout=(2, 1)), "figs/P4_step_response.png")

# ================================= Problema 5 =================================
# y[n] - 0.75 y[n-1] + 0.125 y[n-2] = 2 x[n-1], x[n]=delta[n], y[n]=0 para n<0
# Formula cerrada (fracciones parciales, raices z=0.5 y z=0.25):
#   y[n] = 8*(0.5^n - 0.25^n) * u[n]
N5 = 20
n5 = 0:N5
offset5 = 2  # arr[i] <-> n = i-1-offset5 ; arr[1]=n=-2, arr[2]=n=-1, arr[3]=n=0, ...
y_arr = zeros(N5 + 1 + offset5)
x_arr = zeros(N5 + 1 + offset5)
x_arr[offset5+1] = 1.0   # x[0]=1 (delta[n]); x[n]=0 para n~=0 (incluye condiciones iniciales n<0)
for i in (offset5+1):length(y_arr)
    y_arr[i] = 0.75 * y_arr[i-1] - 0.125 * y_arr[i-2] + 2 * x_arr[i-1]
end
y5 = y_arr[offset5+1:end]
y5_closed = [8 * (0.5^n - 0.25^n) for n in n5]

println("\n--- Problema 5 ---")
println("Formula cerrada: y[n] = 8*(0.5^n - 0.25^n), n>=0")
print("Primeros valores (recursion):       "); println(round.(y5[1:8], digits=4))
print("Primeros valores (formula cerrada): "); println(round.(y5_closed[1:8], digits=4))
@printf("Maxima diferencia recursion vs. formula cerrada: %.2e\n", maximum(abs.(y5 .- y5_closed)))

plt_p5 = plot(collect(n5), y5, marker=:circle, label="recursion", xlabel="n", ylabel="y[n]",
              title="P5: y[n]-0.75y[n-1]+0.125y[n-2]=2x[n-1], x[n]=delta[n]")
plot!(plt_p5, collect(n5), y5_closed, ls=:dash, label="formula cerrada")
savefig(plt_p5, "figs/P5_lccde.png")

# ================================= Problema 6 =================================
# Periodicidad de exponenciales complejas: x[n]=e^(j*w0*n) es periodica
# sii w0/(2*pi) es racional p/q (en minimos terminos); el periodo minimo
# es N=q.
println("\n--- Problema 6 ---")
println("a) x[n]=e^{j*pi*n/6}: w0=pi/6, w0/(2pi)=1/12 (racional) -> periodica, N=12")
println("b) x[n]=e^{j*3*pi*n/4}: w0=3pi/4, w0/(2pi)=3/8 (racional, ya en minimos terminos) -> periodica, N=8")

n6a = 0:23
x6a = [exp(im * pi * ni / 6) for ni in n6a]
n6b = 0:15
x6b = [exp(im * 3 * pi * ni / 4) for ni in n6b]

p6a = plot(collect(n6a), real.(x6a), marker=:circle, label="Re", xlabel="n",
           title="P6a: x[n]=e^{j pi n/6}, periodo N=12")
plot!(p6a, collect(n6a), imag.(x6a), marker=:circle, label="Im")
p6b = plot(collect(n6b), real.(x6b), marker=:circle, label="Re", xlabel="n",
           title="P6b: x[n]=e^{j 3pi n/4}, periodo N=8")
plot!(p6b, collect(n6b), imag.(x6b), marker=:circle, label="Im")
savefig(plot(p6a, p6b, layout=(2, 1)), "figs/P6_periodicidad.png")

@printf("Verificacion numerica: |x[n+12]-x[n]| (caso a) max = %.2e\n", maximum(abs.(x6a[13:end] .- x6a[1:end-12])))
@printf("Verificacion numerica: |x[n+8]-x[n]| (caso b) max = %.2e\n", maximum(abs.(x6b[9:end] .- x6b[1:end-8])))

# ================================= Problema 7 =================================
# H(e^jw) = (1-e^{-j2w}) / (1 + 0.5*e^{-j4w}), x[n]=sin(pi*n/4)
w0_7 = pi / 4
H7 = (1 - exp(-im * 2 * w0_7)) / (1 + 0.5 * exp(-im * 4 * w0_7))
magH7, phH7 = abs(H7), angle(H7)

println("\n--- Problema 7 ---")
@printf("H(e^{j*pi/4}) = %.4f %+.4fi\n", real(H7), imag(H7))
@printf("|H| = %.4f (= 2*sqrt(2) = %.4f), fase = %.4f rad (= pi/4 = %.4f)\n", magH7, 2 * sqrt(2), phH7, pi / 4)
@printf("y[n] = %.4f * sin(pi*n/4 + %.4f)\n", magH7, phH7)

n7 = 0:20
x7 = [sin(w0_7 * ni) for ni in n7]
y7 = [magH7 * sin(w0_7 * ni + phH7) for ni in n7]

plt_p7 = plot(collect(n7), x7, marker=:circle, label="x[n]=sin(pi n/4)", xlabel="n", ylabel="amplitud",
              title="P7: Entrada y salida del sistema LTI")
plot!(plt_p7, collect(n7), y7, marker=:square, label="y[n]=|H|sin(pi n/4 + angle H)")
savefig(plt_p7, "figs/P7_respuesta_frecuencia.png")

# ================================= Problema 8 =================================
# r[n] = 1 para 0<=n<=M, 0 en otro caso (ventana rectangular)
# R(e^jw) = sum_{n=0}^{M} e^{-jwn} = e^{-jwM/2} * sin(w(M+1)/2)/sin(w/2)
M8 = 10
w8 = range(-pi, pi, length=1000)
R8_direct = [sum(exp(-im * wi * n) for n in 0:M8) for wi in w8]
R8_closed = [eval_R(wi, M8) for wi in w8]

println("\n--- Problema 8 (M=$(M8)) ---")
println("R(e^jw) = exp(-j*w*M/2) * sin(w(M+1)/2)/sin(w/2)")
@printf("Maxima diferencia |suma directa - formula cerrada|: %.2e\n", maximum(abs.(R8_direct .- R8_closed)))

p8a = bar(0:M8, ones(M8 + 1), legend=false, xlabel="n", ylabel="r[n]", title="P8: ventana rectangular, M=$(M8)")
p8b = plot(collect(w8), abs.(R8_direct), lw=2, label="suma directa", xlabel="omega", ylabel="|R(e^{j omega})|",
           title="P8: |R(e^{j omega})|")
plot!(p8b, collect(w8), abs.(R8_closed), ls=:dash, label="formula cerrada (Dirichlet)")
savefig(plot(p8a, p8b, layout=(2, 1)), "figs/P8_ventana_rectangular.png")

# ================================= Problema 9 =================================
# w[n] = 0.5*(1-cos(2*pi*n/M)) para 0<=n<=M, 0 en otro caso (ventana coseno-realzada/Hann)
# Usando Euler: w[n] = 0.5*r[n] - 0.25*r[n]*e^{j2pi n/M} - 0.25*r[n]*e^{-j2pi n/M}
# => W(e^jw) = 0.5*R(e^jw) - 0.25*R(e^{j(w-2pi/M)}) - 0.25*R(e^{j(w+2pi/M)})
M9 = M8
w9n = 0:M9
w9 = [0.5 * (1 - cos(2 * pi * ni / M9)) for ni in w9n]

w9freq = range(-pi, pi, length=1000)
W9_direct = [sum(w9[k+1] * exp(-im * wi * w9n[k+1]) for k in 0:M9) for wi in w9freq]

shift = 2 * pi / M9
Rfun(warr) = [eval_R(wi, M9) for wi in warr]
W9_fromR = 0.5 .* Rfun(w9freq) .- 0.25 .* Rfun(w9freq .- shift) .- 0.25 .* Rfun(w9freq .+ shift)

println("\n--- Problema 9 (M=$(M9)) ---")
println("W(e^jw) = 0.5 R(e^jw) - 0.25 R(e^{j(w-2pi/M)}) - 0.25 R(e^{j(w+2pi/M)})")
@printf("Maxima diferencia |DTFT directa - formula via R|: %.2e\n", maximum(abs.(W9_direct .- W9_fromR)))

p9a = bar(collect(w9n), w9, legend=false, xlabel="n", ylabel="w[n]", title="P9: ventana coseno-realzada (Hann), M=$(M9)")
p9b = plot(collect(w9freq), abs.(W9_direct), lw=2, label="DTFT directa", xlabel="omega", ylabel="|W(e^{j omega})|",
           title="P9: |W(e^{j omega})|")
plot!(p9b, collect(w9freq), abs.(W9_fromR), ls=:dash, label="via R(e^{j omega}) desplazada")
savefig(plot(p9a, p9b, layout=(2, 1)), "figs/P9_ventana_coseno.png")
