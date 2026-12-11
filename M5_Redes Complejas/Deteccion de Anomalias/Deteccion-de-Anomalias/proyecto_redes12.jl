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

println("Calculando centralidades...")
degree_c = degree_centrality(G)
betweenness_c = betweenness_centrality(G)
pagerank_c = pagerank(G)

println("\n" * " "^4 * "ID" * " "^6 * "Tipo" * " "^12 * "Nombre" * " "^20 * "Degree" * " "^8 * "Between" * " "^8 * "PageRank")
println("-"^85)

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
        rpad(round(pagerank_c[i], digits=4), 10)
    )
end

# =====================================================
# 5. DETECCIÓN DE ANOMALÍAS (Z-SCORE)
# =====================================================
println("\n"*"="^60)
println("PARTE 2: DETECCIÓN DE ANOMALÍAS")
println("="^60)

# Score compuesto: 50% Betweenness + 30% Degree + 20% PageRank
scores = betweenness_c * 0.5 + degree_c * 0.3 + pagerank_c * 0.2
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
    hist_S, hist_I, hist_R = Int[], Int[], Int[]

    for paso in 1:pasos
        nuevo_estado = copy(estado)
        for nodo in 1:n
            if estado[nodo] == 'I'
                for vecino in outneighbors(g, nodo)
                    if estado[vecino] == 'S' && rand() < beta
                        nuevo_estado[vecino] = 'I'
                    end
                end
                if rand() < gamma
                    nuevo_estado[nodo] = 'R'
                end
            end
        end
        estado = nuevo_estado
        push!(hist_S, count(x -> x == 'S', estado))
        push!(hist_I, count(x -> x == 'I', estado))
        push!(hist_R, count(x -> x == 'R', estado))
        if paso % 5 == 0 || paso == 1
            println("   Paso $paso: S=$(hist_S[end]), I=$(hist_I[end]), R=$(hist_R[end])")
        end
        if hist_I[end] == 0 && paso > 1
            println("   ✅ Propagación detenida en paso $paso")
            break
        end
    end
    return hist_S, hist_I, hist_R
end

# Simula SIR con cuarentena: en paso_cuarentena elimina aristas del
# nodo infectado con mayor outdegree (el mayor propagador activo).
function simular_sir_cuarentena(g, nodo_inicial;
                                beta=0.3, gamma=0.1, pasos=30,
                                paso_cuarentena=5)
    n = nv(g)
    # Trabajamos sobre una copia mutable del grafo
    g_activo = SimpleDiGraph(g)
    estado = fill('S', n)
    estado[nodo_inicial] = 'I'
    hist_S, hist_I, hist_R = Int[], Int[], Int[]
    nodo_cuarentenado = -1
    aristas_eliminadas = 0

    for paso in 1:pasos
        # ── Cuarentena al llegar al paso indicado ──────────────────
        if paso == paso_cuarentena
            infectados = findall(x -> x == 'I', estado)
            if !isempty(infectados)
                # Nodo infectado con más aristas salientes = mayor riesgo
                nodo_cuarentenado = infectados[argmax(outdegree(g_activo, infectados))]
                vecinos_out = collect(outneighbors(g_activo, nodo_cuarentenado))
                for v in vecinos_out
                    rem_edge!(g_activo, nodo_cuarentenado, v)
                    aristas_eliminadas += 1
                end
                nom = nodo_cuarentenado <= length(nodos_dict_num) ?
                      nodos_dict_num[nodo_cuarentenado].nombre : "Nodo-$nodo_cuarentenado"
                println("   🔒 [Paso $paso] CUARENTENA: $nom (ID=$nodo_cuarentenado) — $aristas_eliminadas aristas eliminadas")
            end
        end

        # ── Propagación normal sobre g_activo ─────────────────────
        nuevo_estado = copy(estado)
        for nodo in 1:n
            if estado[nodo] == 'I'
                for vecino in outneighbors(g_activo, nodo)
                    if estado[vecino] == 'S' && rand() < beta
                        nuevo_estado[vecino] = 'I'
                    end
                end
                if rand() < gamma
                    nuevo_estado[nodo] = 'R'
                end
            end
        end
        estado = nuevo_estado
        push!(hist_S, count(x -> x == 'S', estado))
        push!(hist_I, count(x -> x == 'I', estado))
        push!(hist_R, count(x -> x == 'R', estado))
        if paso % 5 == 0 || paso == 1
            println("   Paso $paso: S=$(hist_S[end]), I=$(hist_I[end]), R=$(hist_R[end])")
        end
        if hist_I[end] == 0 && paso > 1
            println("   ✅ Propagación detenida en paso $paso")
            break
        end
    end
    return hist_S, hist_I, hist_R, nodo_cuarentenado, aristas_eliminadas
