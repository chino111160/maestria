# =============================================================================
# PROYECTO: K-means en Gemelos Digitales para Movilidad Urbana Sostenible
# Maestría en Ciencias de la Ingeniería Eléctrica – Universidad de Cuenca
# Autor: Efrain Adolfo Alvarado Plasencia
# Lenguaje: Julia 1.10+ | IDE: Visual Studio Code
#
# INSTRUCCIONES DE INSTALACIÓN (ejecutar una sola vez en REPL de Julia):
#   using Pkg
#   Pkg.add(["CSV","DataFrames","Statistics","Clustering","MultivariateStats",
#            "Plots","StatsPlots","Distances","Random","LinearAlgebra"])
# =============================================================================

using CSV, DataFrames, Statistics, Clustering, MultivariateStats
using Plots, StatsPlots, Distances, Random, LinearAlgebra
gr()   # backend Plots
Random.seed!(42)

# ── Rutas a los datasets ──────────────────────────────────────────────────────
const DATA_DIR = joinpath(raw"C:\Users\chino\Documents\maestria\M5RRCC\julia\K means", "datasets")
const OUT_DIR  = joinpath(raw"C:\Users\chino\Documents\maestria\M5RRCC\julia\K means", "resultados_julia")
mkpath(OUT_DIR)

# =============================================================================
# ── FUNCIONES UTILITARIAS ────────────────────────────────────────────────────
# =============================================================================

"""Estandarización Z-score columna a columna."""
function estandarizar(X::Matrix{Float64})
    μ = mean(X, dims=1)
    σ = std(X,  dims=1)
    σ[σ .== 0] .= 1.0          # evitar división por cero
    return (X .- μ) ./ σ, μ, σ
end

"""K-means++ : selección inteligente de centroides iniciales."""
function kmeans_pp(X::Matrix{Float64}, k::Int; max_iter=300, tol=1e-4)
    result = kmeans(X', k;
                    init=:kmpp,
                    maxiter=max_iter,
                    tol=tol,
                    display=:none)
    return result
end

"""WCSS (Within-Cluster Sum of Squares)."""
wcss(result) = result.totalcost

"""Índice Silhouette (promedio sobre todas las muestras)."""
function silhouette_avg(X::Matrix{Float64}, labels::Vector{Int})
    D = pairwise(Euclidean(), X', X')
    s = silhouettes(labels, D)
    return mean(s)
end

"""Índice Davies-Bouldin."""
function davies_bouldin(X::Matrix{Float64}, labels::Vector{Int}, k::Int)
    centroids = [mean(X[labels .== c, :], dims=1) for c in 1:k]
    σ = [mean(sqrt.(sum((X[labels .== c, :] .- centroids[c]).^2, dims=2))) for c in 1:k]
    db = 0.0
    for i in 1:k
        max_ratio = 0.0
        for j in 1:k
            if i != j
                d_ij = norm(vec(centroids[i]) .- vec(centroids[j]))
                ratio = (σ[i] + σ[j]) / max(d_ij, 1e-10)
                max_ratio = max(max_ratio, ratio)
            end
        end
        db += max_ratio
    end
    return db / k
end

"""Índice Calinski-Harabasz."""
function calinski_harabasz(X::Matrix{Float64}, labels::Vector{Int}, k::Int)
    n = size(X, 1)
    grand_mean = mean(X, dims=1)
    SS_B = sum([sum(labels .== c) * sum((mean(X[labels .== c, :], dims=1) .- grand_mean).^2)
                for c in 1:k])
    SS_W = sum([sum((X[labels .== c, :] .- mean(X[labels .== c, :], dims=1)).^2)
                for c in 1:k])
    return (SS_B / (k-1)) / max(SS_W / (n-k), 1e-10)
end

