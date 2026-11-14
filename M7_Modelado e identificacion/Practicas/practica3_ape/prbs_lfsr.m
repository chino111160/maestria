function s = prbs_lfsr(N, orden, tap2, semilla, retencion)
% Secuencia PRBS (pseudo-aleatoria binaria) con un registro de desplazamiento (LFSR).
%   s = prbs_lfsr(N, orden, tap2, semilla, retencion)  ->  vector de N valores +1 / -1
%   orden     : numero de bits del registro (10 -> periodo de 2^10-1 = 1023 muestras)
%   tap2      : segunda toma de realimentacion (con orden 10: tap2 = 7 o tap2 = 3 dan secuencias maximas)
%   semilla   : estado inicial del registro (entero entre 1 y 2^orden-1): cambiar la semilla o tap2
%               da otra secuencia, util para el conjunto de validacion independiente
%   retencion : cuantas muestras dura cada bit (1 = la senal puede cambiar en cada muestra)
% Equivalente a idinput(N,'prbs') del manual, pero sin toolbox y sin aviso por longitud.
    if nargin < 5, retencion = 1; end
    if nargin < 4, semilla = 1; end
    reg = double(dec2bin(semilla, orden) - '0');
    nb  = ceil(N/retencion);
    bits = zeros(nb, 1);
    for k = 1:nb
        bits(k) = reg(orden);
        fb  = xor(reg(orden), reg(tap2));
        reg = [double(fb), reg(1:orden-1)];
    end
    s = repelem(2*bits - 1, retencion);
    s = s(1:N);
end