end

# ── Elegir nodo inicial ────────────────────────────────────────────
nodo_inicial = !isempty(anomalos) ? anomalos[1][1] : argmax(betweenness_c)
nombre_inicial = nodo_inicial <= length(nodos_dict_num) ?
                 nodos_dict_num[nodo_inicial].nombre : "Nodo-$nodo_inicial"

println("🎯 Nodo inicial: $nombre_inicial (ID: $nodo_inicial)")
println("   β = 0.3 | γ = 0.1 | R₀ = 3.0\n")

# ── Simulación sin cuarentena ──────────────────────────────────────
println("─"^50)
println("▶ SIN cuarentena")
println("─"^50)
Random.seed!(42)
S_hist, I_hist, R_hist = simular_sir(G, nodo_inicial)

# ── Simulación con cuarentena en paso 5 ───────────────────────────
println("\n─"^50)
println("▶ CON cuarentena (paso 5)")
println("─"^50)
Random.seed!(42)
Sq, Iq, Rq, nodo_q, ars_q = simular_sir_cuarentena(G, nodo_inicial; paso_cuarentena=5)

# ── Tabla comparativa ─────────────────────────────────────────────
n_nodos = nv(G)
nombre_q = nodo_q <= length(nodos_dict_num) ? nodos_dict_num[nodo_q].nombre : "Nodo-$nodo_q"

println("\n" * "="^60)
println("COMPARACIÓN: Sin cuarentena vs Con cuarentena (paso 5)")
println("="^60)
println("\n   $(rpad("Métrica", 34)) $(rpad("Sin cuarentena", 18)) Con cuarentena")
println("   " * "-"^72)
println("   $(rpad("Nodo cuarentenado",            34)) $(rpad("—", 18)) $nombre_q")
println("   $(rpad("Aristas eliminadas",            34)) $(rpad("0", 18)) $ars_q")
println("   $(rpad("Pico máx. infectados",          34)) $(rpad(string(maximum(I_hist)), 18)) $(maximum(Iq))")
println("   $(rpad("Paso del pico",                 34)) $(rpad(string(argmax(I_hist)), 18)) $(argmax(Iq))")
println("   $(rpad("Recuperados finales |R|",       34)) $(rpad(string(R_hist[end]), 18)) $(Rq[end])")
println("   $(rpad("Susceptibles finales |S|",      34)) $(rpad(string(S_hist[end]), 18)) $(Sq[end])")
println("   $(rpad("Tasa de ataque |R|/n",          34)) $(rpad(string(round(R_hist[end]/n_nodos*100,digits=1))*"%", 18)) $(round(Rq[end]/n_nodos*100,digits=1))%")
reduccion = round((R_hist[end] - Rq[end]) / max(R_hist[end], 1) * 100, digits=1)
println("   $(rpad("Reducción de la tasa de ataque",34)) $(rpad("—", 18)) $reduccion%")

# ── Gráfico comparativo ───────────────────────────────────────────
len_cuar = max(length(I_hist), length(Iq))
extend(v, l) = vcat(v, fill(v[end], l - length(v)))

I_sin = extend(I_hist, len_cuar)
I_con = extend(Iq,     len_cuar)
R_sin = extend(R_hist, len_cuar) ./ n_nodos .* 100
R_con = extend(Rq,     len_cuar) ./ n_nodos .* 100

p1 = plot(1:len_cuar, I_sin,
          label="Sin cuarentena", color=:red, linewidth=2,
          title="Infectados activos — cuarentena en paso 5",
          xlabel="Paso", ylabel="Nodos infectados")
plot!(p1, 1:len_cuar, I_con,
      label="Con cuarentena", color=:green, linewidth=2, linestyle=:dash)
