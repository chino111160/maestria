# Actividad no. 2 - Estimacion de modelos parametricos lineales (Least squares algorithm)
# Fuente: 03_parametricModeling.pdf, slides 26-27/56
#
# Sistema "real" (no lineal, desconocido para el estimador):
#   y0 = tan(u0 * 0.9 * pi/2)
# Modelo de aproximacion, lineal EN LOS PARAMETROS theta_i:
#   yhat(t) = sum_{i=0}^{n} theta_i * u0^i(t)
# Se estima theta por minimos cuadrados para distintos valores de n
# y se valida con la senal de error.
#
# Nota: Smart App Control bloquea las DLL precompiladas de paquetes externos
# (Plots), asi que este script solo usa la biblioteca estandar y exporta
# CSV a ./datos/. Los graficos los genera graficas_actividad2.py.

using LinearAlgebra
using Printf

# Paso 1: senal de entrada y salida real
N  = 100
u0 = collect(range(0, 1, length=N))          # N-vector
y0 = tan.(u0 .* 0.9 .* pi / 2)                # salida real

"""
    fitPolyLS(u0, y0, n)

Ajusta yhat(t) = sum_{i=0}^n theta_i * u0^i(t) por minimos cuadrados.
Phi es la matriz de regresores N x (n+1): columnas [u0^0 ... u0^n]
"""
function fitPolyLS(u0::Vector{Float64}, y0::Vector{Float64}, n::Int)
    N = length(u0)
    Phi = zeros(N, n + 1)
    for i in 0:n
        Phi[:, i+1] = u0 .^ i
    end
    theta_hat = Phi \ y0          # minimos cuadrados via QR (backslash), no inv()
    y_hat = Phi * theta_hat
    e = y0 .- y_hat
    ecm = sum(e .^ 2) / N
    return theta_hat, y_hat, e, ecm
end

# Paso 2-5: ajuste para los n resaltados en la diapositiva de solucion
n_highlight = [2, 3, 5]
thetas = Vector{Vector{Float64}}(undef, length(n_highlight))
yhats  = Vector{Vector{Float64}}(undef, length(n_highlight))
errs   = Vector{Vector{Float64}}(undef, length(n_highlight))
ecms   = zeros(length(n_highlight))

for (k, n) in enumerate(n_highlight)
    theta_hat, y_hat, e, ecm = fitPolyLS(u0, y0, n)
    thetas[k] = theta_hat
    yhats[k]  = y_hat
    errs[k]   = e
    ecms[k]   = ecm
    @printf("n = %d\n", n)
    println("  theta = ", round.(theta_hat, digits=4))
    @printf("  ECM   = %.6g\n\n", ecm)
end

mkpath("datos")

# CSV 1: u0, y0 y yhat/error para cada n resaltado
open(joinpath("datos", "ajuste.csv"), "w") do io
    println(io, "u0,y0,", join(["yhat_n$(n),e_n$(n)" for n in n_highlight], ","))
    for t in 1:N
        cols = join([@sprintf("%.10g,%.10g", yhats[k][t], errs[k][t]) for k in eachindex(n_highlight)], ",")
        @printf(io, "%.10g,%.10g,%s
", u0[t], y0[t], cols)
    end
end

# ECM vs n (barrido mas amplio, muestra la convergencia)
n_sweep = 1:8
ecm_sweep = zeros(length(n_sweep))
for (k, n) in enumerate(n_sweep)
    _, _, _, ecm = fitPolyLS(u0, y0, n)
    ecm_sweep[k] = ecm
end

open(joinpath("datos", "ecm_vs_n.csv"), "w") do io
    println(io, "n,ecm")
    for (k, n) in enumerate(n_sweep)
        @printf(io, "%d,%.10g
", n, ecm_sweep[k])
    end
end

println("Barrido n = 1..8, ECM:")
for (k, n) in enumerate(n_sweep)
    @printf("  n = %d -> ECM = %.6g\n", n, ecm_sweep[k])
end

println("\nListo. CSV guardados en ./datos/ (graficar con graficas_actividad2.py)")
