# =====================================================
# PROYECTO: Detección de Anomalías en Redes
# Métricas de Centralidad en Grafos
# Visual Studio Code - Julia
# =====================================================

# Instalar dependencias (ejecutar solo una vez)
using Pkg
Pkg.add(["LightGraphs", "GraphPlot", "Plots", "DataFrames", 
         "CSV", "Random", "Statistics", "LinearAlgebra"])

using LightGraphs
using GraphPlot
using Plots
using DataFrames
using CSV
using Random
using Statistics
using LinearAlgebra

# Configuración
Random.seed!(42)

println("="^60)
println("PROYECTO: DETECCIÓN DE ANOMALÍAS EN REDES")
println("="^60)

# =====================================================
# 1. CARGAR DATASET DESDE ARCHIVO LOCAL
# =====================================================
println("\n📁 Paso 1: Cargar el dataset")
println("-"^40)

# Ruta del dataset (ACTUALIZADA CON TU RUTA)
dataset_path = "C:\\Users\\chino\\Documents\\maestria\\m5rc\\Deteccion de Anomalias\\dataset"
usar_dataset_real = false
archivos_subidos = String[]

# Función para buscar archivos de datos
function buscar_archivos_en_ruta(ruta)
    found_files = String[]
    if isdir(ruta)
        for (root, dirs, files) in walkdir(ruta)
            for file in files
                if endswith(file, ".log") || endswith(file, ".csv") || 
                   endswith(file, ".binetflow") || endswith(file, ".txt") ||
                   endswith(file, ".tar.gz") || endswith(file, ".zip")
                    push!(found_files, joinpath(root, file))
                end
            end
        end
    end
    return found_files
end

# Buscar archivos en la ruta especificada
if isdir(dataset_path)
    println("Buscando archivos en: $dataset_path")
    archivos_encontrados = buscar_archivos_en_ruta(dataset_path)
    if !isempty(archivos_encontrados)
        println("✅ Archivos encontrados: $(length(archivos_encontrados))")
        for archivo in archivos_encontrados
            println("   - $archivo")
        end
        usar_dataset_real = true
        archivos_subidos = archivos_encontrados
    else
        println("   ⚠️ No se encontraron archivos de datos en la ruta especificada.")
        println("   Formatos soportados: .log, .csv, .binetflow, .txt, .tar.gz, .zip")
    end
else
    println("   ⚠️ La ruta $dataset_path no existe.")
    println("   Verifica que la ruta sea correcta.")
    println("   Creando directorio 'dataset' como ejemplo...")
    mkpath(dataset_path)
    
    # Crear archivo de ejemplo
    println("\n📝 Creando archivo de ejemplo para demostración...")
    ejemplo_path = joinpath(dataset_path, "ejemplo_red.log")
    
    open(ejemplo_path, "w") do io
        println(io, "#separator \\x09")
        println(io, "#fields id.orig_h\tid.resp_h\tproto\tservice\tduration")
        println(io, "192.168.1.10\t192.168.1.20\ttcp\thttp\t0.5")
        println(io, "192.168.1.10\t192.168.1.21\ttcp\thttp\t0.3")
        println(io, "192.168.1.20\t192.168.1.30\ttcp\tssh\t1.2")
        println(io, "192.168.1.21\t192.168.1.31\ttcp\tssh\t0.8")
        println(io, "192.168.1.30\t10.0.0.1\ttcp\thttp\t2.1")
        println(io, "10.0.0.1\t192.168.1.10\ttcp\thttp\t1.5")
        println(io, "192.168.1.10\t8.8.8.8\tudp\tdns\t0.1")
        println(io, "192.168.1.20\t8.8.8.8\tudp\tdns\t0.1")
        println(io, "192.168.1.30\t8.8.4.4\tudp\tdns\t0.1")
        println(io, "8.8.8.8\t192.168.1.10\tudp\tdns\t0.1")
    end
    
    archivos_subidos = [ejemplo_path]
    usar_dataset_real = true
    println("✅ Archivo de ejemplo creado: $ejemplo_path")
end

if usar_dataset_real
    println("✅ Se procesarán $(length(archivos_subidos)) archivos.")
end

# =====================================================
# 2. FUNCIONES PARA PROCESAR DATASET
# =====================================================
println("\n📦 Paso 2: Procesando dataset...")

# Estructura para nodo con atributos
mutable struct NodoInfo
    tipo::String
    nombre::String
end

# Función para extraer archivos comprimidos
function extraer_archivo_comprimido(ruta_archivo)
    if endswith(ruta_archivo, ".zip")
        println("   Extrayendo archivo ZIP...")
        # Para archivos ZIP necesitaríamos ZipFile.jl
        return ruta_archivo
    elseif endswith(ruta_archivo, ".tar.gz")
        println("   Extrayendo archivo TAR.GZ...")
        # Para TAR.GZ necesitaríamos Tar.jl
        return ruta_archivo
    else
        return ruta_archivo
    end
end

