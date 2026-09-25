# =====================================================================
#  UNIVERSIDAD DE CUENCA
#  Maestría en Ciencias de la Ingeniería Eléctrica
#  Matemáticas Avanzadas — Trabajo Final
#
#  Biogeography-Based Optimization (BBO) con operador de cruce:
#    Problema 1: Agente Viajero (TSP), 7 ciudades, grafo incompleto
#    Problema 2: Maximizar f(x) = 12x⁵ − 975x⁴ + 28000x³ − 345000x² + 1800000x
#                en 0 ≤ x ≤ 31
#
#  Estudiante: Efraín Alvarado
#  Ejecución:  julia bbo_trabajo_final.jl
#  (Solo usa la librería estándar: Random y Printf)
# =====================================================================

using Random
using Printf

# =====================================================================
# 1) NÚCLEO BBO — genérico, común a ambos problemas
# =====================================================================

"""
    tasas_migracion(N) -> (μ, λ)

Tasas de emigración μ e inmigración λ por rango (notación de Simon, 2013).
El individuo de rango 1 (mejor) tiene μ = 1, λ = 0; el peor, lo contrario.
"""
function tasas_migracion(N::Int)
    μ = [(N - r) / (N - 1) for r in 1:N]
    λ = [(r - 1) / (N - 1) for r in 1:N]
    return μ, λ
end

"""
    ruleta(pesos) -> índice

Selección por ruleta: devuelve un índice con probabilidad proporcional a su peso.
"""
function ruleta(pesos::Vector{Float64})
    u = rand() * sum(pesos)
    acumulado = 0.0
    for (i, p) in enumerate(pesos)
        acumulado += p
        u <= acumulado && return i
    end
    return length(pesos)
end

"""
    bbo(inicializar, fitness, cruzar; mutar, npop, ngen, maximizar) -> (mejor, aptitud, historial)

Bucle BBO genérico. Recibe las funciones específicas del problema:
  - `inicializar()`      genera un individuo aleatorio válido
  - `fitness(ind)`       evalúa la aptitud
  - `cruzar(p1, p2)`     produce un hijo (crossover + reparación si aplica)
  - `mutar(ind)`         mutación opcional (por defecto, identidad)
En cada generación: ordena, calcula μ/λ, selecciona el padre emisor por μ y
el receptor por λ, cruza, y aplica elitismo (sobreviven los `npop` mejores
entre padres e hijos).
"""
function bbo(inicializar::Function, fitness::Function, cruzar::Function;
             mutar::Function = identity, npop::Int = 4, ngen::Int = 10,
             maximizar::Bool = false)

    poblacion = [inicializar() for _ in 1:npop]
    aptitudes = map(fitness, poblacion)
    historial = Float64[]

    for _ in 1:ngen
        # Ordenar por aptitud (rango 1 = mejor)
        orden     = sortperm(aptitudes; rev = maximizar)
        poblacion = poblacion[orden]
        aptitudes = aptitudes[orden]

        μ, λ = tasas_migracion(npop)

        # Generar npop hijos: emisor ~ μ (buenas soluciones comparten),
        # receptor ~ λ (malas soluciones reciben)
        hijos = similar(poblacion, 0)
        for _ in 1:npop
            i = ruleta(μ)
            j = ruleta(λ)
            j == i && (j = mod1(i + 1, npop))   # evitar auto-cruce
            hijo = mutar(cruzar(poblacion[i], poblacion[j]))
            push!(hijos, hijo)
        end
        aptitudes_hijos = map(fitness, hijos)

        # Elitismo: sobreviven los npop mejores entre padres e hijos
        todos      = vcat(poblacion, hijos)
        aptitudes2 = vcat(aptitudes, aptitudes_hijos)
        orden      = sortperm(aptitudes2; rev = maximizar)[1:npop]
        poblacion  = todos[orden]
        aptitudes  = aptitudes2[orden]

        push!(historial, aptitudes[1])
    end

    return poblacion[1], aptitudes[1], historial
