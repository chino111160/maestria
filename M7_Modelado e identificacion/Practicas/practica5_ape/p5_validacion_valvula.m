% PRACTICA 5 APE - Parte A y Reto: validacion estadistica del modelo del proyecto final (valvula de control)
% Corre SIN el equipo. Datos: valveProp.csv (u = voltaje de control [V], q = flujo [l/min], x = posicion [rad],
% Ts = 1 s, 501 muestras), los mismos de la Tarea 2 y de las Practicas 3 y 4.
% Parte A: ajuste en identificacion (70 %) contra validacion (30 %) y blancura de los residuos (autocorrelacion y
%          prueba de Ljung-Box) del modelo ARX de las practicas anteriores.
% Reto   : comparacion de estructuras (ARX de varios ordenes, ARMAX, OE) y eleccion por parsimonia.
% Genera figs/p5_figA_residuos.png, p5_figA_validacion.png, p5_figR_estructuras.png
% Necesita System Identification Toolbox (arx, armax, oe, compare, resid, aic).
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');
if ~exist(figs, 'dir'), mkdir(figs); end
p3 = fullfile(carpeta, '..', 'practica3_ape');

%% Datos
Mv = readmatrix(fullfile(p3, 'valveProp.csv'));
u = Mv(:,1);  Ts = 1;  N = numel(u);  ne = round(0.7*N);
salidas = {'Flujo q (l/min)', Mv(:,2), 6; 'Posicion x (rad)', Mv(:,3), 2};      % nombre, senal, nk (retardo de las practicas 3 y 4)
L = 20;  chi2crit = 31.4104;                                                    % chi2inv(0.95, 20)
fprintf('Valvula: N = %d, identificacion = 1..%d (%d), validacion = %d..%d (%d)\n', N, ne, ne, ne+1, N, N-ne);
fprintf('Banda de blancura al 95 %% = +-%.3f ; limite de Ljung-Box (20 retardos) = %.2f\n\n', 1.96/sqrt(N-ne), chi2crit);