# Función para construir grafo desde archivo
function construir_grafo_desde_archivo(ruta_archivo)
    g = SimpleDiGraph(0)
    nodos_dict = Dict{String, NodoInfo}()
    nodo_counter = 0
    
    println("   Procesando: $(basename(ruta_archivo))")
    
    try
        # Para archivos comprimidos, primero extraer
        archivo_procesar = extraer_archivo_comprimido(ruta_archivo)
        
        # Intentar leer como archivo de texto
        lineas = readlines(archivo_procesar)
        
        # Detectar formato Bro/Zeek
        sep = '\t'
        cols = String[]
        skip_rows = 0
        
        for (i, linea) in enumerate(lineas)
            if startswith(linea, "#separator")
                if occursin("\\x09", linea)
                    sep = '\t'
                elseif occursin(",", linea)
                    sep = ','
                end
            elseif startswith(linea, "#fields")
                campos = split(linea, sep)
                if !isempty(campos) && campos[1] == "#fields"
                    cols = campos[2:end]
                    skip_rows = i
                    break
                end
            end
        end
        
        # Procesar líneas de datos
        if !isempty(cols) && "id.orig_h" in cols && "id.resp_h" in cols
            idx_origen = findfirst(x -> x == "id.orig_h", cols)
            idx_destino = findfirst(x -> x == "id.resp_h", cols)
            
            lineas_procesar = min(length(lineas), skip_rows + 5000)  # Limitar a 5000 líneas
            conexiones_procesadas = 0
            
            for linea in lineas[skip_rows+1:lineas_procesar]
                if !startswith(linea, "#") && !isempty(strip(linea))
                    campos = split(linea, sep)
                    if length(campos) >= max(idx_origen, idx_destino)
                        src = strip(campos[idx_origen])
                        dst = strip(campos[idx_destino])
                        
                        # Filtrar valores no válidos
                        if src != "-" && dst != "-" && src != "" && dst != "" && 
                           src != "nan" && dst != "nan" && src != "0.0.0.0"
                            
                            # Agregar nodos si no existen
                            if !haskey(nodos_dict, src)
                                nodo_counter += 1
                                add_vertex!(g)
                                nodos_dict[src] = NodoInfo("host", src)
                            end
                            if !haskey(nodos_dict, dst)
                                nodo_counter += 1
                                add_vertex!(g)
                                nodos_dict[dst] = NodoInfo("host", dst)
                            end
                            
                            # Agregar arista
                            src_id = findfirst(v -> nodos_dict[v].nombre == src, collect(keys(nodos_dict)))
                            dst_id = findfirst(v -> nodos_dict[v].nombre == dst, collect(keys(nodos_dict)))
                            if src_id !== nothing && dst_id !== nothing
                                if !has_edge(g, src_id, dst_id)
                                    add_edge!(g, src_id, dst_id)
                                    conexiones_procesadas += 1
                                end
                            end
                        end
                    end
                end
            end
            
            if nv(g) > 0
                println("      ✅ Construido: $(nv(g)) nodos, $(ne(g)) aristas")
            end
        else
            # Intentar formato CSV simple
            println("      Intentando formato CSV...")
            # Implementación básica para CSV
            for linea in lineas[1:min(1000, end)]
                if !startswith(linea, "#") && !isempty(strip(linea))
                    campos = split(linea, [',', '\t', ' '])
                    if length(campos) >= 2
                        src = strip(campos[1])
                        dst = strip(campos[2])
                        
                        # Verificar si parecen direcciones IP
                        if occursin(r"\d+\.\d+\.\d+\.\d+", src) && occursin(r"\d+\.\d+\.\d+\.\d+", dst)
                            if !haskey(nodos_dict, src)
                                nodo_counter += 1
                                add_vertex!(g)
                                nodos_dict[src] = NodoInfo("host", src)
                            end
                            if !haskey(nodos_dict, dst)
                                nodo_counter += 1
                                add_vertex!(g)
                                nodos_dict[dst] = NodoInfo("host", dst)
                            end
                            
                            src_id = findfirst(v -> nodos_dict[v].nombre == src, collect(keys(nodos_dict)))
                            dst_id = findfirst(v -> nodos_dict[v].nombre == dst, collect(keys(nodos_dict)))
                            if src_id !== nothing && dst_id !== nothing
                                add_edge!(g, src_id, dst_id)
                            end
                        end
                    end
                end
            end
        end
    catch e
        println("      ⚠️ Error procesando archivo: $e")
    end
    
    return g, nodos_dict
end

global G
global nodos_dict
global nodo_counter
global total_grafos

# Procesar múltiples archivos
if usar_dataset_real
    G = SimpleDiGraph(0)
    nodos_dict = Dict{String, NodoInfo}()
    global nodo_counter = 0
    global total_grafos = 0
    
    println("\n   Procesando múltiples archivos...")
    
    for archivo in archivos_subidos
        println("\n   📄 Archivo: $(basename(archivo))")
        g_temp, nodos_temp = construir_grafo_desde_archivo(archivo)
        
        if nv(g_temp) > 0
            global total_grafos += 1
            println("      ✅ Grafo construido exitosamente")
            
            # Combinar nodos
            for (nombre, info) in nodos_temp
                if !haskey(nodos_dict, nombre)
                    global nodo_counter += 1
                    nodos_dict[nombre] = info
                    add_vertex!(G)
                end
            end
            
            # Combinar aristas
            for e in edges(g_temp)
                # Obtener nombres de los nodos
                nodos_temp_list = collect(keys(nodos_temp))
                if length(nodos_temp_list) >= src(e) && length(nodos_temp_list) >= dst(e)
                    src_nombre = nodos_temp[nodos_temp_list[src(e)]].nombre
                    dst_nombre = nodos_temp[nodos_temp_list[dst(e)]].nombre
                    
                    src_id = findfirst(v -> nodos_dict[v].nombre == src_nombre, collect(keys(nodos_dict)))
                    dst_id = findfirst(v -> nodos_dict[v].nombre == dst_nombre, collect(keys(nodos_dict)))
                    
                    if src_id !== nothing && dst_id !== nothing
                        if !has_edge(G, src_id, dst_id)
                            add_edge!(G, src_id, dst_id)
                        end
                    end
                end
            end
        else
            println("      ⚠️ No se pudo construir grafo desde este archivo")
        end
    end
    
    if nv(G) > 0
        println("\n   ✅ Grafo final construido:")
        println("      • Nodos: $(nv(G))")
        println("      • Aristas: $(ne(G))")
        println("      • Archivos procesados exitosamente: $total_grafos de $(length(archivos_subidos))")
    else
        println("\n   ⚠️ No se pudo construir ningún grafo. Usando grafo de ejemplo.")
        usar_dataset_real = false
    end
