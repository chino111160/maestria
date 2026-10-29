function sim = simular_lazo_cerrado(m, c, r, Ts, umin, umax, N, deriv_medicion)
%SIMULAR_LAZO_CERRADO  Lazo cerrado discreto FOPDT + PID con anti-windup.
%
%   sim = valveid.simular_lazo_cerrado(m, c, r)
%   sim = valveid.simular_lazo_cerrado(m, c, r, Ts, umin, umax, N, deriv_medicion)
%
%     m  : modelo FOPDT de la planta
%     c  : parametros PID (valveid.sintonizar)
%     r  : referencia de la variable controlada, en unidades ABSOLUTAS
%     Ts : periodo de muestreo [s]                                    [1]
%     umin, umax : limites fisicos del actuador [V]                   [0, 10]
%     N  : factor del filtro derivativo (Tf = Td/N)                   [10]
%     deriv_medicion : true -> derivada sobre la medida (sin "kick")  [true]
%
%   Ley de control implementada:
%
%     e(k) = r(k) - y(k)
%     D(k) = ( Tf*D(k-1) - Kc*Td*(y(k)-y(k-1)) ) / (Tf + Ts)
%     v(k) = u0 + Kc*e(k) + I(k-1) + D(k)                (sin saturar)
%     u(k) = sat( v(k), umin, umax )
%     I(k) = I(k-1) + Kc*Ts/Ti*e(k) + (Ts/Tt)*( u(k) - v(k) )   <- anti-windup
%
%   Devuelve sim.y (salida), sim.u (voltaje aplicado) y sim.e (error).

    if nargin < 4 || isempty(Ts),   Ts   = 1.0;  end
    if nargin < 5 || isempty(umin), umin = 0.0;  end
    if nargin < 6 || isempty(umax), umax = 10.0; end
    if nargin < 7 || isempty(N),    N    = 10.0; end
    if nargin < 8 || isempty(deriv_medicion), deriv_medicion = true; end

    r = r(:);
    n = numel(r);
    a = exp(-Ts / m.tau);
    d = round(m.theta / Ts);

    if c.Td > 0
        Tf = c.Td / N;
        Tt = sqrt(max(c.Ti * c.Td, eps));     % constante de back-calculation
    else
        Tf = 0;
        Tt = c.Ti;
    end

    y = zeros(n, 1);   u = zeros(n, 1);   e = zeros(n, 1);
    y(1) = m.y0;

    I = 0;  D = 0;  e_ant = 0;  y_ant = y(1);

    for k = 1:n
        e(k) = r(k) - y(k);

        % --- termino derivativo filtrado ---
        if c.Td > 0
            if deriv_medicion
                inc = -(y(k) - y_ant);
            else
                inc =  (e(k) - e_ant);
            end
            D = (Tf*D + c.Kc*c.Td*inc) / (Tf + Ts);
        else
            D = 0;
        end

        v    = m.u0 + c.Kc*e(k) + I + D;          % salida del PID sin saturar
        u(k) = min(max(v, umin), umax);           % actuador saturado

        % --- integrador con anti-windup (back-calculation) ---
        if c.Ti > 0
            I = I + c.Kc*Ts/c.Ti*e(k) + (Ts/Tt)*(u(k) - v);
        end

        e_ant = e(k);   y_ant = y(k);

        % --- planta ---
        if k < n
            if k - d >= 1
                ud = u(k-d);
            else
                ud = m.u0;
            end
            y(k+1) = a*y(k) + (1-a)*(m.y0 + m.K*(ud - m.u0));
        end
    end

    sim = struct('y', y, 'u', u, 'e', e);
end
