function [w, uAl, delta] = p3_alinear(y, u, fsAdq, ppr, Ts, delta)
% Alinea la lectura del encoder (senal cruda y) con la entrada u y devuelve la velocidad por ventanas
% de Ts junto con la parte de u que le corresponde: w(m) y uAl(m) son del MISMO instante.
%
% Problema: la myDAQ no sincroniza la salida ao0 con la lectura ai1 (aviso "Channels ... not
% synchronized"); la lectura arranca delta muestras DESPUES de que arranca la salida, asi que la muestra
% i de y ocurre en el instante i+delta de la salida. Se corrige empezando a contar en una muestra s tal
% que s+delta sea multiplo de la ventana, y emparejando la ventana m de lectura con la ventana m+dwin de u
% (las primeras dwin ventanas de u se descartan: la lectura aun no habia empezado).
%
%   [w, uAl, delta] = p3_alinear(y, u, fsAdq, ppr, Ts)          estima delta
%   [w, uAl]        = p3_alinear(y, u, fsAdq, ppr, Ts, delta)   usa un delta dado (en muestras)
% delta se estima con un ARX [1 2 0] sobre los mismos datos: se calcula el error de prediccion a un paso
% para cada desfase de -1 a 8 ventanas y se toma el centro de la meseta de desfases casi igual de buenos
% (dentro del 3 % del minimo). Con el desfase correcto, u(k) explica w(k).
    y = double(y(:));  u = u(:);  nV = round(Ts*fsAdq);
    if nargin < 6 || isempty(delta)
        cand = -nV:20:8*nV;                                  % de -1 a 8 ventanas, paso de 1 ms
        err  = barrido(y, u, nV, fsAdq, ppr, Ts, cand);
        ok   = err <= 1.03*min(err);                         % meseta: desfases casi igual de buenos
        delta = round(mean(cand(ok)));                       % centro de la meseta
    end
    [w, uAl] = emparejar(y, u, nV, fsAdq, ppr, Ts, delta);
end

function [w, uAl] = emparejar(y, u, nV, fsAdq, ppr, Ts, delta)
    s    = mod(-delta, nV);                    % muestra inicial (0 <= s < nV)
    dwin = (delta + s)/nV;                     % ventanas de u que se descartan (puede ser <= 0)
    N    = numel(u);
    % la ventana m de lectura corresponde a la ventana m+dwin de u: se usan solo las m con ambas
    m1   = max(1, 1 - dwin);
    m2   = min(N - dwin, floor((numel(y) - s)/nV));
    w    = velocidad_encoder(y(s + (m1-1)*nV + 1 : s + m2*nV), fsAdq, ppr, Ts);
    w    = w(:);
    uAl  = u(m1 + dwin : m2 + dwin);
    uAl  = uAl(:);
end

function err = barrido(y, u, nV, fsAdq, ppr, Ts, cand)
% error de prediccion a un paso (relativo a la varianza de w) de un ARX [1 2 0] para cada desfase
    err = inf(size(cand));
    for q = 1:numel(cand)
        [wq, uq] = emparejar(y, u, nV, fsAdq, ppr, Ts, cand(q));
        if numel(wq) < 0.8*numel(u), continue; end
        wq = wq - mean(wq);  uq = uq - mean(uq);
        [Ph, yy] = arx_regresores(wq, uq, 1, 2, 0);
        th = Ph \ yy;
        err(q) = sum((yy - Ph*th).^2)/sum(wq.^2);
    end
end
