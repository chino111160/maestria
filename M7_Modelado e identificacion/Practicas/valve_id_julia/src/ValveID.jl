"""
    ValveID

Identificación gráfica de un modelo FOPDT (primer orden más tiempo muerto)
a partir de datos de respuesta al escalón de una válvula de control proporcional.

Modelo objetivo:

            K · e^(-θ·s)
    G(s) = --------------
             τ·s + 1

Métodos de identificación implementados:

  * `:ZN`         Ziegler–Nichols / método de la tangente.
                  θ  = corte de la tangente en el punto de inflexión con la línea base.
                  τ  = tiempo entre ese corte y el corte de la tangente con el valor final.

  * `:Miller`     θ  = igual que ZN (tangente).
                  τ  = t(63.2 %) − θ.

  * `:Analitico`  Método de dos puntos (Smith / analítico).
                  τ  = 1.5 · ( t(63.2 %) − t(28.3 %) )
                  θ  = t(63.2 %) − τ

Si tu docente define alguno de los tres de otra forma, solo hay que tocar
la función `modelos_fopdt`; todo lo demás (simulación, validación, control)
queda igual.
"""
module ValveID

using Statistics, Printf
using XLSX, DelimitedFiles

export FOPDT, PID, InfoEscalon
export cargar_datos, indices_escalon, segmento_escalon, media_movil, derivada
export analizar_escalon, modelos_fopdt, simular, metricas, tabla_metricas
export tf_continua, tf_discreta, sintonizar, simular_lazo_cerrado, indices_desempeno

# ---------------------------------------------------------------------------
# Tipos
# ---------------------------------------------------------------------------

"""
    FOPDT(K, tau, theta, u0, y0, metodo, señal)

Modelo de primer orden con tiempo muerto, expresado en variables de desviación
alrededor del punto de operación `(u0, y0)`:

    y(t) = y0 + K · (u(t − θ) − u0)  filtrado por  1/(τ·s + 1)
"""
struct FOPDT
    K::Float64
    tau::Float64
    theta::Float64
    u0::Float64
    y0::Float64
    metodo::String
    senal::String
end

FOPDT(K, tau, theta, u0, y0, metodo) = FOPDT(K, tau, theta, u0, y0, metodo, "")

function Base.show(io::IO, m::FOPDT)
    @printf(io, "FOPDT[%s%s]  K = %.4f   τ = %.3f s   θ = %.3f s   (u0 = %.2f, y0 = %.4f)",
            m.metodo, isempty(m.senal) ? "" : " · " * m.senal, m.K, m.tau, m.theta, m.u0, m.y0)
end

"""Parámetros de un controlador PID en forma ISA (paralelo estándar)."""
struct PID
    Kc::Float64
    Ti::Float64      # tiempo integral [s] (0 ⇒ sin acción integral)
    Td::Float64      # tiempo derivativo [s] (0 ⇒ sin acción derivativa)
    regla::String
end

function Base.show(io::IO, c::PID)
    @printf(io, "PID[%s]  Kc = %.4f   Ti = %.3f s   Td = %.3f s", c.regla, c.Kc, c.Ti, c.Td)
end

"""Resultado del análisis gráfico de un escalón (todo lo necesario para graficar)."""
struct InfoEscalon
    k_esc::Int          # índice de la primera muestra con el nuevo valor de u
    k_fin::Int          # última muestra del segmento
    t_esc::Float64      # instante en que se aplica el escalón [s]
    u0::Float64
    u1::Float64
    du::Float64
    y0::Float64         # valor estacionario inicial
    yinf::Float64       # valor estacionario final
    dy::Float64
    K::Float64          # ganancia estática = dy/du
    t_infl::Float64     # instante del punto de inflexión (máxima pendiente)
    y_infl::Float64
    pendiente::Float64  # pendiente máxima [unidad de y / s]
    t_corte_y0::Float64 # corte de la tangente con la línea base
    t_corte_yinf::Float64
    t283::Float64       # tiempo (relativo al escalón) para alcanzar 28.3 % de dy
    t632::Float64       # tiempo (relativo al escalón) para alcanzar 63.2 % de dy
    ventana::Int
