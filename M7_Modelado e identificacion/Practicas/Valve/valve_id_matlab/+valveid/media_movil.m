function y = media_movil(x, w)
%MEDIA_MOVIL  Media movil centrada de ancho w (ventana recortada en los bordes).
%
%   y = valveid.media_movil(x, w)
%   Equivale a movmean(x, w) con 'Endpoints','shrink', pero sin depender de
%   la version de MATLAB.

    x = x(:);
    if w <= 1
        y = x;
        return
    end
    n = numel(x);
    y = zeros(n, 1);
    h = floor(w / 2);
    for k = 1:n
        a    = max(1, k - h);
        b    = min(n, k + h);
        y(k) = mean(x(a:b));
    end
end
