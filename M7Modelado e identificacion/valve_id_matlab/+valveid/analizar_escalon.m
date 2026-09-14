function info = analizar_escalon(t, u, y, k_esc, ventana, n_pre, frac_ss)
%ANALIZAR_ESCALON  Extrae toda la informacion grafica de un escalon.
%
%   info = valveid.analizar_escalon(t, u, y, k_esc)
%   info = valveid.analizar_escalon(t, u, y, k_esc, ventana, n_pre, frac_ss)
%
%   ventana : ancho de la media movil usada para estimar la pendiente
%             (flujo ruidoso -> 9..15 ; posicion limpia -> 3..5).   [9]
%   n_pre   : muestras previas al escalon para el estacionario inicial. [20]
%   frac_ss : fraccion final del segmento usada como valor final.       [0.25]
%
%   Campos de info:
%     k_esc, k_fin      indices del segmento
%     t_esc             instante en que se aplica el escalon [s]
%     u0, u1, du        entrada antes/despues y su salto
%     y0, yinf, dy, K   estacionarios, variacion y ganancia K = dy/du
%     t_infl, y_infl, pendiente     punto de inflexion y pendiente maxima
%     t_corte_y0, t_corte_yinf      cortes de la recta tangente
%     t283, t632        tiempos al 28.3 % y 63.2 % (relativos al escalon)

    if nargin < 5 || isempty(ventana), ventana = 9;    end
    if nargin < 6 || isempty(n_pre),   n_pre   = 20;   end
    if nargin < 7 || isempty(frac_ss), frac_ss = 0.25; end

    t = t(:);  u = u(:);  y = y(:);
    [k_esc, k_fin] = valveid.segmento_escalon(u, k_esc);

    if k_esc < 2
        error('valveid:escalonSinPrevia', ...
              'El escalon debe tener al menos una muestra previa.');
    end

    % --- puntos de operacion ---------------------------------------------
    a_pre = max(1, k_esc - n_pre);
    y0    = mean(y(a_pre:k_esc-1));
    u0    = u(k_esc-1);
    u1    = u(k_esc);
    du    = u1 - u0;

    n_seg = k_fin - k_esc + 1;
    n_ss  = max(3, round(n_seg * frac_ss));
    yinf  = mean(y(k_fin-n_ss+1:k_fin));
    dy    = yinf - y0;
    K     = dy / du;

    % --- segmento suavizado (incluye la muestra previa al escalon) --------
    rango = (k_esc-1):k_fin;
    ts    = t(rango);
    ys    = valveid.media_movil(y(rango), ventana);
    t_esc = t(k_esc-1);                 % instante en que se aplica el escalon

    % --- punto de inflexion = maxima pendiente en el sentido del cambio ---
    dydt        = valveid.derivada(ts, ys);
    [~, i]      = max(dydt * sign(dy));
    pendiente   = dydt(i);
    t_infl      = ts(i);
    y_infl      = ys(i);

    % --- recta tangente:  y = y_infl + pendiente*(t - t_infl) -------------
    t_corte_y0   = t_infl + (y0   - y_infl) / pendiente;
    t_corte_yinf = t_infl + (yinf - y_infl) / pendiente;

    % --- tiempos caracteristicos (relativos al instante del escalon) ------
    t283 = tiempo_a_fraccion(ts, ys, y0, dy, 0.283) - t_esc;
    t632 = tiempo_a_fraccion(ts, ys, y0, dy, 0.632) - t_esc;

    info = struct('k_esc', k_esc, 'k_fin', k_fin, 't_esc', t_esc, ...
                  'u0', u0, 'u1', u1, 'du', du, ...
                  'y0', y0, 'yinf', yinf, 'dy', dy, 'K', K, ...
                  't_infl', t_infl, 'y_infl', y_infl, 'pendiente', pendiente, ...
                  't_corte_y0', t_corte_y0, 't_corte_yinf', t_corte_yinf, ...
                  't283', t283, 't632', t632, 'ventana', ventana);
end

% -------------------------------------------------------------------------
function tf = tiempo_a_fraccion(ts, ys, y0, dy, frac)
%  Primer cruce (interpolado linealmente) de ys con y0 + frac*dy.
    objetivo = y0 + frac * dy;
    s        = sign(dy);
    tf       = NaN;
    for k = 2:numel(ts)
        if s * (ys(k) - objetivo) >= 0
            ya = ys(k-1);  yb = ys(k);
            if yb == ya
                tf = ts(k);
            else
                tf = ts(k-1) + (objetivo - ya) / (yb - ya) * (ts(k) - ts(k-1));
            end
            return
        end
    end
end