end

# ---------------------------------------------------------------------------
# 1) Lectura de datos
# ---------------------------------------------------------------------------

"""
    cargar_datos(ruta; Ts = 1.0, hoja = nothing)

Lee `valveProp.xlsx` (o un `.csv` / `.txt` delimitado) y devuelve un NamedTuple

    (t, u, q, x, Ts, encabezados)

donde
  `u` = voltaje de control [V]      (variable de entrada)
  `q` = flujo de salida [l/min]     (variable de respuesta, incisos 1–4)
  `x` = posición de la válvula [rad] (variable de respuesta, inciso 5)

`Ts` es el tiempo de muestreo; el enunciado pide 1 segundo.
"""
function cargar_datos(ruta::AbstractString; Ts::Real = 1.0, hoja = nothing)
    ext = lowercase(splitext(ruta)[2])
    M, encabezados = if ext in (".xlsx", ".xlsm", ".xls")
        _leer_xlsx(ruta, hoja)
    else
        _leer_texto(ruta)
    end

    size(M, 2) < 3 && error("Se esperaban al menos 3 columnas (voltaje, flujo, posición).")

    n = size(M, 1)
    t = collect(range(0.0, step = float(Ts), length = n))
    return (t = t, u = M[:, 1], q = M[:, 2], x = M[:, 3],
            Ts = float(Ts), encabezados = encabezados)
end

function _leer_xlsx(ruta, hoja)
    xf = XLSX.readxlsx(ruta)
    nombre = hoja === nothing ? XLSX.sheetnames(xf)[1] : String(hoja)
    bruto = xf[nombre][:]                       # Matriz{Any}, incluye encabezado

    # ¿La primera fila es texto (encabezado) o ya son números?
    hay_encabezado = any(x -> x isa AbstractString, bruto[1, :])
    encabezados = hay_encabezado ? string.(bruto[1, :]) :
                  ["Columna $(j)" for j in 1:size(bruto, 2)]
    fila_ini = hay_encabezado ? 2 : 1

    # Se conservan solo las filas completamente numéricas (descarta celdas vacías)
    filas = [i for i in fila_ini:size(bruto, 1) if all(v -> v isa Number, bruto[i, :])]
    isempty(filas) && error("No se encontraron filas numéricas en la hoja \"$nombre\".")

    M = Float64[bruto[i, j] for i in filas, j in 1:size(bruto, 2)]
    return M, encabezados
end

function _leer_texto(ruta)
    bruto = readdlm(ruta)
    if bruto[1, 1] isa AbstractString      # primera fila = encabezado
        encabezados = string.(bruto[1, :])
        M = Float64.(bruto[2:end, :])
    else
        encabezados = ["Columna $(j)" for j in 1:size(bruto, 2)]
        M = Float64.(bruto)
    end
    return M, encabezados
end

# ---------------------------------------------------------------------------
# 2) Utilidades de señal
# ---------------------------------------------------------------------------

"""Índices (base 1) donde la entrada `u` cambia de valor, es decir, dónde hay escalones."""
indices_escalon(u::AbstractVector) = [k for k in 2:length(u) if u[k] != u[k-1]]

"""
    segmento_escalon(u, k_esc) -> (k_esc, k_fin)

Devuelve el rango de muestras del escalón que empieza en `k_esc`, hasta justo
antes del siguiente cambio de entrada (o hasta el final del registro).
"""
function segmento_escalon(u::AbstractVector, k_esc::Integer)
    idx = indices_escalon(u)
    siguientes = filter(>(k_esc), idx)
    k_fin = isempty(siguientes) ? length(u) : first(siguientes) - 1
    return (Int(k_esc), Int(k_fin))
end