end

# =====================================================
# 3. CONSTRUIR GRAFO DE EJEMPLO (si no hay datos reales)
# =====================================================
function construir_grafo_ejemplo()
    g = SimpleDiGraph(20)
    
    nodos_dict = Dict{Int, NodoInfo}(
        1 => NodoInfo("firewall", "FW-Perimetral"),
        2 => NodoInfo("router", "Router-Core"),
        3 => NodoInfo("router", "Router-DMZ"),
        4 => NodoInfo("server", "Web-Server"),
        5 => NodoInfo("server", "DB-Server"),
        6 => NodoInfo("server", "Mail-Server"),
        7 => NodoInfo("router", "Router-LAN-A"),
        8 => NodoInfo("router", "Router-LAN-B"),
        9 => NodoInfo("host", "PC-Admin"),
        10 => NodoInfo("host", "PC-User1"),
        11 => NodoInfo("host", "PC-User2"),
        12 => NodoInfo("host", "PC-User3"),
        13 => NodoInfo("host", "PC-User4"),
        14 => NodoInfo("host", "PC-User5"),
        15 => NodoInfo("host", "Impresora"),
        16 => NodoInfo("host", "IoT-Device1"),
        17 => NodoInfo("host", "IoT-Device2"),
        18 => NodoInfo("server", "SIEM-Server"),
        19 => NodoInfo("host", "PC-User6"),
        20 => NodoInfo("host", "PC-User7")
    )
    
    aristas = [
        (2, 3), (2, 7), (2, 8), (2, 19),
        (3, 4), (3, 6), (7, 5), (7, 9),
        (7, 10), (7, 11), (7, 15), (8, 12),
        (8, 13), (8, 14), (8, 16), (8, 17),
        (8, 20), (9, 5), (4, 6), (19, 4), (19, 6)
    ]
    
    for (u, v) in aristas
        add_edge!(g, u, v)
    end
    
    return g, nodos_dict
end

if !usar_dataset_real || !isdefined(@__MODULE__, :G) || nv(G) == 0
    println("\n🔧 Usando grafo de ejemplo (red corporativa)")
    G, nodos_dict_num = construir_grafo_ejemplo()
    # Convertir a Dict{String, NodoInfo} para consistencia
    nodos_dict = Dict{String, NodoInfo}()
    for (id, info) in nodos_dict_num
        nodos_dict[string(id)] = info
    end
else
    # Convertir nodos_dict a formato con índices numéricos para visualización
    nodos_dict_num = Dict{Int, NodoInfo}()
    for (i, (nombre, info)) in enumerate(collect(nodos_dict))
        nodos_dict_num[i] = info
    end
end

println("\n📊 Resumen del grafo:")
println("   Nodos: $(nv(G))")
println("   Aristas: $(ne(G))")
if nv(G) > 1
    println("   Densidad: $(round(ne(G)/(nv(G)*(nv(G)-1)), digits=6))")
end

# =====================================================
# 4. MÉTRICAS DE CENTRALIDAD
# =====================================================
println("\n"*"="^60)
println("PARTE 1: MÉTRICAS DE CENTRALIDAD")
println("="^60)

# Calcular métricas
function degree_centrality(g)
    n = nv(g)
    centrality = zeros(n)
    for i in 1:n
        centrality[i] = degree(g, i) / (n - 1)
    end
    return centrality
end

function betweenness_centrality(g)
    n = nv(g)
    betweenness = zeros(n)
    
    for s in 1:n
        # BFS desde s
        dist = fill(-1, n)
        dist[s] = 0
        queue = [s]
        
        while !isempty(queue)
            v = popfirst!(queue)
            for w in outneighbors(g, v)
                if dist[w] == -1
                    dist[w] = dist[v] + 1
                    push!(queue, w)
                end
            end
        end
        
        # Contar caminos más cortos
        for v in 1:n
            if v != s && dist[v] > 0
                betweenness[v] += 1.0 / dist[v]
            end
        end
    end
    
    # Normalizar
    if n > 2
        betweenness ./= (n-1)*(n-2)
    end
    return betweenness
end

