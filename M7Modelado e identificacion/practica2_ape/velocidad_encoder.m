function [w, tw] = velocidad_encoder(y, fs, ppr, ventana)
% Velocidad angular (rad/s) a partir de la senal del encoder (tren de pulsos) leida en ai1.
%   w = velocidad_encoder(y, fs, ppr)            -> velocidad media de todo el registro
%   [w,tw] = velocidad_encoder(y, fs, ppr, vent) -> serie de velocidad con ventanas de vent s
% Cuenta flancos de subida con un disparador de Schmitt (histeresis 40-60 % de la amplitud).
% Supuesto: el encoder entrega pulsos de amplitud > 1 V; ppr = pulsos por revolucion (36).
% Solo es valido si la frecuencia de pulsos es menor que fs/8 (verificar con p2_prueba_de_vida).
    y = y(:);
    amp = max(y) - min(y);
    e = false(size(y));
    if amp >= 1
        lo = min(y) + 0.4*amp;
        hi = min(y) + 0.6*amp;
        alto = y(1) > hi;
        for i = 2:numel(y)
            if ~alto && y(i) > hi
                alto = true;  e(i) = true;
            elseif alto && y(i) < lo
                alto = false;
            end
        end
    end
    if nargin < 4 || isempty(ventana)
        w  = sum(e) / (numel(y)/fs) * 2*pi/ppr;
        tw = numel(y) / (2*fs);
        return
    end
    nv  = round(ventana*fs);
    m   = floor(numel(y)/nv);
    cnt = sum(reshape(e(1:m*nv), nv, m), 1)';
    w   = cnt / ventana * 2*pi/ppr;
    tw  = ((0:m-1)' + 0.5) * ventana;
end