fA = figure('Position', [100 100 950 650]);  fV = figure('Position', [100 100 950 650]);
R = struct();
for s = 1:2
    nombre = salidas{s,1};  y = salidas{s,2};  nk = salidas{s,3};
    mu = mean(u(1:ne));  my = mean(y(1:ne));                                   % promedios solo de identificacion
    zE = iddata(y(1:ne) - my,     u(1:ne) - mu,     Ts);
    zV = iddata(y(ne+1:end) - my, u(ne+1:end) - mu, Ts);

    %% Parte A: el modelo ARX [1 1 nk] de las practicas 3 y 4
    m = arx(zE, [1 1 nk]);
    [~, fE]  = compare(zE, m, Inf);   [~, fV_] = compare(zV, m, Inf);          % simulacion libre
    [~, fE1] = compare(zE, m, 1);     [~, fV1] = compare(zV, m, 1);            % prediccion a un paso
    e = resid(zV, m).OutputData;      e = e(:) - mean(e);
    [r, Qlb, exc] = blancura(e, L);   band = 1.96/sqrt(numel(e));
    eE = resid(zE, m).OutputData;     [rE, QlbE, excE] = blancura(eE(:) - mean(eE), L);
    fprintf('=== %s: ARX [1 1 %d] ===\n', nombre, nk);
    fprintf('FIT identificacion: simulacion %.2f %%, un paso %.2f %% | validacion: simulacion %.2f %%, un paso %.2f %%\n', fE, fE1, fV_, fV1);
    fprintf('Brecha simulacion (ident. - valid.) = %.2f puntos ; un paso = %.2f puntos\n', fE - fV_, fE1 - fV1);
    fprintf('Residuos de validacion: desv = %.4f ; Ljung-Box Q = %.1f (limite %.1f) ; retardos fuera de banda %d de %d ; rho(1) = %.3f\n', std(e), Qlb, chi2crit, exc, L, r(1));
    fprintf('Residuos de identificacion: Q = %.1f ; fuera de banda %d de %d ; rho(1) = %.3f\n\n', QlbE, excE, L, rE(1));
    R(s).fit = [fE fE1 fV_ fV1];  R(s).Q = Qlb;  R(s).rho1 = r(1);

    figure(fA); subplot(2,1,s);
    stem(1:L, r, 'filled'); hold on; yline(band, 'r--'); yline(-band, 'r--'); grid on; ylim([-0.5 1]);
    title(sprintf('%s, ARX [1 1 %d]: autocorrelacion de los residuos (validacion), Q = %.1f', nombre, nk, Qlb));
    xlabel('retardo \tau'); ylabel('\rho(\tau)');

    figure(fV); subplot(2,1,s);
    tv = (ne+1:N)';  ys = sim(m, zV.InputData);
    plot(tv, y(ne+1:end), 'k', 'LineWidth', 1.1); hold on; plot(tv, ys + my, 'r', 'LineWidth', 1.3); grid on;
    ylabel(nombre); xlim([ne+1 N]);
    legend('medido', sprintf('ARX [1 1 %d] (FIT %.1f %%)', nk, fV_), 'Location', 'best');
    if s == 1, title('Validacion con el 30 % final de los datos'); else, xlabel('muestra k (Ts = 1 s)'); end

    %% Reto: comparacion de estructuras (se ajustan con identificacion, se evaluan en validacion)
    est = {sprintf('ARX [1 1 %d]', nk),    @() arx(zE, [1 1 nk]);
           sprintf('ARX [2 2 %d]', nk),    @() arx(zE, [2 2 nk]);
           sprintf('ARX [3 3 %d]', nk),    @() arx(zE, [3 3 nk]);
           sprintf('ARMAX [1 1 1 %d]', nk), @() armax(zE, [1 1 1 nk]);
           sprintf('ARMAX [2 2 1 %d]', nk), @() armax(zE, [2 2 1 nk]);
           sprintf('OE [1 1 %d]', nk),     @() oe(zE, [1 1 nk]);
           sprintf('OE [2 2 %d]', nk),     @() oe(zE, [2 2 nk])};
    fprintf('--- Reto, %s: estructuras (ident. 1..%d, valid. %d..%d) ---\n', nombre, ne, ne+1, N);
    fprintf('%-17s %3s | FIT ident | FIT valid (sim) | FIT valid (1 paso) |  Q_LB  fuera | rho(1) |   AIC\n', 'estructura', 'p');
    T = zeros(size(est,1), 8);
    for j = 1:size(est,1)
        mj = est{j,2}();
        np = nparams(mj);
        [~, a] = compare(zE, mj, Inf);  [~, b] = compare(zV, mj, Inf);  [~, c] = compare(zV, mj, 1);
        ej = resid(zV, mj).OutputData;  ej = ej(:) - mean(ej);  [rj, Qj, xj] = blancura(ej, L);
        ai = aic(mj);
        T(j,:) = [np a b c Qj xj ai rj(1)];
        fprintf('%-17s %3d |  %6.2f   |     %6.2f      |       %6.2f       | %6.1f  %3d  | %+.3f | %8.3f\n', est{j,1}, T(j,1:6), T(j,8), T(j,7));
    end
    fprintf('\n');
    R(s).T = T;  R(s).nombres = est(:,1);
end
exportgraphics(fA, fullfile(figs, 'p5_figA_residuos.png'),    'Resolution', 150);
exportgraphics(fV, fullfile(figs, 'p5_figA_validacion.png'),  'Resolution', 150);

% figura del Reto: FIT de identificacion y de validacion contra el numero de parametros
fR = figure('Position', [100 100 950 420]);
for s = 1:2
    subplot(1,2,s); T = R(s).T;  nm = R(s).nombres;
    bar(categorical(nm, nm), [T(:,2) T(:,3)]); grid on; ylim([min(0, min(T(:,3))-5) 100]);
    ylabel('FIT en simulacion (%)'); title(salidas{s,1}); legend('identificacion', 'validacion', 'Location', 'northoutside', 'Orientation', 'horizontal');
    xtickangle(30);
end
exportgraphics(fR, fullfile(figs, 'p5_figR_estructuras.png'), 'Resolution', 150);
save(fullfile(carpeta, 'p5_resultados_valvula.mat'), 'R');

%% funciones
function [r, Q, exc] = blancura(e, L)
% autocorrelacion normalizada de los residuos, estadistico de Ljung-Box y retardos fuera de +-1.96/sqrt(N)
    n = numel(e);  r0 = sum(e.^2);  r = zeros(L,1);
    for k = 1:L, r(k) = sum(e(1+k:end).*e(1:end-k))/r0; end
    Q = n*(n+2)*sum(r.^2./(n-(1:L)'));
    exc = sum(abs(r) > 1.96/sqrt(n));
end