function pagerank(g; alpha=0.85, max_iter=100, tol=1e-6)
    n = nv(g)
    pr = ones(n) / n
    
    for _ in 1:max_iter
        pr_new = zeros(n)
        for i in 1:n
            for j in inneighbors(g, i)
                if outdegree(g, j) > 0
                    pr_new[i] += pr[j] / outdegree(g, j)
                end
            end
        end
        pr_new = alpha * pr_new .+ (1 - alpha) / n
        pr_new ./= sum(pr_new)
        
        if norm(pr_new - pr) < tol
            break
        end
        pr = pr_new
    end
    
    return pr
end

function closeness_centrality(g)
    n = nv(g)
    closeness = zeros(n)
    for i in 1:n
        dist = fill(-1, n)
        dist[i] = 0
        queue = [i]
        while !isempty(queue)
            v = popfirst!(queue)
            for w in outneighbors(g, v)
                if dist[w] == -1
                    dist[w] = dist[v] + 1
                    push!(queue, w)
                end
            end
        end
        for j in 1:n
            if j != i && dist[j] > 0
                closeness[i] += 1.0 / dist[j]
            end
        end
        closeness[i] /= (n - 1)
    end
    return closeness
end

println("Calculando centralidades...")
degree_c = degree_centrality(G)
betweenness_c = betweenness_centrality(G)
pagerank_c = pagerank(G)
closeness_c = closeness_centrality(G)

println("\n" * " "^4 * "ID" * " "^6 * "Tipo" * " "^12 * "Nombre" * " "^20 * "Degree" * " "^8 * "Between" * " "^8 * "PageRank" * " "^4 * "Closeness")
println("-"^100)

# Ordenar por betweenness
order = sortperm(betweenness_c, rev=true)
for i in order[1:min(15, length(order))]
    if i <= length(nodos_dict_num)
        nombre = nodos_dict_num[i].nombre
        tipo = nodos_dict_num[i].tipo
    else
        nombre = "Nodo-$i"
        tipo = "host"
    end

    println(
        rpad(string(i), 6) *
        rpad(tipo, 12) *
        rpad(length(nombre) > 25 ? nombre[1:22]*"..." : nombre, 25) *
        rpad(round(degree_c[i], digits=4), 12) *
        rpad(round(betweenness_c[i], digits=4), 12) *
        rpad(round(pagerank_c[i], digits=4), 12) *
        rpad(round(closeness_c[i], digits=4), 10)
    )
end

# =====================================================
# 5. DETECCIÓN DE ANOMALÍAS (Z-SCORE)
# =====================================================
println("\n"*"="^60)
println("PARTE 2: DETECCIÓN DE ANOMALÍAS")
println("="^60)

# Score compuesto: 45% Betweenness + 27% Degree + 18% PageRank + 10% Closeness
scores = betweenness_c * 0.45 + degree_c * 0.27 + pagerank_c * 0.18 + closeness_c * 0.1
media = mean(scores)
std_dev = std(scores)

# Umbrales adaptativos por nivel de severidad
umbral_z          = 2.0   # umbral principal (compatible con el resto del código)
umbral_critico    = 2.5   # alerta inmediata
umbral_advertencia = 1.8  # vigilancia / logging

println("\n📈 Score compuesto: μ = $(round(media, digits=4)), σ = $(round(std_dev, digits=4))")
println("🔔 Umbrales adaptativos:")
println("   ⚠️  Advertencia : z > $umbral_advertencia → score > $(round(media + umbral_advertencia * std_dev, digits=4))")
println("   🔴 Crítico      : z > $umbral_critico    → score > $(round(media + umbral_critico    * std_dev, digits=4))")
println()

anomalos = []
for i in 1:nv(G)
    z = (scores[i] - media) / (std_dev + 1e-10)
    if i <= length(nodos_dict_num)
        nombre = nodos_dict_num[i].nombre
        tipo   = nodos_dict_num[i].tipo
    else
        nombre = "Nodo-$i"
        tipo   = "host"
    end

    if z > umbral_critico
        push!(anomalos, (i, z))
        println("   🔴 [CRÍTICO]     ID=$i | $nombre | $tipo | z=$(round(z, digits=2)) | score=$(round(scores[i], digits=4))")
    elseif z > umbral_advertencia
        push!(anomalos, (i, z))
        println("   ⚠️  [ADVERTENCIA] ID=$i | $nombre | $tipo | z=$(round(z, digits=2)) | score=$(round(scores[i], digits=4))")
    end
end

println("\n✅ Total nodos anómalos: $(length(anomalos))")
println("   • Críticos    (z > $umbral_critico)    : $(count(a -> a[2] > umbral_critico,    anomalos))")
println("   • Advertencia (z > $umbral_advertencia): $(count(a -> umbral_advertencia < a[2] <= umbral_critico, anomalos))")

# =====================================================
# 6. SIMULACIÓN SIR
# =====================================================
println("\n"*"="^60)
println("PARTE 3: SIMULACIÓN SIR")
println("="^60)

