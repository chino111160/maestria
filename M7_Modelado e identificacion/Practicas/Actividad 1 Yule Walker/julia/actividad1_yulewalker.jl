#=
Actividad no. 1 - Estimacion de parametros AR por ecuaciones de Yule-Walker
Curso M7 - Modelado e Identificacion (Minchala), 03_parametricModeling.pdf, slide 8
Datos: ar.txt (misma carpeta que este script)

Pasos que pide la actividad:
 1) Estimar los parametros de una estructura AR(p) por Yule-Walker
 2) Determinar la varianza y el espectro de potencia DEL MODELO (no de los datos crudos)
 3) Sintetizar la serie y calcular el error con (i) las mismas condiciones
    iniciales que los datos reales, y (ii) condiciones iniciales distintas
 4) Graficar el error y calcular: estadistica descriptiva, ACF, espectro
 5) Repetir la sintesis para horizontes de prediccion N = 5, 10, 15

Paquetes necesarios (si no los tienes): ] add DelimitedFiles Statistics Plots Printf
=#

using DelimitedFiles
using Statistics
using LinearAlgebra
using Random
using Printf
using Plots

isdir("figs") || mkdir("figs")

# ============================ Funciones auxiliares ============================

"""Autocorrelacion muestral, misma convencion que el script de referencia del
curso: todos los rezagos promedian sobre el mismo rango 1:N-pmax (no 1:N-j)."""
function sample_acf(z::Vector{Float64}, pmax::Int)
    N = length(z)
    mu = mean(z)
    c = zeros(pmax + 1)
    for j in 0:pmax
        for k in 1:(N - pmax)
            c[j+1] += (z[k] - mu) * (z[k+j] - mu)
        end
    end
    c ./= N
    return c ./ c[1]            # rho_0=1, rho_1, ..., rho_pmax
end

"""Recursion de Levinson-Durbin: resuelve Yule-Walker de forma incremental y
de paso da la funcion de autocorrelacion parcial (PACF), util para elegir
el orden p del modelo."""
function levinson_durbin(r::Vector{Float64}, pmax::Int)
    pacf = zeros(pmax)
    phi = Float64[]
    E = r[1]
    for k in 1:pmax
        if k == 1
            kk = r[2] / E
        else
            acc = r[k+1] - dot(phi, reverse(r[2:k]))
            kk = acc / E
        end
        phi = vcat(phi .- kk .* reverse(phi), kk)
        E *= (1 - kk^2)
        pacf[k] = kk
    end
    return pacf
end

"""Resuelve las ecuaciones de Yule-Walker (matriz de Toeplitz) para el
orden p, a partir del vector de autocorrelacion r (r[1]=rho_0=1)."""
function yule_walker(r::Vector{Float64}, p::Int)
    P = [r[abs(i - j) + 1] for i in 1:p, j in 1:p]
    rho = r[2:p+1]
    return P \ rho
end

"""Sintetiza una serie AR(p) con los phi y la varianza de ruido dados,
partiendo de las condiciones iniciales `ic` (vector de largo p)."""
function synthesize_ar(phi::Vector{Float64}, sigma_a2::Float64, N::Int,
                        ic::Vector{Float64}, rng::AbstractRNG)
    p = length(phi)
    ze = zeros(N)
    ze[1:p] = ic
    a = randn(rng, N) .* sqrt(sigma_a2)
    for k in (p+1):N
        ze[k] = dot(phi, reverse(ze[k-p:k-1])) + a[k]
    end
    return ze
end

"""Periodograma clasico via DFT manual (N=100 es chico, no hace falta FFTW):
S(f_k) = (1/N)|sum_n e[n]*exp(-i2*pi*f_k*n)|^2, f_k = k/N, k=0..N/2."""
function periodogram_manual(e::Vector{Float64})
    N = length(e)
    ee = e .- mean(e)
    half = div(N, 2) + 1
    freqs = (0:half-1) ./ N
    pxx = zeros(half)
    for (i, f) in enumerate(freqs)
        s = sum(ee[n+1] * exp(-im * 2pi * f * n) for n in 0:N-1)
        pxx[i] = abs2(s) / N
    end
    return pxx, freqs
end

"""Estadistica descriptiva + ACF + espectro de una senal de error; imprime
el resumen y devuelve la figura para poder guardarla si se quiere."""
function analyze_error(e::Vector{Float64}, label::String, pmax::Int; figpath::Union{String,Nothing}=nothing)
    println("\n--- Error: $label ---")
    mu_e = mean(e)
    sd_e = std(e; corrected=false)
    skew = mean((e .- mu_e) .^ 3) / sd_e^3
    kurt = mean((e .- mu_e) .^ 4) / sd_e^4          # kurtosis "cruda" (no exceso), consistente con MATLAB kurtosis()
    @printf("media = %.5f, var = %.5f, std = %.5f\n", mu_e, sd_e^2, sd_e)
    @printf("skewness = %.5f, kurtosis = %.5f\n", skew, kurt)

    r_e = sample_acf(e, pmax)
    ci = 1.96 / sqrt(length(e))
    @printf("IC 95%% para ACF: +-%.5f\n", ci)
    println("r_e (rezagos 0..$pmax): ", round.(r_e, digits=4))
    pxx, freqs = periodogram_manual(e)

    p1 = plot(e, lw=1.5, legend=false, title="Senal de error: $label")
    p2 = bar(0:pmax, r_e, legend=false, title="ACF del error")
    hline!(p2, [ci, -ci], ls=:dash, color=:red)
    # se excluye f=0 (componente DC, ~0 tras centrar la senal): en escala
    # log distorsiona el eje porque cae varios ordenes de magnitud
    p3 = plot(freqs[2:end], pxx[2:end], yscale=:log10, lw=1.5, legend=false,
              xlabel="Frecuencia normalizada f", ylabel="S_e(f)",
              title="Periodograma del error")
    plt = plot(p1, p2, p3, layout=(3, 1))
    if figpath !== nothing
        savefig(plt, figpath)
    end
    return plt
