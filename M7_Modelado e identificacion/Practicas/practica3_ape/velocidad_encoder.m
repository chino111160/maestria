function [w, tw] = velocidad_encoder(y, fs, ppr, ventana)
% Velocidad angular (rad/s) a partir de la senal del encoder (tren de pulsos) leida en ai1.
%   w = velocidad_encoder(y, fs, ppr)            -> velocidad media de todo el registro
%   [w,tw] = velocidad_encoder(y, fs, ppr, vent) -> serie de velocidad con ventanas de vent s
% Cuenta flancos de subida con un disparador de Schmitt (histeresis 40-60 % de la amplitud),
% calculado POR VENTANA y no sobre todo el registro de una sola vez: en registros largos
% (p.ej. el escalon de p2_respuesta_escalon, 5 s) la linea de base puede derivar varios
% cientos de mV por el transitorio de arranque del motor, mucho mas que la amplitud del
% pulso (~0.1-0.3 V en este EPC); un umbral unico sobre toda la senal pierde casi todos los
% flancos, y un filtro pasa-altos sobre todo el registro puede meter ringing. Cada ventana
% es corta (decenas de ms) frente a esa deriva, asi que dentro de ella la linea de base es
% practicamente constante y el umbral local es confiable.
% ppr = pulsos por revolucion (36). Solo valido si la frecuencia de pulsos es menor que fs/8
% (verificar con p2_prueba_de_vida).
    y = y(:);
    if nargin < 4 || isempty(ventana)
        nv = numel(y);
    else
        nv = round(ventana*fs);
    end
    m   = max(1, floor(numel(y)/nv));
    cnt = zeros(m,1);
    for k = 1:m
        cnt(k) = contarFlancos(y((k-1)*nv+1 : k*nv));
    end
    if nargin < 4 || isempty(ventana)
        w  = cnt(1) / (numel(y)/fs) * 2*pi/ppr;
        tw = numel(y) / (2*fs);
        return
    end
    w  = cnt / ventana * 2*pi/ppr;
    tw = ((0:m-1)' + 0.5) * ventana;
end

function n = contarFlancos(y)
% Cuenta flancos de subida en un segmento corto (umbral local, no global).
    amp = max(y) - min(y);
    n = 0;
    if amp < 0.05, return; end
    lo = min(y) + 0.4*amp;
    hi = min(y) + 0.6*amp;
    alto = y(1) > hi;
    for i = 2:numel(y)
        if ~alto && y(i) > hi
            alto = true;  n = n + 1;
        elseif alto && y(i) < lo
            alto = false;
        end
    end
end