"""PCA: retorna scores (n × n_comp) y varianza explicada."""
function aplicar_pca(X::Matrix{Float64}, n_comp::Int)
    model = fit(PCA, X'; maxoutdim=n_comp, pratio=1.0)
    scores = predict(model, X')'
    var_exp = principalvars(model) ./ tvar(model)
    return Matrix{Float64}(scores), var_exp, model
end

"""Método del Codo: WCSS para k = 2..kmax."""
function metodo_codo(X::Matrix{Float64}; kmax=12)
    wcss_vals = Float64[]
    for k in 2:kmax
        r = kmeans_pp(X, k)
        push!(wcss_vals, wcss(r))
    end
    return collect(2:kmax), wcss_vals
end

"""Imprime tabla de métricas."""
function imprimir_metricas(nombre, k, m_sin, m_con)
    println("\n┌─────────────────────────────────────────────────────────┐")
    println("│  $nombre  (k=$k)")
    println("├──────────────────────┬──────────────┬────────────────────┤")
    println("│  Métrica             │   Sin PCA    │   Con PCA          │")
    println("├──────────────────────┼──────────────┼────────────────────┤")
    for key in keys(m_sin)
        println("│  $(rpad(key, 20))│  $(rpad(round(m_sin[key],digits=4), 12))│  $(round(m_con[key],digits=4))")
    end
    println("└──────────────────────┴──────────────┴────────────────────┘")
end

# =============================================================================
# ══ CASO 1 – CLASIFICACIÓN DE VEHÍCULOS (VisDrone-2019) ═════════════════════
# =============================================================================
println("\n" * "="^60)
println("  CASO 1: Clasificación de Vehículos (VisDrone-2019)")
println("="^60)

df1 = CSV.read(joinpath(DATA_DIR, "dataset_caso1_vehiculos.csv"), DataFrame)
feats1 = ["ancho_px","alto_px","proporcion","area_px2"]
X1_raw = Matrix{Float64}(df1[:, feats1])
y1     = df1.label .+ 1          # Julia indexa desde 1
K1 = 5

# ── Estandarización ──
X1, μ1, σ1 = estandarizar(X1_raw)

# ── Elbow ──
ks1, wcss1_vals = metodo_codo(X1; kmax=10)
p_elbow1 = plot(ks1, wcss1_vals, marker=:circle, lw=2, color=:steelblue,
                xlabel="k", ylabel="WCSS", title="Caso 1 – Codo",
                label="WCSS", vline=[K1], vlinecolor=:red, vlinestyle=:dash)
savefig(p_elbow1, joinpath(OUT_DIR, "c1_codo.png"))

# ── K-means++ sin PCA ──
km1 = kmeans_pp(X1, K1)
labels1 = assignments(km1)

# ── PCA + K-means ──
Xp1, var1, pca1_model = aplicar_pca(X1, 2)
km1p = kmeans_pp(Xp1, K1)
labels1p = assignments(km1p)

# ── Métricas ──
m1_sin = Dict("Silhouette" => silhouette_avg(X1, labels1),
              "Davies_Bouldin" => davies_bouldin(X1, labels1, K1),
              "Calinski_Harabasz" => calinski_harabasz(X1, labels1, K1),
              "WCSS" => wcss(km1))
m1_con = Dict("Silhouette" => silhouette_avg(Xp1, labels1p),
              "Davies_Bouldin" => davies_bouldin(Xp1, labels1p, K1),
              "Calinski_Harabasz" => calinski_harabasz(Xp1, labels1p, K1),
              "WCSS" => wcss(km1p))
imprimir_metricas("Caso 1 – Vehículos", K1, m1_sin, m1_con)

# ── Visualización ──
clases_c1 = ["Automóvil","Camioneta","Bus","Moto","Triciclo"]
p1a = scatter(X1[:,1], X1[:,2], group=labels1,
              xlabel="Ancho (estand.)", ylabel="Alto (estand.)",
              title="Caso 1 – Sin PCA", legend=:topright,
              markersize=3, alpha=0.6)
p1b = scatter(Xp1[:,1], Xp1[:,2], group=labels1p,
              xlabel="PC1 ($(round(var1[1]*100,digits=1))%)",
              ylabel="PC2 ($(round(var1[2]*100,digits=1))%)",
              title="Caso 1 – Con PCA", legend=:topright,
              markersize=3, alpha=0.6)
savefig(plot(p1a, p1b, layout=(1,2), size=(900,380)), joinpath(OUT_DIR,"c1_clusters.png"))

# ── Varianza PCA ──
pca1_full = fit(PCA, X1'; maxoutdim=size(X1,2), pratio=1.0)
var1_full = principalvars(pca1_full) ./ tvar(pca1_full)
p1v = bar(1:length(var1_full), var1_full.*100, xlabel="Componente",
          ylabel="Varianza explicada (%)", title="Caso 1 – Varianza PCA",
          color=:steelblue, alpha=0.8, label="Var. individual")
plot!(twinx(), 1:length(var1_full), cumsum(var1_full).*100,
      color=:red, lw=2, label="Acumulada", ylabel="Var. acumulada (%)")
savefig(p1v, joinpath(OUT_DIR,"c1_pca_varianza.png"))
println("  ✓ Caso 1 completado — var PCA: $(round.(var1.*100,digits=1))%")

# =============================================================================
# ══ CASO 2 – PATRONES TEMPORALES DE TRÁFICO (METR-LA) ═══════════════════════
# =============================================================================
println("\n" * "="^60)
println("  CASO 2: Patrones Temporales de Tráfico (METR-LA)")
println("="^60)

df2 = CSV.read(joinpath(DATA_DIR, "dataset_caso2_patrones.csv"), DataFrame)
feats2 = ["h$(lpad(i,2,'0'))" for i in 0:23]
X2_raw = Matrix{Float64}(df2[:, feats2])
y2     = df2.estado_real .+ 1
K2 = 5

X2, μ2, σ2 = estandarizar(X2_raw)

ks2, wcss2_vals = metodo_codo(X2; kmax=10)
p_elbow2 = plot(ks2, wcss2_vals, marker=:circle, lw=2, color=:green,
                xlabel="k", ylabel="WCSS", title="Caso 2 – Codo", label="WCSS",
                vline=[K2], vlinecolor=:red)
savefig(p_elbow2, joinpath(OUT_DIR,"c2_codo.png"))

km2  = kmeans_pp(X2, K2); labels2  = assignments(km2)
Xp2, var2, pca2_model = aplicar_pca(X2, 2)
km2p = kmeans_pp(Xp2, K2); labels2p = assignments(km2p)

m2_sin = Dict("Silhouette"        => silhouette_avg(X2, labels2),
              "Davies_Bouldin"     => davies_bouldin(X2, labels2, K2),
              "Calinski_Harabasz"  => calinski_harabasz(X2, labels2, K2),
              "WCSS"               => wcss(km2))
m2_con = Dict("Silhouette"        => silhouette_avg(Xp2, labels2p),
              "Davies_Bouldin"     => davies_bouldin(Xp2, labels2p, K2),
              "Calinski_Harabasz"  => calinski_harabasz(Xp2, labels2p, K2),
              "WCSS"               => wcss(km2p))
imprimir_metricas("Caso 2 – Patrones Tráfico", K2, m2_sin, m2_con)

# Perfiles por cluster
horas = 0:23
estado_names2 = ["Laborable normal","Pico extremo","Sábado","Domingo/Feriado","Evento especial"]
p2a = plot(title="Caso 2 – Perfiles medios (Sin PCA)", xlabel="Hora", ylabel="Flujo (veh/h)")
for c in 1:K2
    mask = labels2 .== c
    perfil = vec(mean(X2_raw[mask, :], dims=1))
    plot!(p2a, horas, perfil, lw=2, label="Cluster $c (n=$(sum(mask)))")
end
p2b = scatter(Xp2[:,1], Xp2[:,2], group=labels2p,
              xlabel="PC1 ($(round(var2[1]*100,digits=1))%)",
              ylabel="PC2 ($(round(var2[2]*100,digits=1))%)",
              title="Caso 2 – Con PCA", markersize=4, alpha=0.7)
savefig(plot(p2a, p2b, layout=(1,2), size=(1000,400)), joinpath(OUT_DIR,"c2_clusters.png"))

pca2_full = fit(PCA, X2'; maxoutdim=size(X2,2), pratio=1.0)
var2_full = principalvars(pca2_full) ./ tvar(pca2_full)
println("  ✓ Caso 2 completado — var PCA: $(round.(var2.*100,digits=1))%")
println("  📌 Mejora Silhouette PCA: $(round(m2_con["Silhouette"]-m2_sin["Silhouette"],digits=4))")

# =============================================================================
# ══ CASO 3 – ESTADOS PARA WEBSTER (SCATS/SCOOT stats) ═══════════════════════
# =============================================================================
println("\n" * "="^60)
println("  CASO 3: Estados de Flujo para Webster Dinámico")
println("="^60)

df3 = CSV.read(joinpath(DATA_DIR, "dataset_caso3_webster.csv"), DataFrame)
feats3 = ["flujo_N","flujo_S","flujo_E","flujo_O"]
X3_raw = Matrix{Float64}(df3[:, feats3])
y3     = df3.label .+ 1
K3 = 6

X3, μ3, σ3 = estandarizar(X3_raw)
ks3, wcss3_vals = metodo_codo(X3; kmax=12)

km3  = kmeans_pp(X3, K3); labels3  = assignments(km3)
Xp3, var3, pca3_model = aplicar_pca(X3, 2)
km3p = kmeans_pp(Xp3, K3); labels3p = assignments(km3p)

m3_sin = Dict("Silhouette"       => silhouette_avg(X3, labels3),
              "Davies_Bouldin"    => davies_bouldin(X3, labels3, K3),
              "Calinski_Harabasz" => calinski_harabasz(X3, labels3, K3),
              "WCSS"              => wcss(km3))
m3_con = Dict("Silhouette"       => silhouette_avg(Xp3, labels3p),
              "Davies_Bouldin"    => davies_bouldin(Xp3, labels3p, K3),
              "Calinski_Harabasz" => calinski_harabasz(Xp3, labels3p, K3),
              "WCSS"              => wcss(km3p))
imprimir_metricas("Caso 3 – Webster", K3, m3_sin, m3_con)

# Centroides en escala original
cents3_orig = km3.centers' .* σ3 .+ μ3
println("  Centroides (flujo_N, flujo_S, flujo_E, flujo_O) [veh/5min]:")
estado_names3 = ["Madrugada","Mañana normal","Pico mañana","Mediodía","Pico tarde","Noche"]
for c in 1:K3
    vals = round.(cents3_orig[c,:], digits=1)
    println("    Estado $c: N=$(vals[1])  S=$(vals[2])  E=$(vals[3])  O=$(vals[4])")
end

p3a = scatter(X3_raw[:,1], X3_raw[:,2], group=labels3,
              xlabel="Flujo Norte (veh/5min)", ylabel="Flujo Sur (veh/5min)",
              title="Caso 3 – Sin PCA (N vs S)", markersize=3, alpha=0.5)
p3b = scatter(Xp3[:,1], Xp3[:,2], group=labels3p,
              xlabel="PC1 ($(round(var3[1]*100,digits=1))%)",
              ylabel="PC2 ($(round(var3[2]*100,digits=1))%)",
              title="Caso 3 – Con PCA", markersize=3, alpha=0.5)
savefig(plot(p3a, p3b, layout=(1,2), size=(900,380)), joinpath(OUT_DIR,"c3_clusters.png"))
println("  ✓ Caso 3 completado — var PCA: $(round.(var3.*100,digits=1))%")

# =============================================================================
# ══ CASO 4 – ESPACIO DE ESTADOS DQN (SUMO/TraCI) ════════════════════════════
# =============================================================================
println("\n" * "="^60)
println("  CASO 4: Discretización del Espacio DQN (SUMO/TraCI)")
println("="^60)

df4 = CSV.read(joinpath(DATA_DIR, "dataset_caso4_dqn.csv"), DataFrame)
feats4 = ["flujo_N","flujo_S","flujo_E","flujo_O","cola_N","cola_S","cola_E","cola_O"]
X4_raw = Matrix{Float64}(df4[:, feats4])
K4 = 50

X4, μ4, σ4 = estandarizar(X4_raw)

# Elbow hasta 60
ks4, wcss4_vals = metodo_codo(X4; kmax=60)
p_elbow4 = plot(ks4, wcss4_vals, lw=2, color=:purple,
                xlabel="k", ylabel="WCSS", title="Caso 4 – Codo (k hasta 60)",
                label="WCSS", vline=[K4], vlinecolor=:red, vlinestyle=:dash)
savefig(p_elbow4, joinpath(OUT_DIR,"c4_codo.png"))

println("  Ejecutando K-means++ con k=50 (puede tardar ~30s)...")
km4  = kmeans_pp(X4, K4; max_iter=500); labels4  = assignments(km4)
Xp4, var4, pca4_model = aplicar_pca(X4, 2)
km4p = kmeans_pp(Xp4, K4); labels4p = assignments(km4p)

m4_sin = Dict("Silhouette"       => silhouette_avg(X4, labels4),
              "Davies_Bouldin"    => davies_bouldin(X4, labels4, K4),
              "Calinski_Harabasz" => calinski_harabasz(X4, labels4, K4),
              "WCSS"              => wcss(km4))
m4_con = Dict("Silhouette"       => silhouette_avg(Xp4, labels4p),
              "Davies_Bouldin"    => davies_bouldin(Xp4, labels4p, K4),
              "Calinski_Harabasz" => calinski_harabasz(Xp4, labels4p, K4),
              "WCSS"              => wcss(km4p))
imprimir_metricas("Caso 4 – DQN (k=50)", K4, m4_sin, m4_con)

p4a = scatter(X4_raw[:,1], X4_raw[:,5], group=labels4,
              xlabel="Flujo Norte (veh/h)", ylabel="Cola Norte (veh)",
              title="Caso 4 – Sin PCA (Flujo N vs Cola N)",
              markersize=2, alpha=0.3, legend=false)
p4b = scatter(Xp4[:,1], Xp4[:,2], group=labels4p,
              xlabel="PC1 ($(round(var4[1]*100,digits=1))%)",
              ylabel="PC2 ($(round(var4[2]*100,digits=1))%)",
              title="Caso 4 – Con PCA (50 clusters)",
              markersize=2, alpha=0.3, legend=false)
savefig(plot(p4a, p4b, layout=(1,2), size=(900,380)), joinpath(OUT_DIR,"c4_clusters.png"))
println("  ✓ Caso 4 completado — var PCA: $(round.(var4.*100,digits=1))%")

# =============================================================================
# ══ FIGURA COMPARATIVA FINAL ═════════════════════════════════════════════════
# =============================================================================
println("\n" * "="^60)
println("  RESUMEN COMPARATIVO FINAL")
println("="^60)

metric_names = ["Silhouette","Davies_Bouldin","Calinski_Harabasz","WCSS"]
casos_names  = ["C1\nVehículos","C2\nPatrones","C3\nWebster","C4\nDQN"]
all_sin = [m1_sin, m2_sin, m3_sin, m4_sin]
all_con = [m1_con, m2_con, m3_con, m4_con]

plots_met = []
for mn in metric_names
    vs = [d[mn] for d in all_sin]
    vc = [d[mn] for d in all_con]
    p = groupedbar([vs vc], bar_position=:dodge,
                   xticks=(1:4, casos_names),
                   title=replace(mn,"_"=>" "), legend=:topright,
                   label=["Sin PCA" "Con PCA"],
                   color=[:steelblue :darkorange], alpha=0.8,
                   ylabel="Valor")
    push!(plots_met, p)
end
savefig(plot(plots_met..., layout=(2,2), size=(1000,700), suptitle="Métricas Sin PCA vs Con PCA"),
        joinpath(OUT_DIR,"comparacion_metricas.png"))

println("\n╔══════════════════════════════════════════════════════════╗")
println("║  TABLA RESUMEN DE MÉTRICAS FINALES                      ║")
println("╠══════════╦══════════╦══════════╦══════════╦═════════════╣")
println("║  Caso    ║  Modo    ║ Sil↑     ║ DB↓      ║ CH↑         ║")
println("╠══════════╬══════════╬══════════╬══════════╬═════════════╣")
for (i, (ms, mc)) in enumerate(zip(all_sin, all_con))
    println("║  Caso $i  ║ Sin PCA  ║ $(rpad(round(ms["Silhouette"],digits=4),8)) ║ $(rpad(round(ms["Davies_Bouldin"],digits=4),8)) ║ $(rpad(round(ms["Calinski_Harabasz"],digits=1),11)) ║")
    println("║          ║ Con PCA  ║ $(rpad(round(mc["Silhouette"],digits=4),8)) ║ $(rpad(round(mc["Davies_Bouldin"],digits=4),8)) ║ $(rpad(round(mc["Calinski_Harabasz"],digits=1),11)) ║")
    println("╠══════════╬══════════╬══════════╬══════════╬═════════════╣")
end
println("╚══════════╩══════════╩══════════╩══════════╩═════════════╝")
println("\n✓ Proyecto K-means completado. Resultados en: $OUT_DIR")
