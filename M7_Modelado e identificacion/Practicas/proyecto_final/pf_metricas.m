function R = pf_metricas(ref, E, nombres, F, skip, imprimir)
% Metricas de evaluacion del estimador (requisito R7 de la guia).
%   ref     : velocidad de referencia (N x 1)             E : estimaciones de la velocidad, una por columna (N x K)
%   nombres : nombre de cada columna de E                F : salida de kf_offline (innovacion nu, S)
%   skip    : muestras iniciales que se descartan (transitorio de arranque)
% R.rmse, R.emax (por estimador) ; R.nis (media, limites chi2 al 95 %) ; R.lb (Ljung-Box, 20 retardos) ; ...
    if nargin < 6, imprimir = true; end
    j = (skip+1):size(E,1);  N = numel(j);
    R.nombres = nombres;
    for k = 1:size(E,2)
        e = E(j,k) - ref(j);
        R.rmse(k) = sqrt(mean(e.^2));  R.emax(k) = max(abs(e));
    end
    % consistencia: NIS promedio dentro del intervalo de confianza del 95 % de chi2(N)/N (1 salida)
    R.nisMedia = mean(F.nis(j));
    R.nisLim   = [2*gammaincinv(0.025, N/2)/N, 2*gammaincinv(0.975, N/2)/N];
    % blancura de la innovacion (Ljung-Box con 20 retardos, limite chi2 = 31.41) y media cero
    e = F.nu(j) - mean(F.nu(j));  L = 20;  r = zeros(L,1);  r0 = sum(e.^2);
    for k = 1:L, r(k) = sum(e(1+k:end).*e(1:end-k))/r0; end
    R.acf = r;  R.lbQ = N*(N+2)*sum(r.^2./(N-(1:L)'));  R.lbLim = 31.41;
    R.fuera = sum(abs(r) > 1.96/sqrt(N));  R.banda = 1.96/sqrt(N);
    R.mediaInnov = mean(F.nu(j));  R.tInnov = mean(F.nu(j))/(std(F.nu(j))/sqrt(N));
    R.N = N;
    if imprimir
        fprintf('  %-34s %10s %10s\n', 'estimador', 'RMSE rad/s', 'max |e|');
        for k = 1:size(E,2), fprintf('  %-34s %10.2f %10.2f\n', nombres{k}, R.rmse(k), R.emax(k)); end
        fprintf('  NIS medio = %.3f  (intervalo 95 %%: %.3f a %.3f -> %s)\n', R.nisMedia, R.nisLim, ...
            ternario(R.nisMedia >= R.nisLim(1) && R.nisMedia <= R.nisLim(2), 'dentro', 'FUERA'));
        fprintf('  innovacion: media = %+.2f rad/s (t = %+.2f) ; Ljung-Box Q = %.1f (limite %.2f -> %s) ; %d de %d retardos fuera de +-%.3f\n', ...
            R.mediaInnov, R.tInnov, R.lbQ, R.lbLim, ternario(R.lbQ < R.lbLim, 'blanca', 'NO blanca'), R.fuera, L, R.banda);
    end
end

function s = ternario(c, a, b)
    if c, s = a; else, s = b; end
end
