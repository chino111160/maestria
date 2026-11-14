% PRACTICA 3 APE - Avance del proyecto: modelo parametrico (ARX) ajustado con LS y RLS sobre datos propios
% Datos: valvula de la Tarea 2 (Assignment no. 2/matlab/data/valveProp.csv): entrada u = voltaje de control [V],
% salidas q = flujo [l/min] y x = posicion [rad], Ts = 1 s, 501 muestras.
% Si el equipo del proyecto define otro dataset, cambiar solo la seccion "Datos".
% Retardos puros de la Tarea 2 (item 3): posicion d = 1, flujo d = 5  ->  nk = d + 1 en la notacion de ARX.
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));
carpetaFigs = fullfile(carpeta, 'figs');  if ~exist(carpetaFigs, 'dir'), mkdir(carpetaFigs); end

%% Datos
arch = fullfile(carpeta, 'valveProp.csv');
if ~exist(arch, 'file'), arch = fullfile(carpeta, '..', 'Assignment no. 2', 'matlab', 'data', 'valveProp.csv'); end
M = readmatrix(arch);
u = M(:,1);  q = M(:,2);  x = M(:,3);  N = numel(u);  Ts = 1;
ne = round(0.7*N);                                % 70 % para ajustar, 30 % para validar
salidas = {'Posicion x (rad)', x, 1; 'Flujo q (l/min)', q, 5};
fprintf('Valvula: N = %d, Ts = %g s, ajuste = %d muestras, validacion = %d muestras\n', N, Ts, ne, N - ne);
f = figure('Position', [100 100 760 520]);
for s = 1:2
    nombre = salidas{s,1};  y = salidas{s,2};  d = salidas{s,3};  nk = d + 1;
    % promedios SOLO de los datos de ajuste (nada de la validacion entra al ajuste)
    mu = mean(u(1:ne));  my = mean(y(1:ne));
    ue = u(1:ne) - mu;  ye = y(1:ne) - my;  uv = u(ne+1:end) - mu;  yv_ = y(ne+1:end) - my;
    [Phi, yy, k0] = arx_regresores(ye, ue, 1, 1, nk);
    th = ls_por_lotes(Phi, yy);
    [thR, hR] = rls_recursivo(Phi, yy, 0.98, 1e3*eye(2), [0;0]);
    [thR1] = rls_recursivo(Phi, yy, 1.00, 1e3*eye(2), [0;0]);
    yfr = simular_arx(th, uv, yv_(1:k0-1), 1, 1, nk);   % simulacion libre en la validacion
    [Pv, yvv] = arx_regresores(yv_, uv, 1, 1, nk);
    fitLibre = ajuste_fit(yv_(k0:end), yfr(k0:end));
    fit1 = ajuste_fit(yvv, Pv*th);
    zE = iddata(ye, ue, Ts);  zV = iddata(yv_, uv, Ts);
    mt = arx(zE, [1 1 nk]);  [~, fitTb] = compare(zV, mt);
    polo = -th(1);  tauM = -Ts/log(polo);  gDC = th(2)/(1 + th(1));
    fprintf('\n--- %s ARX [1 1 %d] ---\n', nombre, nk);
    fprintf('LS : a1 = %8.5f  b1 = %8.5f   | RLS(1): %8.5f %8.5f (dif %.1e) | RLS(0.98): %8.5f %8.5f\n', th, thR1, norm(thR1 - th), thR);
    fprintf('Polo = %.4f, tau = %.2f s, ganancia DC = %.4f (unidades de salida por V)\n', polo, tauM, gDC);
    fprintf('Validacion: FIT simulacion libre = %.2f %% (compare %.2f %%), FIT 1 paso = %.2f %%\n', fitLibre, fitTb(1), fit1);
    rv = yvv - Pv*th;  lim = 1.96/sqrt(numel(rv));
    ac = zeros(20,1);  r0 = rv - mean(rv);
    for j = 1:20, ac(j) = sum(r0(1:end-j).*r0(1+j:end))/sum(r0.^2); end
    fprintf('Residuo de validacion: desv = %.4f ; autocorrelacion fuera de +-%.3f: %d de 20 retardos\n', std(rv), lim, sum(abs(ac) > lim));
    subplot(2,1,s);
    tv = (ne+1:N)';
    plot(tv, y(ne+1:end), 'Color', [0.2 0.2 0.2], 'LineWidth', 1.2); hold on;
    plot(tv, yfr + my, 'Color', [0.85 0.2 0.1], 'LineWidth', 1.2); grid on;
    ylabel(nombre); xlim([ne+1 N]);
    legend('medido', sprintf('ARX [1 1 %d] (FIT %.1f %%)', nk, fitLibre), 'Location', 'best');
    if s == 1, title('Validacion en el 30 % final de los datos de la valvula'); else, xlabel('muestra k (Ts = 1 s)'); end
end
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig7_valvula.png'), 'Resolution', 200);