function simular_sir(g, nodo_inicial; beta=0.3, gamma=0.1, pasos=30)
    n = nv(g)
    estado = fill('S', n)
    estado[nodo_inicial] = 'I'
    
    hist_S = Int[]
    hist_I = Int[]
    hist_R = Int[]
    
    for paso in 1:pasos
        nuevo_estado = copy(estado)
        nuevos_infectados = 0
        
        for nodo in 1:n
            if estado[nodo] == 'I'
                # Infectar vecinos
                for vecino in outneighbors(g, nodo)
                    if estado[vecino] == 'S' && rand() < beta
                        nuevo_estado[vecino] = 'I'
                        nuevos_infectados += 1
                    end
                end
                # Recuperación
                if rand() < gamma
                    nuevo_estado[nodo] = 'R'
                end
            end
        end
        
        estado = nuevo_estado
        push!(hist_S, count(x -> x == 'S', estado))
        push!(hist_I, count(x -> x == 'I', estado))
        push!(hist_R, count(x -> x == 'R', estado))
        
        # Mostrar progreso
        if paso % 5 == 0 || paso == 1
            println("   Paso $paso: S=$(hist_S[end]), I=$(hist_I[end]), R=$(hist_R[end])")
        end
        
        # Terminar si no hay infectados
        if hist_I[end] == 0 && paso > 1
            println("   ✅ Propagación detenida en paso $paso")
            break
        end
    end
    
    return hist_S, hist_I, hist_R
end

# -------------------------------------------------------
# Simulación comparativa: Router-Core vs IoT-Device1
# -------------------------------------------------------
nodo_core = 2   # Router-Core
nodo_iot  = 16  # IoT-Device1

nombre_core = nodos_dict_num[nodo_core].nombre
nombre_iot  = nodos_dict_num[nodo_iot].nombre
n_nodos     = nv(G)
gamma_fijo  = 0.1
# β < 0.1  →  R₀ < 1  →  extinción
# β = 0.1  →  R₀ = 1  →  umbral epidémico
# β > 0.1  →  R₀ > 1  →  epidemia
betas   = [0.02, 0.05, 0.09, 0.10, 0.11, 0.20, 0.30]
colores = [:purple, :blue, :teal, :black, :orange, :orangered, :red]

println("   📊 γ = $gamma_fijo (fijo) | β ∈ $(betas)")
println("   📈 R₀ = β/γ  |  umbral crítico: β* = γ = $(gamma_fijo)\n")

# -------------------------------------------------------
# Barrido de β — desde Router-Core
# -------------------------------------------------------
println("="^60)
println("BARRIDO DE β — Origen: $nombre_core")
println("="^60)

resultados_beta = []   # (beta, S, I, R)

for beta in betas
    Random.seed!(42)
    S_b, I_b, R_b = simular_sir(G, nodo_core; beta=beta, gamma=gamma_fijo)
    push!(resultados_beta, (beta, S_b, I_b, R_b))
end

# Tabla resumen
println("\n   $(rpad("β", 6)) $(rpad("R₀", 6)) $(rpad("|R| final", 12)) $(rpad("|S| final", 12)) $(rpad("Tasa |R|/n", 12)) Pico I  Paso pico")
println("   " * "-"^70)
for (beta, S_b, I_b, R_b) in resultados_beta
    r0      = round(beta / gamma_fijo, digits=1)
    tasa    = round(R_b[end] / n_nodos * 100, digits=1)
    pico_i  = maximum(I_b)
    paso_p  = argmax(I_b)
    println("   $(rpad(string(beta), 6)) $(rpad(string(r0), 6)) $(rpad(string(R_b[end]), 12)) $(rpad(string(S_b[end]), 12)) $(rpad(string(tasa)*"%", 12)) $(rpad(string(pico_i), 8)) $paso_p")
end

# Gráfico 1 — Infectados activos por β
len_max = maximum(length(r[3]) for r in resultados_beta)
p_inf = plot(title="SIR desde $nombre_core — Infectados activos por β",
             xlabel="Paso de tiempo", ylabel="Nodos infectados",
             legend=:topright)
for (idx, (beta, S_b, I_b, R_b)) in enumerate(resultados_beta)
    I_pad = vcat(I_b, fill(0, len_max - length(I_b)))
    r0 = round(beta / gamma_fijo, digits=1)
    plot!(p_inf, 1:len_max, I_pad,
          label="β=$(beta)  R₀=$(r0)",
          color=colores[idx], linewidth=2)
end

# Gráfico 2 — Tasa de ataque acumulada por β
p_tasa = plot(title="SIR desde $nombre_core — Tasa de ataque acumulada",
              xlabel="Paso de tiempo", ylabel="|R|/n  (%)",
              legend=:bottomright)
for (idx, (beta, S_b, I_b, R_b)) in enumerate(resultados_beta)
    R_pad = vcat(R_b, fill(R_b[end], len_max - length(R_b)))
    r0 = round(beta / gamma_fijo, digits=1)
    plot!(p_tasa, 1:len_max, R_pad ./ n_nodos .* 100,
          label="β=$(beta)  R₀=$(r0)",
          color=colores[idx], linewidth=2)
end

# Gráfico 3 — Tasa final |R|/n vs β (curva de umbral epidémico)
tasas_finales = [r[4][end] / n_nodos * 100 for r in resultados_beta]
p_umbral = bar(betas, tasas_finales,
               label="|R|/n final", color=colores,
               xlabel="β (tasa de infección)",
               ylabel="|R|/n  (%)",
               title="Tasa de ataque final vs β  (γ=$(gamma_fijo))",
               legend=false)
hline!(p_umbral, [50], linestyle=:dash, color=:black, label="50% red comprometida")
annotate!(p_umbral, [(b, t + 2, text("$(round(t,digits=1))%", 8))
                     for (b, t) in zip(betas, tasas_finales)])