end

# =================================== 1. Datos ===================================

raw = readdlm("ar.txt", ',', Float64; skipblanks=true)
z = vec(raw)
z = z .- mean(z)                # centrar (los datos ya vienen ~centrados, por seguridad)
N = length(z)
t = 0:(N-1)

println("Datos cargados: N = $N muestras")

# ============================ 2. Autocorrelacion muestral ========================

pmax = 10
r = sample_acf(z, pmax)

# ==================== 3. Seleccion del orden p via PACF ==========================
# La actividad no fija p explicitamente: se elige como el ultimo rezago cuya
# PACF sale de la banda de confianza del 95% (+-1.96/sqrt(N)). Cambia
# manualmente la variable `p` mas abajo si tu profesor pidio un orden distinto.

pacf = levinson_durbin(r, pmax)
ci = 1.96 / sqrt(N)
sig_idx = findall(abs.(pacf) .> ci)
p_hat = isempty(sig_idx) ? 1 : maximum(sig_idx)
println("Orden AR seleccionado por PACF (IC 95%): p = $p_hat")

plt_pacf = bar(1:pmax, pacf, legend=false, xlabel="Rezago k", ylabel="PACF(k)",
               title="PACF (Levinson-Durbin) y banda de 95%")
hline!(plt_pacf, [ci, -ci], ls=:dash, color=:red)
savefig(plt_pacf, "figs/01_pacf.png")
display(plt_pacf)

# ================ 4. Ecuaciones de Yule-Walker para el orden elegido =============

p = p_hat                        # <- fuerza otro valor aqui si hace falta
phi = yule_walker(r, p)

gamma0_hat = var(z; corrected=false)                 # varianza del proceso (muestral)
sigma_a2 = gamma0_hat * (1 - dot(r[2:p+1], phi))      # varianza del ruido blanco

println("\nphi estimado: ", phi)
@printf("Varianza del proceso (gamma0):        %.5f\n", gamma0_hat)
@printf("Varianza del ruido blanco (sigma_a^2): %.5f\n", sigma_a2)

# =================== 5. Espectro de potencia TEORICO del modelo ==================

f = 0:0.001:0.5
den = [1 - sum(phi[k] * exp(-im * 2pi * k * fi) for k in 1:p) for fi in f]
pf = sigma_a2 ./ abs2.(den)

plt_spec = plot(f, pf, yscale=:log10, lw=2, legend=false,
                xlabel="Frecuencia normalizada f", ylabel="S_z(f)",
                title="Espectro de potencia teorico del AR($p) estimado")
savefig(plt_spec, "figs/02_espectro.png")
display(plt_spec)

# ============== 6. Sintesis con dos condiciones iniciales distintas ==============

rng = MersenneTwister(1)   # reproducibilidad; cambia la semilla para otra corrida

# i) mismas condiciones iniciales que los datos reales
ze_same = synthesize_ar(phi, sigma_a2, N, z[1:p], rng)
e_same = z .- ze_same

# ii) condiciones iniciales distintas (aleatorias)
ic_rand = randn(rng, p) .* std(z; corrected=false)
ze_rand = synthesize_ar(phi, sigma_a2, N, ic_rand, rng)
e_rand = z .- ze_rand

p1 = plot(t, z, label="z_t (real)", lw=1.5, title="Mismas condiciones iniciales")
plot!(p1, t, ze_same, label="ze_t (sintetizada)", lw=1.5)
p2 = plot(t, z, label="z_t (real)", lw=1.5, title="Condiciones iniciales distintas")
plot!(p2, t, ze_rand, label="ze_t (sintetizada)", lw=1.5)
plt_series = plot(p1, p2, layout=(2, 1))
savefig(plt_series, "figs/03_series_sintetizadas.png")
display(plt_series)

# ========================== 7. Analisis del error =================================

display(analyze_error(e_same, "mismas condiciones iniciales", pmax; figpath="figs/04_error_mismasCI.png"))
display(analyze_error(e_rand, "condiciones iniciales distintas", pmax; figpath="figs/05_error_CIdistintas.png"))

# ================= 8. Horizontes de prediccion variables N=5,10,15 ===============

horizons = [5, 10, 15]
mse_h = zeros(length(horizons))
plots_h = Any[]

for (i, Nh) in enumerate(horizons)
    zeh = synthesize_ar(phi, sigma_a2, Nh, z[1:p], rng)
    eh = z[1:Nh] .- zeh
    mse_h[i] = mean(eh .^ 2)
    ph = plot(0:Nh-1, z[1:Nh], marker=:circle, label="real",
              title="Horizonte N=$Nh (MSE=$(round(mse_h[i], digits=4)))")
    plot!(ph, 0:Nh-1, zeh, marker=:xcross, label="sintetizada")
    push!(plots_h, ph)
end
plt_horizons = plot(plots_h..., layout=(length(horizons), 1))
savefig(plt_horizons, "figs/06_horizontes.png")
display(plt_horizons)

println("\nMSE por horizonte de prediccion:")
for (i, Nh) in enumerate(horizons)
    @printf("  N=%2d -> MSE = %.5f\n", Nh, mse_h[i])
end
