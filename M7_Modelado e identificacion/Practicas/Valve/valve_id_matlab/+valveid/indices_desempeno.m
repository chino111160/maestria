function ind = indices_desempeno(t, y, r, banda)
%INDICES_DESEMPENO  Sobreimpulso, tiempo de subida, ts(2 %), ess e IAE.
%
%   ind = valveid.indices_desempeno(t, y, r)
%   ind = valveid.indices_desempeno(t, y, r, banda)
%
%   Se aplica a un tramo con referencia constante r (escalar).
%   banda es la tolerancia del tiempo de establecimiento (0.02 = 2 %).

    if nargin < 4 || isempty(banda), banda = 0.02; end

    t = t(:);  y = y(:);
    y0 = y(1);
    dy = r - y0;

    if abs(dy) < 1e-12
        ind = struct('sobreimpulso', 0, 't_subida', 0, 't_estab', 0, ...
                     'ess', r - y(end), 'IAE', 0);
        return
    end

    if dy > 0, pico = max(y); else, pico = min(y); end
    sobreimpulso = 100 * (pico - r) / dy;

    t10 = primer_cruce(t, y, y0 + 0.10*dy, sign(dy));
    t90 = primer_cruce(t, y, y0 + 0.90*dy, sign(dy));
    t_subida = t90 - t10;

    tol   = banda * abs(dy);
    fuera = find(abs(y - r) > tol);
    if isempty(fuera)
        t_estab = 0;
    else
        t_estab = t(fuera(end)) - t(1);
    end

    if numel(t) > 1, dt = t(2) - t(1); else, dt = 1; end
    IAE = sum(abs(r - y)) * dt;

    ind = struct('sobreimpulso', sobreimpulso, 't_subida', t_subida, ...
                 't_estab', t_estab, 'ess', r - y(end), 'IAE', IAE);
end

% -------------------------------------------------------------------------
function tc = primer_cruce(t, y, objetivo, s)
    idx = find(s * (y - objetivo) >= 0, 1, 'first');
    if isempty(idx), tc = NaN; else, tc = t(idx); end
end