plot(p_inf, p_tasa, p_umbral, layout=(3,1), size=(750, 900))
savefig("sir_barrido_beta.png")
println("\n📊 Gráfico de barrido guardado como 'sir_barrido_beta.png'")

# -------------------------------------------------------
# Comparativa original Router-Core vs IoT-Device1 (β=0.3)
# -------------------------------------------------------
println("\n" * "="^60)
println("COMPARACIÓN Router-Core vs IoT-Device1  (β=0.3)")
println("="^60)

Random.seed!(42); S1, I1, R1 = simular_sir(G, nodo_core; beta=0.3, gamma=gamma_fijo)
Random.seed!(42); S2, I2, R2 = simular_sir(G, nodo_iot;  beta=0.3, gamma=gamma_fijo)

tasa_ataque_core = round(R1[end] / n_nodos * 100, digits=1)
tasa_ataque_iot  = round(R2[end] / n_nodos * 100, digits=1)

println("\n   $(rpad("Métrica", 32)) $(rpad(nombre_core, 18)) $(nombre_iot)")
println("   " * "-"^70)
println("   $(rpad("Pico máx. infectados",     32)) $(rpad(string(maximum(I1)), 18)) $(maximum(I2))")
println("   $(rpad("Paso del pico",             32)) $(rpad(string(argmax(I1)), 18)) $(argmax(I2))")
println("   $(rpad("Recuperados finales |R|",   32)) $(rpad(string(R1[end]),    18)) $(R2[end])")
println("   $(rpad("Susceptibles finales |S|",  32)) $(rpad(string(S1[end]),    18)) $(S2[end])")
println("   $(rpad("Tasa de ataque |R|/n",      32)) $(rpad(string(tasa_ataque_core)*"%", 18)) $(tasa_ataque_iot)%")
println("   $(rpad("Pasos hasta extinción",     32)) $(rpad(string(length(I1)), 18)) $(length(I2))")

# Variable nodo_inicial para compatibilidad con el resto del código
nodo_inicial  = nodo_core
nombre_inicial = nombre_core

# Simulación individual Router-Core (para compatibilidad con resto del código)
S_hist, I_hist, R_hist = S1, I1, R1

# =====================================================
# 7. RESILIENCIA - NODOS CRÍTICOS
# =====================================================
println("\n"*"="^60)
println("PARTE 4: RESILIENCIA - NODOS CRÍTICOS")
println("="^60)

# Función para encontrar nodos de articulación (en versión no dirigida)
function articulation_points(g)
    n = nv(g)
    visited = fill(false, n)
    disc = fill(0, n)
    low = fill(0, n)
    parent = fill(-1, n)
    ap = fill(false, n)
    time = Ref(0)
    
    function dfs(u)
        time[] += 1
        disc[u] = time[]
        low[u] = time[]
        visited[u] = true
        children = 0
        
        for v in neighbors(SimpleGraph(g), u)
            if !visited[v]
                parent[v] = u
                children += 1
                dfs(v)
                low[u] = min(low[u], low[v])
                
                if parent[u] == -1 && children > 1
                    ap[u] = true
                elseif parent[u] != -1 && low[v] >= disc[u]
                    ap[u] = true
                end
            elseif v != parent[u]
                low[u] = min(low[u], disc[v])
            end
        end
    end
    
    for i in 1:n
        if !visited[i]
            dfs(i)
        end
    end
    
    return findall(ap)
end

articulation_pts = articulation_points(G)
println("\n🔗 Nodos de articulación encontrados: $(length(articulation_pts))")

if !isempty(articulation_pts)
    println("   Lista de nodos de articulación (críticos para la conectividad):")
    for (idx, pt) in enumerate(articulation_pts[1:min(10, end)])
        if pt <= length(nodos_dict_num)
            nombre = nodos_dict_num[pt].nombre
            grado_degree = degree(G, pt)
            between_val = betweenness_c[pt]
            println("   $idx. $nombre (ID:$pt) | Grado=$grado_degree | Betweenness=$(round(between_val, digits=4))")
        else
            println("   $idx. Nodo-$pt (ID:$pt)")
        end
    end
else
    println("   ✅ No se encontraron nodos de articulación - el grafo es robusto")
end

# Análisis de impacto de eliminación
if nv(G) > 2 && !isempty(betweenness_c)
    nodo_critico = argmax(betweenness_c)
    nombre_critico = nodo_critico <= length(nodos_dict_num) ? nodos_dict_num[nodo_critico].nombre : "Nodo-$nodo_critico"
    
    println("\n💥 Análisis de impacto - Eliminación del nodo crítico:")
    println("   Nodo crítico: $nombre_critico (ID: $nodo_critico)")
    println("   Betweenness: $(round(betweenness_c[nodo_critico], digits=4))")
    println("   Degree: $(degree(G, nodo_critico))")
    
    # Crear grafo sin el nodo crítico
    nodos_restantes = [i for i in 1:nv(G) if i != nodo_critico]
    G_test = SimpleDiGraph(length(nodos_restantes))
    
    # Mapeo de índices
    idx_map = Dict{Int, Int}()
    for (new_idx, old_idx) in enumerate(nodos_restantes)
        idx_map[old_idx] = new_idx
    end
    
    # Copiar aristas
    for e in edges(G)
        if src(e) != nodo_critico && dst(e) != nodo_critico
            add_edge!(G_test, idx_map[src(e)], idx_map[dst(e)])
        end
    end
    
    # Analizar conectividad
    componentes = length(connected_components(SimpleGraph(G_test)))
    if componentes > 1
        println("   → ⚠️ La red se divide en $componentes componentes después de eliminar el nodo")
        println("   → Este nodo es CRÍTICO para la conectividad de la red")
    else
        println("   → ✅ La red permanece conectada después de eliminar el nodo")
    end