"""Media móvil centrada de ancho `w` (ventana recortada en los bordes)."""
function media_movil(x::AbstractVector, w::Integer)
    xf = float.(collect(x))
    w <= 1 && return xf
    n = length(xf)
    y = similar(xf)
    h = w ÷ 2
    @inbounds for k in 1:n
        a = max(1, k - h); b = min(n, k + h)
        y[k] = mean(@view xf[a:b])
    end
    return y
end

"""Derivada numérica por diferencias centradas (equivalente a `np.gradient`)."""
function derivada(t::AbstractVector, y::AbstractVector)
    n = length(y)
    d = similar(float.(collect(y)))
    if n == 1
        d[1] = 0.0
        return d
    end
    d[1] = (y[2] - y[1]) / (t[2] - t[1])
    d[n] = (y[n] - y[n-1]) / (t[n] - t[n-1])
    @inbounds for k in 2:n-1
        d[k] = (y[k+1] - y[k-1]) / (t[k+1] - t[k-1])
    end
    return d
end

# ---------------------------------------------------------------------------
# 3) Análisis gráfico del escalón
# ---------------------------------------------------------------------------

"""
    analizar_escalon(t, u, y, k_esc; ventana = 9, n_pre = 20, frac_ss = 0.25)

Extrae del segmento de escalón toda la información gráfica:
valores estacionarios, ganancia, punto de inflexión, recta tangente y
los tiempos al 28.3 % y 63.2 % de la variación total.

  `ventana` : ancho de la media móvil usada para estimar la pendiente
              (el flujo es muy ruidoso ⇒ 9–15; la posición es limpia ⇒ 3–5).
  `n_pre`   : muestras previas al escalón usadas para el estacionario inicial.
  `frac_ss` : fracción final del segmento usada para el estacionario final.
"""
function analizar_escalon(t::AbstractVector, u::AbstractVector, y::AbstractVector,
                          k_esc::Integer; ventana::Integer = 9,
                          n_pre::Integer = 20, frac_ss::Real = 0.25)

    k_esc, k_fin = segmento_escalon(u, k_esc)
    k_esc < 2 && error("El escalón debe tener al menos una muestra previa.")

    # --- puntos de operación -------------------------------------------------
    a_pre = max(1, k_esc - n_pre)
    y0    = mean(@view y[a_pre:k_esc-1])
    u0    = float(u[k_esc-1])
    u1    = float(u[k_esc])
    du    = u1 - u0

    n_seg = k_fin - k_esc + 1
    n_ss  = max(3, round(Int, n_seg * frac_ss))
    yinf  = mean(@view y[k_fin-n_ss+1:k_fin])
    dy    = yinf - y0
    K     = dy / du

    # --- segmento suavizado (incluye la muestra previa al escalón) -----------
    rango = (k_esc-1):k_fin
    ts    = collect(float.(t[rango]))
    ys    = media_movil(y[rango], ventana)
    t_esc = float(t[k_esc-1])          # el escalón se aplica en este instante

    # --- punto de inflexión = máxima pendiente en el sentido del cambio ------
    dydt   = derivada(ts, ys)
    i      = argmax(dydt .* sign(dy))
    pend   = dydt[i]
    t_infl = ts[i]
    y_infl = ys[i]

    # --- recta tangente: y = y_infl + pend·(t − t_infl) ----------------------
    t_c0   = t_infl + (y0   - y_infl) / pend     # corte con la línea base
    t_cinf = t_infl + (yinf - y_infl) / pend     # corte con el valor final

    # --- tiempos característicos (relativos al instante del escalón) --------
    t283 = _tiempo_a_fraccion(ts, ys, y0, dy, 0.283) - t_esc
    t632 = _tiempo_a_fraccion(ts, ys, y0, dy, 0.632) - t_esc

    return InfoEscalon(k_esc, k_fin, t_esc, u0, u1, du, y0, yinf, dy, K,
                       t_infl, y_infl, pend, t_c0, t_cinf, t283, t632, Int(ventana))
end