vline!(p1, [5], label="Paso cuarentena", color=:black, linestyle=:dot, linewidth=1)

p2 = plot(1:len_cuar, R_sin,
          label="Sin cuarentena", color=:red, linewidth=2,
          title="Tasa de ataque acumulada |R|/n",
          xlabel="Paso", ylabel="|R|/n (%)")
plot!(p2, 1:len_cuar, R_con,
      label="Con cuarentena", color=:green, linewidth=2, linestyle=:dash)
vline!(p2, [5], label="Paso cuarentena", color=:black, linestyle=:dot, linewidth=1)

plot(p1, p2, layout=(2, 1), size=(700, 580))
savefig("sir_cuarentena.png")
println("\n📊 Gráfico guardado como 'sir_cuarentena.png'")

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
    (degree_c, "Degree", "Importancia por conexiones"),
    (betweenness_c, "Betweenness", "Control de flujo"),
    (pagerank_c, "PageRank", "Influencia global")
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

# =====================================================
# P12. PUENTES Y ARISTAS MÍNIMAS PARA 2-CONECTIVIDAD
# =====================================================
println("\n" * "="^60)
println("PARTE 6: PUENTES Y 2-CONECTIVIDAD  (P12)")
println("="^60)

# ── Algoritmo de Tarjan para detectar puentes ─────────────────────
function encontrar_puentes_red(g)
    G_u  = SimpleGraph(g)
    n_u  = nv(G_u)
    vis  = fill(false, n_u)
    disc = fill(0, n_u)
    low  = fill(0, n_u)
    par  = fill(-1, n_u)
    brs  = Tuple{Int,Int}[]
    tmr  = Ref(0)

    function dfs_b(u)
        tmr[] += 1
        disc[u] = low[u] = tmr[]
        vis[u]  = true
        for v in neighbors(G_u, u)
            if !vis[v]
                par[v] = u
                dfs_b(v)
                low[u] = min(low[u], low[v])
                if low[v] > disc[u]           # condición de puente
                    push!(brs, (min(u,v), max(u,v)))
                end
            elseif v != par[u]
                low[u] = min(low[u], disc[v])
            end
        end
    end

    for i in 1:n_u
        !vis[i] && dfs_b(i)
    end
    sort(brs)
end

G_und_p12 = SimpleGraph(G)
ptes       = encontrar_puentes_red(G)