end

# =====================================================
# 8. VISUALIZACIÓN DEL GRAFO
# =====================================================
if nv(G) <= 100  # Limitar visualización a grafos manejables
    println("\n🎨 Generando visualización del grafo...")
    
    # Asignar colores por tipo
    node_colors = []
    for i in 1:nv(G)
        if i <= length(nodos_dict_num)
            tipo = nodos_dict_num[i].tipo
            if tipo == "router"
                push!(node_colors, "red")
            elseif tipo == "firewall"
                push!(node_colors, "orange")
            elseif tipo == "server"
                push!(node_colors, "blue")
            else
                push!(node_colors, "green")
            end
        else
            # Para nodos IP, usar verde claro
            push!(node_colors, "lightgreen")
        end
    end
    
    # Crear etiquetas (truncar si son muy largas)
    labels = String[]
    for i in 1:nv(G)
        if i <= length(nodos_dict_num)
            nombre = nodos_dict_num[i].nombre
            if length(nombre) > 15
                nombre = nombre[1:12] * "..."
            end
            push!(labels, nombre)
        else
            push!(labels, "N$i")
        end
    end
    
    # Resaltar nodos anómalos
    node_shape = [:circle for _ in 1:nv(G)]
    node_size = [0.02 for _ in 1:nv(G)]
    for (anomalo, _) in anomalos
        node_shape[anomalo] = :star5
        node_size[anomalo] = 0.03
    end
    
    # Visualizar
    try
        gplot(G, nodelabel=labels, nodefillc=node_colors, 
              layout=spring_layout, nodesize=node_size, edgelinewidth=0.5,
              nodeangle=node_shape, edgestrokec="gray")
        savefig("grafo_red.png")
        println("📊 Visualización guardada como 'grafo_red.png'")
        println("   • Círculos verdes: Hosts normales")
        println("   • Círculos azules: Servidores")
        println("   • Círculos rojos: Routers")
        println("   • Círculos naranjas: Firewalls")
        println("   • Estrellas: Nodos anómalos detectados")
    catch e
        println("   ⚠️ Error en visualización: $e")
        println("   Generando visualización simplificada...")
        gplot(G, nodelabel=labels, nodefillc=node_colors, layout=spring_layout)
        savefig("grafo_red_simple.png")
    end
else
    println("\n⚠️ Grafo grande ($(nv(G)) nodos), omitiendo visualización completa")
    println("   Para ver el grafo, considera filtrar solo los nodos más importantes")
end

# =====================================================
# 9. RESUMEN FINAL Y EXPORTACIÓN
# =====================================================
println("\n"*"="^60)
println("RESUMEN FINAL DEL ANÁLISIS")
println("="^60)

println("""
📊 ESTADÍSTICAS DEL GRAFO:
   • Nodos totales: $(nv(G))
   • Aristas totales: $(ne(G))
   • Densidad: $(nv(G) > 1 ? round(ne(G)/(nv(G)*(nv(G)-1)), digits=6) : 0)
   • Componentes conectados: $(length(connected_components(SimpleGraph(G))))

🔍 MÉTRICAS DE CENTRALIDAD (Top 5):
""")

# Mostrar top 5 por diferentes métricas
for (metrica, nombre_metrica, valores) in [
    (degree_c,     "Degree",     "Importancia por conexiones"),
    (betweenness_c,"Betweenness","Control de flujo"),
    (pagerank_c,   "PageRank",   "Influencia global"),
    (closeness_c,  "Closeness",  "Alcance saliente")
]
    top5 = sortperm(metrica, rev=true)[1:min(5, length(metrica))]
    println("\n   📈 Top 5 por $nombre_metrica ($(nombre_metrica)):")
    for (rank, idx) in enumerate(top5)
        if idx <= length(nodos_dict_num)
            nombre = nodos_dict_num[idx].nombre
        else
            nombre = "Nodo-$idx"
        end
        println("      $rank. $nombre - $(round(metrica[idx], digits=4))")
    end
end

println("\n🛡️ ANÁLISIS DE SEGURIDAD:")
println("   • Nodos anómalos detectados: $(length(anomalos))")
if !isempty(anomalos)
    println("   • Nodos anómalos (top 5 por z-score):")
    for (rank, (idx, z)) in enumerate(anomalos[1:min(5, end)])
        if idx <= length(nodos_dict_num)
            nombre = nodos_dict_num[idx].nombre
        else
            nombre = "Nodo-$idx"
        end
        println("      $rank. $nombre (z=$(round(z, digits=2)))")
    end
end

println("   • Nodos de articulación encontrados: $(length(articulation_pts))")
println("   • Punto crítico (mayor betweenness): $(nodo_critico <= length(nodos_dict_num) ? nodos_dict_num[nodo_critico].nombre : "Nodo-$nodo_critico")")