"""Primer cruce (interpolado linealmente) de `ys` con `y0 + frac·dy`."""
function _tiempo_a_fraccion(ts, ys, y0, dy, frac)
    objetivo = y0 + frac * dy
    s = sign(dy)
    for k in 2:length(ts)
        if s * (ys[k] - objetivo) >= 0
            ya, yb = ys[k-1], ys[k]
            yb == ya && return ts[k]
            return ts[k-1] + (objetivo - ya) / (yb - ya) * (ts[k] - ts[k-1])
        end
    end
    return NaN
end

"""
    modelos_fopdt(info; senal = "") -> NamedTuple(Miller, Analitico, ZN)

Construye los tres modelos FOPDT a partir del análisis gráfico del escalón.
"""
function modelos_fopdt(info::InfoEscalon; senal::AbstractString = "")
    K = info.K

    # --- Ziegler–Nichols (tangente) -----------------------------------------
    theta_zn = max(info.t_corte_y0 - info.t_esc, 0.0)
    tau_zn   = max(info.t_corte_yinf - info.t_corte_y0, eps())

    # --- Miller: θ de la tangente, τ desde el 63.2 % ------------------------
    theta_mi = theta_zn
    tau_mi   = max(info.t632 - theta_mi, eps())

    # --- Analítico (dos puntos, Smith) --------------------------------------
    tau_an   = max(1.5 * (info.t632 - info.t283), eps())
    theta_an = max(info.t632 - tau_an, 0.0)

    return (Miller    = FOPDT(K, tau_mi, theta_mi, info.u0, info.y0, "Miller", senal),
            Analitico = FOPDT(K, tau_an, theta_an, info.u0, info.y0, "Analítico", senal),
            ZN        = FOPDT(K, tau_zn, theta_zn, info.u0, info.y0, "Ziegler-Nichols", senal))
end

# ---------------------------------------------------------------------------
# 4) Simulación y validación
# ---------------------------------------------------------------------------

"""
    simular(m::FOPDT, u; Ts = 1.0, y_init = m.y0)

Simula el modelo FOPDT con la entrada real `u`, usando la discretización exacta
con retenedor de orden cero:

    a = exp(−Ts/τ)
    y[k+1] = a·y[k] + (1 − a)·( y0 + K·(u[k−d] − u0) ),   d = round(θ/Ts)
"""
function simular(m::FOPDT, u::AbstractVector; Ts::Real = 1.0, y_init::Real = m.y0)
    n = length(u)
    a = exp(-Ts / m.tau)
    d = round(Int, m.theta / Ts)
    y = Vector{Float64}(undef, n)
    y[1] = y_init
    @inbounds for k in 1:n-1
        ud = (k - d) >= 1 ? u[k-d] : m.u0
        y[k+1] = a * y[k] + (1 - a) * (m.y0 + m.K * (ud - m.u0))
    end
    return y
end

"""
    metricas(y, ŷ) -> (rmse, mae, fit, r2)

`fit` es el índice porcentual de ajuste usado por MATLAB (`compare`):
`100·(1 − ‖y−ŷ‖ / ‖y−ȳ‖)`.
"""
function metricas(y::AbstractVector, yhat::AbstractVector)
    e    = y .- yhat
    rmse = sqrt(mean(e .^ 2))
    mae  = mean(abs.(e))
    den  = sqrt(sum((y .- mean(y)) .^ 2))
    fit  = 100 * (1 - sqrt(sum(e .^ 2)) / den)
    r2   = 1 - sum(e .^ 2) / sum((y .- mean(y)) .^ 2)
    return (rmse = rmse, mae = mae, fit = fit, r2 = r2)
end