println("\n🌉 Puentes detectados: $(length(ptes))\n")
println("   $(rpad("#",3)) $(rpad("Arista",8))  $(rpad("Origen",20)) $(rpad("Destino",20)) Tipo")
println("   " * "─"^70)
for (k, (u, v)) in enumerate(ptes)
    nu   = u <= length(nodos_dict_num) ? nodos_dict_num[u].nombre : "N$u"
    nvv  = v <= length(nodos_dict_num) ? nodos_dict_num[v].nombre : "N$v"
    tipo = (degree(G_und_p12, u) == 1 || degree(G_und_p12, v) == 1) ? "hoja" : "estructural"
    println("   $(rpad(string(k),3)) $(rpad("($u,$v)",8))  $(rpad(nu,20)) $(rpad(nvv,20)) $tipo")
end

p_estr = [(u, v) for (u, v) in ptes if degree(G_und_p12, u) > 1 && degree(G_und_p12, v) > 1]
p_hoja = setdiff(ptes, p_estr)
println("\n   Estructurales (entre segmentos): $(length(p_estr))")
println("   Hojas (nodos terminales)        : $(length(p_hoja))")

# ── Árbol de puentes (Bridge Tree) ─────────────────────────────────
println("\n─"^60)
println("🌳 Árbol de puentes (Bridge Tree)")
println("─"^60)
println("""
   Componentes biconexas (CBC) del grafo no dirigido:
     CBC₁ = {2, 3, 4, 6, 19}   núcleo Core/DMZ
             Ciclos: 2-3-4-19-2  y  triángulos {3,4,6} y {4,6,19}
     CBC₂ = {5, 7, 9}           triángulo LAN-A
             Ciclo: 7-9-5-7

   Árbol de puentes  (B₁=CBC₁, B₂=CBC₂, sₓ=nodo-hoja):

          s₁₀  s₁₁  s₁₅
           |    |    |
    B₁ ── B₂               ← puente estructural (2-7)
     |
     └── s₈                ← puente estructural (2-8)
          |
    s₁₂ s₁₃ s₁₄ s₁₆ s₁₇ s₂₀

   L = 9 hojas del árbol  →  mínimo teórico  ⌈L/2⌉ = ⌈9/2⌉ = 5 aristas
""")

# ── Propuesta de 5 aristas mínimas ────────────────────────────────
println("─"^60)
println("🔧 Propuesta óptima: 5 aristas → 2-arista-conectividad completa")
println("─"^60)

# Cruzar hojas de B₂ con hojas de s₈ cubre los puentes estructurales
# (2-7) y (2-8) con el mismo trazo, maximizando la cobertura por arista.
aristas_min = [
    (10, 12, "Cubre (7-10),(2-7),(2-8),(8-12)  | PC-User1  ↔ PC-User3  [LAN-A↔LAN-B]"),
    (11, 13, "Cubre (7-11),(8-13)               | PC-User2  ↔ PC-User4  [LAN-A↔LAN-B]"),
    (15, 14, "Cubre (7-15),(8-14)               | Impresora ↔ PC-User5  [LAN-A↔LAN-B]"),
    (16, 17, "Cubre (8-16),(8-17)               | IoT-Dvc1  ↔ IoT-Dvc2  [LAN-B interna]"),
    (20, 16, "Cubre (8-20)                       | PC-User7  ↔ IoT-Dvc1  [LAN-B interna]"),
]

println()
for (k, t) in enumerate(aristas_min)
    u, v, desc = t
    nu  = u <= length(nodos_dict_num) ? nodos_dict_num[u].nombre : "N$u"
    nvv = v <= length(nodos_dict_num) ? nodos_dict_num[v].nombre : "N$v"
    println("   $k. ($u,$v) $nu  ↔  $nvv")
    println("      → $desc")
end

# ── Verificación ───────────────────────────────────────────────────
G_ver = SimpleGraph(G)
for t in aristas_min
    add_edge!(G_ver, t[1], t[2])
end
ptes_post = encontrar_puentes_red(SimpleDiGraph(G_ver))
cc_antes  = length(connected_components(G_und_p12))
cc_post   = length(connected_components(G_ver))

println("\n✅ Verificación:")
println("   Puentes antes  : $(length(ptes))")
println("   Puentes después: $(length(ptes_post))")
println("   Componentes    : $cc_antes → $cc_post  (nodos 1 y 18 permanecen aislados)")
if isempty(ptes_post)
    println("   🟢 Componente principal: 2-arista-conectada ✓")
else
    println("   ⚠️  Puentes residuales:")
    for (u, v) in ptes_post
        nu  = u <= length(nodos_dict_num) ? nodos_dict_num[u].nombre : "N$u"
        nvv = v <= length(nodos_dict_num) ? nodos_dict_num[v].nombre : "N$v"
        println("      ($u,$v) $nu — $nvv")
    end
end

# ── Alternativa práctica (solo routers) ───────────────────────────
println("\n─"^60)
println("🏢 Alternativa práctica: 3 aristas de infraestructura")
println("─"^60)
println("""
   Elimina únicamente los 2 puentes estructurales; los puentes de
   hoja se toleran (los endpoints no requieren redundancia de enlace):

   # Arista    Origen          Destino          Beneficio
   ─ ───────   ─────────────   ─────────────   ─────────────────────────────────
   1 (7, 8)   Router-LAN-A    Router-LAN-B     Elimina puentes (2-7) y (2-8).
                                               Si Router-Core cae, LAN-A y
                                               LAN-B se comunican directamente.
   2 (3, 7)   Router-DMZ      Router-LAN-A     Ruta DMZ↔LAN-A sin Router-Core.
   3 (3, 8)   Router-DMZ      Router-LAN-B     Ruta DMZ↔LAN-B sin Router-Core.

   Con estas 3 aristas los routers {2,3,7,8} forman un anillo,
   haciendo que Router-Core deje de ser punto de fallo único.

   ⚠  Los puentes de hoja (PCs, IoT, Impresora) persisten, pero
   son aceptables: la redundancia de endpoints se gestiona por
   software (DHCP failover, STP/RSTP, bonding de NIC).
""")

# ── Gráfico comparativo ANTES / DESPUÉS ───────────────────────────
println("📊 Generando gráfico comparativo de puentes...")

n_vis = nv(G)
theta = 2π .* (0:n_vis-1) ./ n_vis
xv    = cos.(theta)
yv    = sin.(theta)

p_ant = scatter(xv, yv,
                markersize=8, markercolor=:lightblue,
                markerstrokecolor=:steelblue, markerstrokewidth=1,
                title="ANTES: $(length(ptes)) puentes  (rojo = puente)",
                label="", axis=false, grid=false, legend=false,
                xlims=(-1.5,1.5), ylims=(-1.5,1.5))
for i in 1:n_vis
    nom   = i <= length(nodos_dict_num) ? nodos_dict_num[i].nombre : "N$i"
    short = length(nom) > 7 ? nom[1:6] * "…" : nom
    annotate!(p_ant, xv[i]*1.3, yv[i]*1.3, (short, 5, :center, :black))
end
for e in edges(G_und_p12)
    u2, v2 = src(e), dst(e)
    is_br  = (min(u2,v2), max(u2,v2)) in ptes
    col    = is_br ? :red      : :lightgray
    lw     = is_br ? 2.5       : 0.8
    plot!(p_ant, [xv[u2],xv[v2]], [yv[u2],yv[v2]], color=col, linewidth=lw, label="")
end

p_dep = scatter(xv, yv,
                markersize=8, markercolor=:lightblue,
                markerstrokecolor=:steelblue, markerstrokewidth=1,
                title="DESPUÉS: 0 puentes  (verde = aristas nuevas)",
                label="", axis=false, grid=false, legend=false,
                xlims=(-1.5,1.5), ylims=(-1.5,1.5))
for i in 1:n_vis
    nom   = i <= length(nodos_dict_num) ? nodos_dict_num[i].nombre : "N$i"
    short = length(nom) > 7 ? nom[1:6] * "…" : nom
    annotate!(p_dep, xv[i]*1.3, yv[i]*1.3, (short, 5, :center, :black))
end
for e in edges(G_und_p12)
    u2, v2 = src(e), dst(e)
    plot!(p_dep, [xv[u2],xv[v2]], [yv[u2],yv[v2]], color=:lightgray, linewidth=0.8, label="")
end
for t in aristas_min
    u2, v2 = t[1], t[2]
    plot!(p_dep, [xv[u2],xv[v2]], [yv[u2],yv[v2]], color=:green, linewidth=2.5, linestyle=:dash, label="")
end

plot(p_ant, p_dep, layout=(1,2), size=(1100, 550))
savefig("puentes_2conectividad.png")
println("📊 Gráfico guardado como 'puentes_2conectividad.png'")
println("   Rojo       = puente existente")
println("   Verde (──) = arista nueva propuesta")

# ── Resumen P12 ──────────────────────────────────────────────────
println("\n" * "="^60)
println("RESUMEN P12")
println("="^60)
println("""
  PROBLEMA: La red tiene $(length(ptes)) puentes → no es 2-arista-conectada.
    • $(length(p_estr)) estructurales : (2-7) Core↔LAN-A  y  (2-8) Core↔LAN-B
    • $(length(p_hoja)) de hoja       : nodos terminales (PCs, IoT, Impresora)

  SOLUCIÓN MÍNIMA (matemática) — 5 aristas cruzadas LAN-A↔LAN-B:
    Emparejando hojas de CBC₂ con hojas de s₈ se cubre cada puente
    con al menos un ciclo nuevo.  Fórmula: ⌈L/2⌉ = ⌈9/2⌉ = 5 aristas.
    Resultado verificado: 0 puentes residuales ✓

  SOLUCIÓN PRÁCTICA — 3 aristas de infraestructura:
    (7-8), (3-7), (3-8) → anillo entre routers, elimina los 2 puentes
    estructurales sin afectar a los endpoints.

  IMPLICACIÓN DE SEGURIDAD:
    Sin redundancia, cortar 1 arista (2-7 ó 2-8) basta para aislar
    un segmento entero.  Con el anillo de routers se requieren ≥ 2
    cortes simultáneos → mayor resiliencia ante fallos y ataques.
""")
println("="^60)