# Exportar resultados a CSV
println("\n💾 Exportando resultados...")

df_resultados = DataFrame(
    ID = 1:nv(G),
    Nombre = [i <= length(nodos_dict_num) ? nodos_dict_num[i].nombre : "Nodo-$i" for i in 1:nv(G)],
    Tipo = [i <= length(nodos_dict_num) ? nodos_dict_num[i].tipo : "host" for i in 1:nv(G)],
    Degree = round.(degree_c, digits=6),
    Betweenness = round.(betweenness_c, digits=6),
    PageRank = round.(pagerank_c, digits=6),
    Closeness = round.(closeness_c, digits=6),
    Score_Anomalia = round.(scores, digits=6),
    Z_Score = [(scores[i] - media) / (std_dev + 1e-10) for i in 1:nv(G)],
    Es_Anomalo = [i in [a[1] for a in anomalos] ? "Sí" : "No" for i in 1:nv(G)]
)

CSV.write("resultados_centralidad.csv", df_resultados)
println("✅ Resultados exportados a 'resultados_centralidad.csv'")

# Crear histograma de scores
if length(scores) > 1
    histogram(scores, bins=min(30, length(unique(scores))), 
              label="Frecuencia", 
              xlabel="Score de Anomalía Compuesto", 
              ylabel="Frecuencia de Nodos",
              title="Distribución de Scores de Anomalía",
              color=:blue, alpha=0.7)
    vline!([media], label="Media", color=:green, linestyle=:dash, linewidth=2)
    vline!([media + umbral_z * std_dev], label="Umbral de Anomalía (z=$umbral_z)", color=:red, linestyle=:dash, linewidth=2)
    savefig("histograma_scores.png")
    println("📊 Histograma guardado como 'histograma_scores.png'")
end

println("\n"*"="^60)
println("✅ PROYECTO COMPLETADO EXITOSAMENTE")
println("="^60)

println("\n📁 ARCHIVOS GENERADOS:")
println("   1. resultados_centralidad.csv - Tabla completa de resultados")
println("   2. sir_simulation.png - Gráfico de propagación SIR")
println("   3. histograma_scores.png - Distribución de anomalías")
if nv(G) <= 100
    println("   4. grafo_red.png - Visualización del grafo de red")
end

println("\n📝 RECOMENDACIONES PARA EL ANÁLISIS:")
println("   • Revisa los nodos anómalos detectados - pueden indicar actividad sospechosa")
println("   • Los nodos de articulación son críticos para la resiliencia de la red")
println("   • La simulación SIR muestra cómo se propagaría un malware")

# =====================================================
# 10. COEFICIENTES DE CLUSTERING
# =====================================================
println("\n" * "="^60)
println("PARTE 5: COEFICIENTE DE CLUSTERING")
println("="^60)

G_und = SimpleGraph(G)  # Convertir a no dirigido

function clustering_local(g)
    n = nv(g)
    cc = zeros(n)
    for i in 1:n
        vecinos = collect(neighbors(g, i))
        k = length(vecinos)
        k < 2 && continue
        triangulos = 0
        for a in 1:k-1, b in a+1:k
            has_edge(g, vecinos[a], vecinos[b]) && (triangulos += 1)
        end
        cc[i] = 2 * triangulos / (k * (k - 1))
    end
    return cc
end

function clustering_global(g)
    triangulos, triples = 0, 0
    for i in 1:nv(g)
        vecinos = collect(neighbors(g, i))
        k = length(vecinos)
        k < 2 && continue
        triples += k * (k - 1) ÷ 2
        for a in 1:k-1, b in a+1:k
            has_edge(g, vecinos[a], vecinos[b]) && (triangulos += 1)
        end
    end
    triangulos == 0 && return 0.0
    return 3 * triangulos / triples
end

function encontrar_triangulos(g)
    triangulos = []
    for i in 1:nv(g)
        vecinos = collect(neighbors(g, i))
        for a in 1:length(vecinos)-1, b in a+1:length(vecinos)
            u, v = vecinos[a], vecinos[b]
            if has_edge(g, u, v) && i < u && u < v
                push!(triangulos, (i, u, v))
            end
        end
    end
    return triangulos
end

cc_local  = clustering_local(G_und)
cc_global = clustering_global(G_und)
triangulos = encontrar_triangulos(G_und)

println("\n📐 Coeficiente de Clustering Global: $(round(cc_global, digits=4))")
println("   (Red con C_G bajo → estructura jerárquica, no comunitaria)\n")

println("📊 Coeficientes Locales:")
for i in sortperm(cc_local, rev=true)
    cc_local[i] == 0.0 && continue
    nombre = i <= length(nodos_dict_num) ? nodos_dict_num[i].nombre : "Nodo-$i"
    println("   $(rpad(nombre,20)) C_local = $(round(cc_local[i], digits=3))")
end

println("\n🔺 Triángulos (cliques de orden 3) detectados: $(length(triangulos))")
for (a, b, c) in triangulos
    na = a <= length(nodos_dict_num) ? nodos_dict_num[a].nombre : "N$a"
    nb = b <= length(nodos_dict_num) ? nodos_dict_num[b].nombre : "N$b"
    nc = c <= length(nodos_dict_num) ? nodos_dict_num[c].nombre : "N$c"
    println("   {$na, $nb, $nc}")
end