end

# =====================================================================
# 2) PROBLEMA 1 — TSP con 7 ciudades y 13 aristas (grafo incompleto)
# =====================================================================

const N_CIUDADES = 7

"""
    construir_matriz() -> Matrix{Float64}

Matriz de distancias del grafo (Hillier & Lieberman, fig. 13.4).
`Inf` indica que no existe camino directo.
"""
function construir_matriz()
    aristas = Dict((1,2) => 12.0, (1,3) => 10.0, (1,7) => 12.0,
                   (2,3) =>  8.0, (2,4) => 12.0,
                   (3,4) => 11.0, (3,5) =>  3.0, (3,7) =>  9.0,
                   (4,5) => 11.0, (4,6) => 10.0,
                   (5,6) =>  6.0, (5,7) =>  7.0,
                   (6,7) =>  9.0)
    D = fill(Inf, N_CIUDADES, N_CIUDADES)
    for i in 1:N_CIUDADES
        D[i, i] = 0.0
    end
    for ((i, j), d) in aristas
        D[i, j] = d
        D[j, i] = d
    end
    return D
end

"""
    longitud_ruta(ruta, D) -> Float64

Longitud total del ciclo (incluye el regreso a la ciudad inicial).
Devuelve `Inf` si la ruta usa alguna arista inexistente.
"""
function longitud_ruta(ruta::Vector{Int}, D::Matrix{Float64})
    n = length(ruta)
    total = 0.0
    for k in 1:n
        total += D[ruta[k], ruta[mod1(k + 1, n)]]
    end
    return total
end

"Una ruta es válida si todas sus aristas existen (longitud finita)."
ruta_valida(ruta::Vector{Int}, D::Matrix{Float64}) = isfinite(longitud_ruta(ruta, D))

"""
    ruta_aleatoria_valida(D) -> Vector{Int}

Genera una ruta aleatoria que empieza en la ciudad 1 y usa solo aristas
existentes (muestreo por rechazo, como en el desarrollo manual del trabajo).
"""
function ruta_aleatoria_valida(D::Matrix{Float64}; max_intentos::Int = 100_000)
    for _ in 1:max_intentos
        ruta = vcat(1, shuffle(2:N_CIUDADES))
        ruta_valida(ruta, D) && return ruta
    end
    error("No se encontró una ruta válida tras $max_intentos intentos")
end

"""
    permutaciones(v) -> Vector{Vector{Int}}

Todas las permutaciones de `v` (recursivo, sin dependencias externas).
"""
function permutaciones(v::Vector{Int})
    length(v) <= 1 && return [v]
    resultado = Vector{Vector{Int}}()
    for (k, x) in enumerate(v)
        resto = vcat(v[1:k-1], v[k+1:end])
        for p in permutaciones(resto)
            push!(resultado, vcat(x, p))
        end
    end
    return resultado
end

"""
    rutas_validas_todas(D) -> Vector{Vector{Int}}

Enumera exhaustivamente las 6! = 720 permutaciones y devuelve solo las rutas
válidas. Se usa para la reparación y para verificar el óptimo global.
"""
function rutas_validas_todas(D::Matrix{Float64})
    return [vcat(1, p) for p in permutaciones(collect(2:N_CIUDADES))
            if ruta_valida(vcat(1, p), D)]
end

"Rota la ruta para que empiece en la ciudad 1 (el ciclo no cambia)."
function rotar_a_ciudad1(ruta::Vector{Int})
    k = findfirst(==(1), ruta)
    return vcat(ruta[k:end], ruta[1:k-1])
end

