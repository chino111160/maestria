function ref = pf_referencia(theta, dt, marco)
% Referencia de "verdad" FUERA DE LINEA (no hay tacometro): se suaviza el angulo acumulado del encoder con un ajuste
% polinomial local (Savitzky-Golay, sin retardo porque usa datos de ambos lados) y se calcula la velocidad promedio de
% cada ventana como diferencia del angulo suavizado. No se puede usar en tiempo real porque necesita muestras futuras.
%   theta : angulo en los instantes de lectura, incluyendo el inicial (N+1 x 1) [rad]
%   dt    : duracion de cada ventana (N x 1 o escalar) [s]
%   ref   : velocidad promedio de cada ventana (N x 1) [rad/s]
    if nargin < 3, marco = 9; end                    % 9 muestras = 0.18 s con Ts = 20 ms
    theta = theta(:);
    try
        ths = sgolayfilt(theta, 2, marco);
    catch                                             % sin Signal Processing Toolbox: promedio movil centrado
        ths = movmean(theta, marco);
    end
    ref = diff(ths)./dt(:);
end
