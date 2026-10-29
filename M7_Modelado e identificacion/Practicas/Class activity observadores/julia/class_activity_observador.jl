# Class activity de 06_Observers.pdf (slide 21): control por asignacion de polos con observador.
# Misma logica que matlab/class_activity_observador.m. Solo biblioteca estandar (Smart App
# Control bloquea Plots.jl): exporta CSV a ./datos/ y graficas_class_activity.py hace las figuras.

using LinearAlgebra, Printf, Statistics, DelimitedFiles

Ts = 0.05; a1 = -1.245; a2 = 0.3448; b1 = 26.29; b2 = 31.58
G = [0.0 1.0; -a2 -a1]; H = [0.0; 1.0]; C = [b2 b1]   # C: 1x2
I2 = Matrix{Float64}(I, 2, 2)
f5(x) = @sprintf("%.5g", x)

println("Polos de lazo abierto : ", round.(sort(real.(eigvals(G))), sigdigits=5))
@printf("Cero                  : z = %.4f (fuera del circulo unitario)\n", -b2 / b1)
@printf("Ganancia estatica     : %.3f\n", (b1 + b2) / (1 + a1 + a2))
Wc = [H G * H]; Nobs = [C; C * G]
@printf("rango(Wc) = %d, rango(N) = %d\n", rank(Wc), rank(Nobs))
function verificar_realizacion(G, H, C, a1, a2, b1, b2, n)
    yr = zeros(n); ys = zeros(n); xs = [0.0, 0.0]
    for k in 1:n
        ys[k] = (C * xs)[1]; xs = G * xs + H * 1.0
        yk1 = k >= 2 ? yr[k-1] : 0.0; u1 = k >= 2 ? 1.0 : 0.0
        yk2 = k >= 3 ? yr[k-2] : 0.0; u2 = k >= 3 ? 1.0 : 0.0
        yr[k] = -a1 * yk1 - a2 * yk2 + b1 * u1 + b2 * u2
    end
    return maximum(abs.(ys - yr))
end
dif_realizacion = verificar_realizacion(G, H, C, a1, a2, b1, b2, 30)
@printf("Realizacion vs. ecuacion en diferencias (escalon): max|dif| = %.2e\n\n", dif_realizacion)

dpole(zeta, ts) = (sg = 4 / ts; wd = sg / zeta * sqrt(1 - zeta^2); exp((-sg + im * wd) * Ts))
pc = dpole(0.7, 0.40); po = dpole(0.7, 0.15)
@printf("Polos controlador : %.4f %+.4fj\n", real(pc), imag(pc))
@printf("Polos observador  : %.4f %+.4fj (Bessel-like zeta=0.7)  y  z = 0 (deadbeat)\n", real(po), imag(po))
cc = [1.0, -2 * real(pc), abs2(pc)]; co = [1.0, -2 * real(po), abs2(po)]
K = ([0.0 1.0] / Wc) * (G^2 + cc[2] * G + cc[3] * I2)
Ke = (G^2 + co[2] * G + co[3] * I2) / Nobs * [0.0, 1.0]
Ke_db = (G^2) / Nobs * [0.0, 1.0]
Nbar = 1 / ((C / (I2 - G + H * K)) * H)[1]
println("K     = [", join(f5.(K), " "), "]")
println("Ke    = [", join(f5.(Ke), " "), "]")
println("Ke_db = [", join(f5.(Ke_db), " "), "]")
@printf("Nbar  = %.6f\n", Nbar)
Acl = [G-H*K H*K; zeros(2, 2) G-Ke*C]
println("Autovalores de [G-HK, HK; 0, G-KeC] (separacion): ", round.(sort(eigvals(Acl), by=z -> (real(z), imag(z))), digits=4), "\n")

function ruido(n, sigma)
    s = 12345.0; w = zeros(n)
    for k in 1:n
        s = mod(48271.0 * s, 2147483647.0); w[k] = sigma * sqrt(12) * (s / 2147483647.0 - 0.5)
    end
    return w
end

