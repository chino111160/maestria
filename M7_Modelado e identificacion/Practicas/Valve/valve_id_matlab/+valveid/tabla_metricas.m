function T = tabla_metricas(modelos, y, u, Ts, y_init)
%TABLA_METRICAS  Imprime la comparacion de varios FOPDT contra la senal medida.
%
%   T = valveid.tabla_metricas({m1, m2, m3}, y, u, Ts)
%
%   modelos : cell array de modelos FOPDT
%   Devuelve una matriz [K tau theta rmse fit r2] por si la quieres exportar.

    if nargin < 4 || isempty(Ts),     Ts     = 1.0; end
    if nargin < 5,                    y_init = []; end

    T = zeros(numel(modelos), 6);

    fprintf('+--------------------+---------+---------+---------+--------+--------+--------+\n');
    fprintf('| Metodo             |    K    |  tau[s] | theta[s]|  RMSE  |  FIT %% |   R2   |\n');
    fprintf('+--------------------+---------+---------+---------+--------+--------+--------+\n');
    for i = 1:numel(modelos)
        m = modelos{i};
        if isempty(y_init), yi = m.y0; else, yi = y_init; end
        yh = valveid.simular(m, u, Ts, yi);
        r  = valveid.metricas(y, yh);
        fprintf('| %-18s | %7.4f | %7.3f | %7.3f | %6.4f | %6.2f | %6.4f |\n', ...
                m.metodo, m.K, m.tau, m.theta, r.rmse, r.fit, r.r2);
        T(i, :) = [m.K, m.tau, m.theta, r.rmse, r.fit, r.r2];
    end
    fprintf('+--------------------+---------+---------+---------+--------+--------+--------+\n');
end
