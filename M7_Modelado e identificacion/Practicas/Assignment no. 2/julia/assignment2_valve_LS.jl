# Assignment no. 2 (item 3) - Minimos cuadrados (ARX) sobre el dataset de la valvula
# Fuente: 03_parametricModeling.pdf, slide 55/56. Misma logica que matlab/assignment2_valve_LS.m
#   Modelo A: ARX estricto (sin constante), condiciones iniciales cero.
#   Modelo B: ARX con constante c, condicion inicial = estacionario a u = 2 V.
# Solo biblioteca estandar (Smart App Control bloquea Plots.jl); exporta CSV a ./datos/
# y los graficos los genera graficas_assignment2.py.

using DelimitedFiles, LinearAlgebra, Printf

M = readdlm(joinpath("data", "valveProp.csv"), ',', Float64; skipstart=1)
u, q, x = M[:, 1], M[:, 2], M[:, 3]
N = length(u); Ts = 1.0
na, nb = 1, 1

function fitARX(y, u, na, nb, d, bias)
    km = max(na, nb + d) + 1
    rows = km:length(y)
    Phi = zeros(length(rows), na + nb + (bias ? 1 : 0))
    for j in 1:na;  Phi[:, j]      = y[rows .- j];         end
    for j in 1:nb;  Phi[:, na + j] = u[rows .- j .- d];    end
    bias && (Phi[:, end] .= 1.0)
    Y = y[rows]
    theta = Phi \ Y
    e = Y - Phi * theta
    return theta, sum(e .^ 2)
end

function simARX(theta, na, nb, d, bias, u, u0, y0)
    km = max(na, nb + d) + 1
    n = length(u)
    up = vcat(fill(u0, km), u)
    yp = zeros(km + n); yp[1:km] .= y0
    for k in km+1:km+n
        acc = 0.0
        for j in 1:na; acc += theta[j] * yp[k - j]; end
        for j in 1:nb; acc += theta[na + j] * up[k - j - d]; end
        bias && (acc += theta[end])
        yp[k] = acc
    end
    return yp[km+1:end]
end

println("Barrido del retardo d (na=nb=1, modelo B): costo J = sum(e^2)")
dgrid = 0:8
Jq = zeros(length(dgrid)); Jx = zeros(length(dgrid))
for (i, d) in enumerate(dgrid)
    Jq[i] = fitARX(q, u, na, nb, d, true)[2]
    Jx[i] = fitARX(x, u, na, nb, d, true)[2]
    @printf("  d = %d:  J_q = %9.4f   J_x = %9.4f\n", d, Jq[i], Jx[i])
end
d_q = dgrid[argmin(Jq)]; d_x = dgrid[argmin(Jx)]
@printf("Retardo elegido: d_q = %d, d_x = %d\n\n", d_q, d_x)

salidas = [("Flujo q [l/min]", q, d_q), ("Posicion x [rad]", x, d_x)]
fitpct(y, yh) = 100 * (1 - norm(y - yh) / norm(y .- sum(y) / length(y)))

mkpath("datos")
t = collect(0:N-1) .* Ts
ajuste = Matrix{Float64}(undef, N, 1 + 1 + 2 * 3)   # t, u, (y, yA, yB) x 2 salidas
ajuste[:, 1] = t; ajuste[:, 2] = u

Nsim = 150
ts = collect(0:Nsim-1) .* Ts
uc_step = fill(5.0, Nsim)
uc_sin  = 5 .+ 2.5 .* sin.(2pi * 0.1 .* ts)
sint = Matrix{Float64}(undef, Nsim, 1 + 2 * 2 * 2)   # t, (q|x) x (step|sin) x (A|B)
sint[:, 1] = ts
col = 2

for (s, (nombre, y, d)) in enumerate(salidas)
    thA, JA = fitARX(y, u, na, nb, d, false)
    thB, JB = fitARX(y, u, na, nb, d, true)
    println("=== $nombre  (d = $d) ===")
    @printf("Modelo A: a1 = %.5f  b1 = %.5f            J = %.4f  Kdc = %.4f\n", thA[1], thA[2], JA, thA[2] / (1 - thA[1]))
    @printf("Modelo B: a1 = %.5f  b1 = %.5f  c = %.5f  J = %.4f  Kdc = %.4f\n", thB[1], thB[2], thB[3], JB, thB[2] / (1 - thB[1]))
    yA = simARX(thA, na, nb, d, false, u, 0.0, 0.0)
    yB = simARX(thB, na, nb, d, true, u, u[1], y[1])
    @printf("FIT (simulacion libre, registro completo): A = %.1f %%   B = %.1f %%\n\n", fitpct(y, yA), fitpct(y, yB))
    ajuste[:, 1 + 1 + (s - 1) * 3 + 1] = y
    ajuste[:, 1 + 1 + (s - 1) * 3 + 2] = yA
    ajuste[:, 1 + 1 + (s - 1) * 3 + 3] = yB
    yss2 = (thB[2] * 2 + thB[3]) / (1 - thB[1])
    for (nc, uc) in (("Escalon 5 V", uc_step), ("Senoidal", uc_sin))
        ysA = simARX(thA, na, nb, d, false, uc, 0.0, 0.0)
        ysB = simARX(thB, na, nb, d, true, uc, 2.0, yss2)
        global col
        sint[:, col] = ysA; sint[:, col + 1] = ysB; col += 2
        @printf("%s | %s: A final=%.3f  B final=%.3f\n", nombre, nc, ysA[end], ysB[end])
    end
    println()
end

writedlm(joinpath("datos", "ajuste.csv"), vcat(["t" "u" "q" "q_A" "q_B" "x" "x_A" "x_B"], ajuste), ',')
writedlm(joinpath("datos", "sintesis.csv"),
         vcat(["t" "q_step_A" "q_step_B" "q_sin_A" "q_sin_B" "x_step_A" "x_step_B" "x_sin_A" "x_sin_B"], sint), ',')
println("Listo. CSV en ./datos/ (graficar con graficas_assignment2.py)")