"""
    order_crossover(p1, p2) -> Vector{Int}

Order Crossover (OX): el hijo hereda la sección media de `p1` (entre dos
puntos de corte aleatorios) y completa las posiciones restantes con las
ciudades de `p2` en el orden en que aparecen, omitiendo las repetidas.
"""
function order_crossover(p1::Vector{Int}, p2::Vector{Int})
    n = length(p1)
    c1 = rand(1:n-1)
    c2 = rand(c1+1:n)
    hijo = zeros(Int, n)
    hijo[c1:c2] = p1[c1:c2]
    pos = mod1(c2 + 1, n)
    for k in 1:n
        gen = p2[mod1(c2 + k, n)]
        if gen ∉ hijo
            hijo[pos] = gen
            pos = mod1(pos + 1, n)
        end
    end
    return rotar_a_ciudad1(hijo)
end

"Aristas no dirigidas de un ciclo, como conjunto de pares (mín, máx)."
function aristas_de(ruta::Vector{Int})
    n = length(ruta)
    return Set(minmax(ruta[k], ruta[mod1(k + 1, n)]) for k in 1:n)
end

"""
    reparar(hijo, D, validas) -> Vector{Int}

Si el hijo usa aristas inexistentes, se reemplaza por la ruta válida más
parecida: la que comparte más aristas con él (criterio del trabajo escrito;
a igual similitud, la más corta).
"""
function reparar(hijo::Vector{Int}, D::Matrix{Float64}, validas::Vector{Vector{Int}})
    ruta_valida(hijo, D) && return hijo
    aristas_hijo = aristas_de(hijo)
    mejor        = validas[1]
    mejor_sim    = -1
    mejor_len    = Inf
    for r in validas
        sim = length(intersect(aristas_de(r), aristas_hijo))
        len = longitud_ruta(r, D)
        if sim > mejor_sim || (sim == mejor_sim && len < mejor_len)
            mejor, mejor_sim, mejor_len = r, sim, len
        end
    end
    return copy(mejor)
end

"""
    resolver_tsp(; npop, ngen)

Arma las funciones específicas del TSP y ejecuta el BBO genérico.
"""
function resolver_tsp(; npop::Int = 6, ngen::Int = 15)
    D       = construir_matriz()
    validas = rutas_validas_todas(D)

    inicializar() = ruta_aleatoria_valida(D)
    fitness(r)    = longitud_ruta(r, D)
    cruzar(a, b)  = reparar(order_crossover(a, b), D, validas)

    mejor, apt, hist = bbo(inicializar, fitness, cruzar;
                           npop = npop, ngen = ngen, maximizar = false)
    return mejor, apt, hist, D, validas
end

# =====================================================================
# 3) PROBLEMA 2 — Optimización continua (maximizar f en [0, 31])
# =====================================================================

const X_MIN = 0.0
const X_MAX = 31.0

"Función objetivo del problema 2."
f(x) = 12x^5 - 975x^4 + 28_000x^3 - 345_000x^2 + 1_800_000x

"Derivada factorizada: f′(x) = 60(x−5)(x−10)(x−20)(x−30)."
fprima(x) = 60 * (x - 5) * (x - 10) * (x - 20) * (x - 30)

"""
    cruce_promedio(x1, x2) -> Float64

Crossover continuo: promedio ponderado x = α·x1 + (1−α)·x2, con α ~ U(0,1).
Siempre cae dentro de [x1, x2] ⊆ [0, 31]: no requiere reparación.
"""
cruce_promedio(x1::Float64, x2::Float64) = (α = rand(); α * x1 + (1 - α) * x2)

"""
    mutacion_gaussiana(x; prob, σ) -> Float64

Mutación opcional: con probabilidad `prob`, suma ruido normal de desviación σ
y recorta al dominio. Permite explorar fuera del rango de la población
(extensión propuesta como trabajo futuro en el documento).
"""
function mutacion_gaussiana(x::Float64; prob::Float64 = 0.3, σ::Float64 = 2.0)
    rand() < prob ? clamp(x + σ * randn(), X_MIN, X_MAX) : x
end