function simular(G, H, C, Cp, K, Ke, Nbar, n, xt0, sigma, modo)
    x = [0.0, 0.0]; xt = copy(xt0); w = ruido(n, sigma)
    y = zeros(n); u = zeros(n); ee = zeros(n)
    for k in 1:n
        yk = (Cp * x)[1]; y[k] = yk; ym = yk + w[k]
        uk = modo == :true ? (-K * x)[1] + Nbar : (-K * xt)[1] + Nbar
        u[k] = uk; ee[k] = norm(x - xt)
        xt = G * xt + H * uk + Ke * (ym - (C * xt)[1])
        x = G * x + H * uk
    end
    return (y=y, u=u, ee=ee)
end

nstep = 100; xt0 = [0.01, -0.01]
S_true = simular(G, H, C, C, K, Ke, Nbar, nstep, xt0, 0.0, :true)
S_bes = simular(G, H, C, C, K, Ke, Nbar, nstep, xt0, 0.0, :obs)
S_db = simular(G, H, C, C, K, Ke_db, Nbar, nstep, xt0, 0.0, :obs)
println("Experimento 1 (escalon r=1):")
for (nom, S) in (("estado real", S_true), ("observador (zeta 0.7)", S_bes), ("observador deadbeat", S_db))
    os = 100 * (maximum(S.y) - 1); ts = findlast(abs.(S.y .- 1) .> 0.02) * Ts
    @printf("  %-22s: sobreimpulso %5.1f %%, ts(2%%) %.2f s, |u|max %.5f, y(final) %.6f\n", nom, os, ts, maximum(abs.(S.u)), S.y[end])
end
println("  Error de estimacion ||x-xt||: k=1..6 (zeta 0.7): ", round.(S_bes.ee[1:6], sigdigits=4))
println("  Error de estimacion ||x-xt||: k=1..6 (deadbeat): ", round.(S_db.ee[1:6], sigdigits=4), "\n")

sigma = 0.02; idx = 21:nstep
Sn_bes = simular(G, H, C, C, K, Ke, Nbar, nstep, [0.0, 0.0], sigma, :obs)
Sn_db = simular(G, H, C, C, K, Ke_db, Nbar, nstep, [0.0, 0.0], sigma, :obs)
rmsf(v) = sqrt(mean(v .^ 2))
@printf("Experimento 2 (ruido sigma = %.2f, k = 21..%d):\n", sigma, nstep)
@printf("  zeta 0.7: RMS(y-1) = %.4f, std(u) = %.5f, RMS(error de estado) = %.4f\n", rmsf(Sn_bes.y[idx] .- 1), std(Sn_bes.u[idx]), rmsf(Sn_bes.ee[idx]))
@printf("  deadbeat: RMS(y-1) = %.4f, std(u) = %.5f, RMS(error de estado) = %.4f\n\n", rmsf(Sn_db.y[idx] .- 1), std(Sn_db.u[idx]), rmsf(Sn_db.ee[idx]))

S_g = simular(G, H, C, 1.2 .* C, K, Ke, Nbar, nstep, [0.0, 0.0], 0.0, :obs)
@printf("Experimento 3 (ganancia +20%%): y(final) = %.4f (error de regimen %.1f %%)\n", S_g.y[end], 100 * (S_g.y[end] - 1))

mkpath("datos")
t = collect(0:nstep-1) .* Ts
writedlm(joinpath("datos", "escalon.csv"),
         vcat(["t" "y_true" "y_bes" "y_db" "u_true" "u_bes" "u_db" "e_bes" "e_db"],
              hcat(t, S_true.y, S_bes.y, S_db.y, S_true.u, S_bes.u, S_db.u, S_bes.ee, S_db.ee)), ',')
writedlm(joinpath("datos", "ruido.csv"),
         vcat(["t" "y_bes" "y_db" "u_bes" "u_db"], hcat(t, Sn_bes.y, Sn_db.y, Sn_bes.u, Sn_db.u)), ',')
println("\nListo. CSV en ./datos/ (graficar con graficas_class_activity.py)")