"""Imprime una tabla comparativa de los modelos frente a la señal medida."""
function tabla_metricas(modelos, y, u; Ts = 1.0, y_init = nothing)
    println("┌────────────────────┬─────────┬─────────┬─────────┬────────┬────────┬────────┐")
    println("│ Método             │    K    │  τ [s]  │  θ [s]  │  RMSE  │  FIT % │   R²   │")
    println("├────────────────────┼─────────┼─────────┼─────────┼────────┼────────┼────────┤")
    for m in modelos
        yi = y_init === nothing ? m.y0 : y_init
        yh = simular(m, u; Ts = Ts, y_init = yi)
        r  = metricas(y, yh)
        @printf("│ %-18s │ %7.4f │ %7.3f │ %7.3f │ %6.4f │ %6.2f │ %6.4f │\n",
                m.metodo, m.K, m.tau, m.theta, r.rmse, r.fit, r.r2)
    end
    println("└────────────────────┴─────────┴─────────┴─────────┴────────┴────────┴────────┘")
end

"""Cadena con la función de transferencia continua."""
tf_continua(m::FOPDT) =
    @sprintf("G(s) = %.4f · e^(-%.3f s) / (%.3f s + 1)", m.K, m.theta, m.tau)

"""Cadena con la ecuación en diferencias equivalente (ZOH, periodo `Ts`)."""
function tf_discreta(m::FOPDT; Ts::Real = 1.0)
    a = exp(-Ts / m.tau)
    d = round(Int, m.theta / Ts)
    return @sprintf("y[k+1] = %.5f·y[k] + %.5f·( %.4f + %.4f·(u[k-%d] - %.2f) )",
                    a, 1 - a, m.y0, m.K, d, m.u0)
end

# ---------------------------------------------------------------------------
# 5) Diseño del lazo cerrado
# ---------------------------------------------------------------------------

"""
    sintonizar(m::FOPDT, regla; lambda = nothing) -> PID

Reglas disponibles:

  `:ZN_PID`  Ziegler–Nichols curva de reacción:  Kc = 1.2τ/(Kθ), Ti = 2θ,  Td = 0.5θ
  `:ZN_PI`                                       Kc = 0.9τ/(Kθ), Ti = 3.33θ
  `:ZN_P`                                        Kc = τ/(Kθ)
  `:IMC_PID` IMC / λ-tuning (SIMC-Rivera):       Kc = (2τ+θ)/(2K(λ+θ)), Ti = τ+θ/2, Td = τθ/(2τ+θ)
  `:IMC_PI`                                      Kc = τ/(K(λ+θ)),       Ti = τ
  `:CC_PID`  Cohen–Coon

`lambda` es la constante de tiempo deseada en lazo cerrado; por defecto
`λ = max(0.5θ, 0.2τ)` (respuesta rápida pero robusta). Subir λ ⇒ más lento y
más robusto; bajarlo ⇒ más rápido y más oscilatorio.
"""
function sintonizar(m::FOPDT, regla::Symbol; lambda = nothing)
    K, tau, th = m.K, m.tau, m.theta
    th <= 0 && (th = 1e-6)          # evita división por cero si θ ≈ 0
    lam = lambda === nothing ? max(0.5 * th, 0.2 * tau) : float(lambda)

    if regla === :ZN_PID
        return PID(1.2 * tau / (K * th), 2 * th, 0.5 * th, "ZN-PID")
    elseif regla === :ZN_PI
        return PID(0.9 * tau / (K * th), 3.33 * th, 0.0, "ZN-PI")
    elseif regla === :ZN_P
        return PID(tau / (K * th), 0.0, 0.0, "ZN-P")
    elseif regla === :IMC_PID
        return PID((2 * tau + th) / (2 * K * (lam + th)), tau + th / 2,
                   tau * th / (2 * tau + th), @sprintf("IMC-PID (λ=%.2f)", lam))
    elseif regla === :IMC_PI
        return PID(tau / (K * (lam + th)), tau, 0.0, @sprintf("IMC-PI (λ=%.2f)", lam))
    elseif regla === :CC_PID
        r = th / tau
        Kc = (1 / (K * r)) * (1.35 + 0.27 * r)
        Ti = th * (2.5 + 0.5 * r) / (1 + 0.6 * r)
        Td = th * 0.37 / (1 + 0.2 * r)
        return PID(Kc, Ti, Td, "Cohen-Coon")
    else
        error("Regla desconocida: $regla")
    end
end