"""
    resolver_continuo(; npop, ngen, con_mutacion)

Arma las funciones específicas del problema continuo y ejecuta el BBO genérico.
"""
function resolver_continuo(; npop::Int = 6, ngen::Int = 60, con_mutacion::Bool = true)
    inicializar() = X_MIN + rand() * (X_MAX - X_MIN)
    mutar(x)      = con_mutacion ? mutacion_gaussiana(x) : x

    mejor, apt, hist = bbo(inicializar, f, cruce_promedio;
                           mutar = mutar, npop = npop, ngen = ngen,
                           maximizar = true)
    return mejor, apt, hist
end

"""
    optimo_exacto() -> (x*, f*)

Verificación analítica: evalúa f en los puntos críticos (raíces de f′) y en
los extremos del intervalo, y devuelve el máximo global.
"""
function optimo_exacto()
    candidatos = [X_MIN, 5.0, 10.0, 20.0, 30.0, X_MAX]
    valores    = f.(candidatos)
    k          = argmax(valores)
    return candidatos[k], valores[k]
end

# =====================================================================
# 4) PROGRAMA PRINCIPAL
# =====================================================================

formato_ruta(r) = join(r, " → ") * " → " * string(r[1])

function main()
    Random.seed!(2026)   # reproducibilidad

    println("="^68)
    println(" PROBLEMA 1: TSP (7 ciudades, 13 aristas) con BBO + Order Crossover")
    println("="^68)

    # --- Verificación de la población inicial del trabajo escrito ---
    D = construir_matriz()
    println("\nPoblación del desarrollo manual (verificación del documento):")
    for (nombre, ruta) in [("A", [1,3,7,5,6,4,2]), ("B", [1,2,4,6,5,7,3]),
                           ("C", [1,7,6,4,5,3,2]), ("D", [1,3,2,4,6,5,7])]
        @printf("   Ruta %s: %-30s longitud = %2.0f\n",
                nombre, formato_ruta(ruta), longitud_ruta(ruta, D))
    end

    # --- Ejecución del algoritmo ---
    mejor, apt, hist, D, validas = resolver_tsp(npop = 6, ngen = 15)
    println("\nResultado de BBO (npop = 6, ngen = 15):")
    println("   Mejor ruta:     ", formato_ruta(mejor))
    @printf("   Longitud:       %.0f\n", apt)
    println("   Evolución del mejor por generación: ",
            join([@sprintf("%.0f", h) for h in hist], ", "))

    # --- Verificación exhaustiva del óptimo global ---
    longitudes = [longitud_ruta(r, D) for r in validas]
    k = argmin(longitudes)
    @printf("\nVerificación exhaustiva: %d rutas válidas de 720 permutaciones.\n",
            length(validas))
    @printf("   Óptimo global:  %s  (longitud %.0f)\n",
            formato_ruta(validas[k]), longitudes[k])
    println("   ¿BBO encontró el óptimo global?  ",
            apt == longitudes[k] ? "SÍ" : "NO")

    println()
    println("="^68)
    println(" PROBLEMA 2: Maximizar f(x) en [0, 31] con BBO + cruce promedio")
    println("="^68)

    x_bbo, f_bbo, hist2 = resolver_continuo(npop = 6, ngen = 60, con_mutacion = true)
    x_opt, f_opt = optimo_exacto()

    println("\nResultado de BBO (npop = 6, ngen = 60, con mutación gaussiana):")
    @printf("   x  = %.4f      f(x)  = %s\n", x_bbo,
            replace(@sprintf("%.0f", f_bbo), r"(?<=\d)(?=(\d{3})+$)" => " "))
    println("\nVerificación analítica (f′(x) = 60(x−5)(x−10)(x−20)(x−30) = 0):")
    @printf("   x* = %.4f      f(x*) = %s\n", x_opt,
            replace(@sprintf("%.0f", f_opt), r"(?<=\d)(?=(\d{3})+$)" => " "))
    @printf("   Desempeño de BBO: %.2f %% del óptimo global\n", 100 * f_bbo / f_opt)
    println("   Evolución del mejor f(x) (millones), cada 5 generaciones: ",
            join([@sprintf("%.3f", hist2[g] / 1e6) for g in 5:5:length(hist2)], ", "))
end

main()
