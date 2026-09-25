function y = simular(m, u, Ts, y_init)
%SIMULAR  Simula un FOPDT con la entrada real u (discretizacion exacta, ZOH).
%
%   y = valveid.simular(m, u)
%   y = valveid.simular(m, u, Ts, y_init)
%
%       a = exp(-Ts/tau),   d = round(theta/Ts)
%       y(k+1) = a*y(k) + (1-a)*( y0 + K*(u(k-d) - u0) )

    if nargin < 3 || isempty(Ts),     Ts     = 1.0;  end
    if nargin < 4 || isempty(y_init), y_init = m.y0; end

    u = u(:);
    n = numel(u);
    a = exp(-Ts / m.tau);
    d = round(m.theta / Ts);

    y    = zeros(n, 1);
    y(1) = y_init;
    for k = 1:n-1
        if k - d >= 1
            ud = u(k-d);
        else
            ud = m.u0;              % antes del registro se asume el valor inicial
        end
        y(k+1) = a*y(k) + (1-a)*(m.y0 + m.K*(ud - m.u0));
    end
end