"""
    simular_lazo_cerrado(m, c, r; ...) -> (y, u, e)

Lazo cerrado discreto con PID en forma de velocidad-posición, filtro derivativo
(`N` ≈ 10) y anti-windup por back-calculation. La saturación se aplica sobre el
voltaje **absoluto** enviado a la válvula.

  `r`      : referencia de la variable controlada, en unidades absolutas.
  `umin`, `umax` : límites del actuador [V].
  `deriv_medicion = true` ⇒ derivada sobre la medida (evita el "derivative kick").
"""
function simular_lazo_cerrado(m::FOPDT, c::PID, r::AbstractVector;
                              Ts::Real = 1.0, umin::Real = 0.0, umax::Real = 10.0,
                              N::Real = 10.0, Tt = nothing,
                              deriv_medicion::Bool = true, y_init::Real = m.y0)

    n  = length(r)
    a  = exp(-Ts / m.tau)
    d  = round(Int, m.theta / Ts)
    Tf = c.Td > 0 ? c.Td / N : 0.0
    Tt_ = Tt === nothing ? (c.Td > 0 ? sqrt(max(c.Ti * c.Td, eps())) : c.Ti) : float(Tt)

    y  = Vector{Float64}(undef, n)     # salida absoluta
    u  = Vector{Float64}(undef, n)     # voltaje absoluto aplicado
    e  = Vector{Float64}(undef, n)
    y[1] = y_init

    I = 0.0; D = 0.0; e_ant = 0.0; y_ant = y_init

    @inbounds for k in 1:n
        e[k] = r[k] - y[k]

        # término derivativo filtrado
        if c.Td > 0
            inc = deriv_medicion ? -(y[k] - y_ant) : (e[k] - e_ant)
            D = (Tf * D + c.Kc * c.Td * inc) / (Tf + Ts)
        else
            D = 0.0
        end

        v    = m.u0 + c.Kc * e[k] + I + D        # salida del controlador (sin saturar)
        u[k] = clamp(v, umin, umax)              # actuador saturado

        # integrador con anti-windup (back-calculation)
        if c.Ti > 0
            I += c.Kc * Ts / c.Ti * e[k] + (Ts / Tt_) * (u[k] - v)
        end

        e_ant = e[k]; y_ant = y[k]

        if k < n
            ud = (k - d) >= 1 ? u[k-d] : m.u0
            y[k+1] = a * y[k] + (1 - a) * (m.y0 + m.K * (ud - m.u0))
        end
    end
    return (y = y, u = u, e = e)
end

"""
    indices_desempeno(t, y, r; banda = 0.02) -> (sobreimpulso, t_subida, t_estab, ess, IAE)

Calcula índices para un tramo con referencia constante `r` (escalar).
"""
function indices_desempeno(t::AbstractVector, y::AbstractVector, r::Real; banda::Real = 0.02)
    y0 = y[1]
    dy = r - y0
    abs(dy) < 1e-12 && return (sobreimpulso = 0.0, t_subida = 0.0, t_estab = 0.0,
                               ess = r - y[end], IAE = 0.0)

    pico = dy > 0 ? maximum(y) : minimum(y)
    sobreimpulso = 100 * (pico - r) / dy

    # tiempo de subida 10 % → 90 %
    f(p) = begin
        obj = y0 + p * dy
        idx = findfirst(k -> sign(dy) * (y[k] - obj) >= 0, eachindex(y))
        idx === nothing ? NaN : t[idx]
    end
    t_subida = f(0.9) - f(0.1)

    tol = banda * abs(dy)
    fuera = findall(k -> abs(y[k] - r) > tol, eachindex(y))
    t_estab = isempty(fuera) ? 0.0 : t[last(fuera)] - t[1]

    dt  = length(t) > 1 ? t[2] - t[1] : 1.0
    IAE = sum(abs.(r .- y)) * dt

    return (sobreimpulso = sobreimpulso, t_subida = t_subida, t_estab = t_estab,
            ess = r - y[end], IAE = IAE)
end

end # module
