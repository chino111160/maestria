% PROYECTO FINAL - MODELO DEL MOTOR: ANALISIS (no usa la myDAQ; lee pf_modelo_datos.mat de pf_modelo_adquisicion).
% 1) Curva estatica: velocidad en regimen permanente contra ciclo de trabajo (ganancia y no linealidad).
% 2) Modelo dinamico de primer orden ajustado por minimos cuadrados con la PRBS (experimento B):
%        y(k) = a*y(k-1) + b0*u(k) + b1*u(k-1) + c        y = pulsos/s,  u = ciclo de trabajo (0 a 1)
%    de donde  tau = -Ts/ln(a)  y  K = (b0+b1)/(1-a)  [pulsos/s por unidad de ciclo de trabajo].
%    El termino c absorbe el punto de operacion (el motor no es lineal en todo el rango).
% 3) Validacion con la PRBS independiente (experimento C): simulacion libre del modelo y comparacion con lo medido.
% 4) Residuos de prediccion a 1 paso: blancura (autocorrelacion, Ljung-Box) y correlacion cruzada con la entrada, en B y C.
% 5) Orden del modelo: 1.er contra 2.o orden con los mismos datos (RMSE, ajuste libre, AIC, blancura).
clear; clc; close all;
load('pf_modelo_datos.mat');
vel = @(c, t) diff(c) ./ diff(t);              % pulsos/s de cada muestra
vA = vel(cA, tA);  vB = vel(cB, tB);  vC = vel(cC, tC);
Ts = mean([diff(tB) diff(tC)]);
fprintf('Ts real: media %.4f s, desviacion %.4f s\n', Ts, std([diff(tB) diff(tC)]));

%% 1) Curva estatica
nsk = 15;                                      % muestras de acomodo que se descartan en cada escalon (0.75 s)
vm = zeros(size(nivA));  vs = vm;
for i = 1:numel(nivA)
    idx = (i-1)*nA + (nsk+1:nA);
    vm(i) = mean(vA(idx));  vs(i) = std(vA(idx));
end
fprintf('\nCurva estatica:\n  ciclo [%%]   pulsos/s   (desv. entre muestras)\n');
fprintf('   %5.0f     %7.0f     (%.0f)\n', [100*nivA; vm; vs]);
vest = interp1(nivA, vm, niveles);             % velocidad estatica en los niveles de la PRBS
Kest = (vest(2) - vest(1)) / diff(niveles);
fprintf('Pendiente estatica entre %.0f %% y %.0f %%: %.0f pulsos/s por unidad de ciclo\n', 100*niveles(1), 100*niveles(2), Kest);
fig_est = figure;  errorbar(100*nivA, vm, vs, 'o-', 'LineWidth', 1.2);  grid on;
xlabel('ciclo de trabajo [%]');  ylabel('pulsos/s');  title('Curva estatica del motor (sin freno)');

%% 2) Modelo dinamico (PRBS, experimento B)
k0 = 11;                                       % se descartan las primeras muestras (acomodo desde el barrido)
[theta, rmse1] = ajusta(vB, uB, k0);
a = theta(1);  b0 = theta(2);  b1 = theta(3);  c = theta(4);
K = (b0 + b1) / (1 - a);
if a > 0 && a < 1, tau = -Ts / log(a); else, tau = NaN; end
fprintf('\nModelo ajustado (Ts = %.4f s):\n  a = %.4f   b0 = %.2f   b1 = %.2f   c = %.1f\n', Ts, a, b0, b1, c);
fprintf('  constante de tiempo tau = %.3f s\n  ganancia dinamica K = %.0f pulsos/s por unidad de ciclo (estatica: %.0f)\n', tau, K, Kest);
fprintf('  error de prediccion a 1 paso (identificacion): RMSE = %.1f pulsos/s\n', rmse1);

save('pf_modelo_parametros.mat', 'a', 'b0', 'b1', 'c', 'K', 'tau', 'Ts', 'Tpwm', 'niveles', 'rmse1');   % lo usa el filtro de Kalman

%% 3) Validacion con los datos independientes (experimento C) y con los propios (B)
[yB, fitB, rmseB] = simula(theta, vB, uB, k0);
[yC, fitC, rmseC] = simula(theta, vC, uC, k0);
fprintf('\nSimulacion libre (el modelo no ve la velocidad medida):\n');
fprintf('  identificacion (B): ajuste %.1f %%, RMSE %.1f pulsos/s\n', fitB, rmseB);
fprintf('  validacion     (C): ajuste %.1f %%, RMSE %.1f pulsos/s\n', fitC, rmseC);
fig_val = figure;
subplot(2, 1, 1);  plot((0:numel(vB)-1)*Ts, vB, (k0-1:numel(vB)-1)*Ts, yB, 'LineWidth', 1);  grid on;
ylabel('pulsos/s');  title(sprintf('Identificacion (B): ajuste %.1f %%', fitB));  legend('medido', 'modelo');
subplot(2, 1, 2);  plot((0:numel(vC)-1)*Ts, vC, (k0-1:numel(vC)-1)*Ts, yC, 'LineWidth', 1);  grid on;
ylabel('pulsos/s');  xlabel('t [s]');  title(sprintf('Validacion con datos independientes (C): ajuste %.1f %%', fitC));  legend('medido', 'modelo');

%% 4) Residuos del modelo de 1.er orden (R2): blancura, independencia de la entrada
nl = 25;  Q95 = 2*gammaincinv(0.95, nl/2);     % limite chi-cuadrado al 95 % con nl grados de libertad
Yd = {vB, vC};  Ud = {uB, uC};  nom = {'identificacion (B)', 'validacion (C)'};
fprintf('\nResiduos de prediccion a 1 paso, modelo de 1.er orden (blancura: limite +-1.96/sqrt(N); Ljung-Box contra chi2(%d) 95 %% = %.1f):\n', nl, Q95);
RA = zeros(2, nl);  RX = zeros(2, nl+1);  E1 = cell(1, 2);
for i = 1:2
    y = Yd{i};  uu = Ud{i};  k = k0:numel(y);
    E1{i} = resid(theta, y, uu, k0);
    [RA(i, :), RX(i, :), nf, lb, nfx, lim] = diagnostico(E1{i}, uu(k), nl);
    fprintf('  %-20s N = %3d : r(1) = %5.2f ; %2d de %d retardos fuera de +-%.3f ; Ljung-Box %.1f (%s) ; correlacion cruzada con la entrada: %d de %d retardos fuera\n', ...
        nom{i}, numel(E1{i}), RA(i, 1), nf, nl, lim, lb, ternario(lb < Q95, 'blanco', 'NO blanco'), nfx, nl+1);
end
fprintf('  (la velocidad sale de diferencias de cuentas, asi que se espera r(1) < 0 y residuo no blanco; lo que importa para el modelo es que no haya correlacion con la entrada. La blancura que exige el Kalman se mide en su innovacion, que usa el angulo)\n');

%% 5) Orden del modelo: 1.er contra 2.o orden con los mismos datos (A1)
th2 = ajusta2(vB, uB, k0);
E2 = {resid2(th2, vB, uB, k0), resid2(th2, vC, uC, k0)};
[~, fit2B, rm2B] = simula2(th2, vB, uB, k0);
[~, fit2C, rm2C] = simula2(th2, vC, uC, k0);
NB = numel(E1{1});
aic = @(e, p) numel(e)*log(mean(e.^2)) + 2*p;
[~, ~, nf1, lb1] = diagnostico(E1{1}, uB(k0:numel(vB)), nl);
[~, ~, nf2, lb2] = diagnostico(E2{1}, uB(k0:numel(vB)), nl);
p2 = roots([1 -th2(1) -th2(2)]);
fprintf('\nComparacion de ordenes (ajustados en B, evaluados en B y C):\n');
fprintf('  modelo      parametros  RMSE 1 paso B/C [pulsos/s]  ajuste libre B/C [%%]   AIC (B)   retardos fuera (B)  Ljung-Box (B)\n');
fprintf('  1.er orden  %5d       %6.1f / %6.1f             %5.1f / %5.1f      %8.1f   %9d           %6.1f\n', 4, rmse1, sqrt(mean(E1{2}.^2)), fitB, fitC, aic(E1{1}, 4), nf1, lb1);
fprintf('  2.o orden   %5d       %6.1f / %6.1f             %5.1f / %5.1f      %8.1f   %9d           %6.1f\n', 6, sqrt(mean(E2{1}.^2)), sqrt(mean(E2{2}.^2)), fit2B, fit2C, aic(E2{1}, 6), nf2, lb2);
fprintf('  polos del 2.o orden: %s ; polo del 1.er orden: %.4f\n', mat2str(round(p2.', 4)), a);

figure;
subplot(3, 1, 1);  stem(1:nl, RA(1, :), 'filled');  hold on;  yline([-1 1]*1.96/sqrt(numel(E1{1})), '--r');  grid on;
ylabel('autocorr.');  title('Residuos a 1 paso, 1.er orden: identificacion (B)');
subplot(3, 1, 2);  stem(1:nl, RA(2, :), 'filled');  hold on;  yline([-1 1]*1.96/sqrt(numel(E1{2})), '--r');  grid on;
ylabel('autocorr.');  title('Residuos a 1 paso, 1.er orden: validacion (C)');
subplot(3, 1, 3);  stem(0:nl, RX(2, :), 'filled');  hold on;  yline([-1 1]*1.96/sqrt(numel(E1{2})), '--r');  grid on;
ylabel('correl. cruzada');  xlabel('retardo [muestras]');  title('Residuo (C) contra entrada');
if ~exist('figs_modelo', 'dir'), mkdir('figs_modelo'); end
exportgraphics(fig_est, fullfile('figs_modelo', 'fig_curva_estatica.png'), 'Resolution', 200);
exportgraphics(fig_val, fullfile('figs_modelo', 'fig_modelo_validacion.png'), 'Resolution', 200);
exportgraphics(gcf, fullfile('figs_modelo', 'fig_residuos_identificacion.png'), 'Resolution', 150);

function e = resid(theta, y, u, k0)
    % Residuo de prediccion a 1 paso del modelo de 1.er orden con los parametros theta.
    k = k0:numel(y);
    Phi = [y(k-1)', u(k)', u(k-1)', ones(numel(k), 1)];
    e = (y(k)' - Phi*theta)';
end

function theta = ajusta2(y, u, k0)
    % Minimos cuadrados de y(k) = a1 y(k-1) + a2 y(k-2) + b0 u(k) + b1 u(k-1) + b2 u(k-2) + c
    k = k0:numel(y);
    Phi = [y(k-1)', y(k-2)', u(k)', u(k-1)', u(k-2)', ones(numel(k), 1)];
    theta = Phi \ y(k)';
end

function e = resid2(theta, y, u, k0)
    k = k0:numel(y);
    Phi = [y(k-1)', y(k-2)', u(k)', u(k-1)', u(k-2)', ones(numel(k), 1)];
    e = (y(k)' - Phi*theta)';
end

function [ys, fit, rmse] = simula2(theta, y, u, k0)
    % Simulacion libre del modelo de 2.o orden (parte de las dos velocidades medidas anteriores a k0).
    k = k0:numel(y);
    ys = zeros(1, numel(k));  p1 = y(k0-1);  p2 = y(k0-2);
    for i = 1:numel(k)
        pn = theta(1)*p1 + theta(2)*p2 + theta(3)*u(k(i)) + theta(4)*u(k(i)-1) + theta(5)*u(k(i)-2) + theta(6);
        ys(i) = pn;  p2 = p1;  p1 = pn;
    end
    ym = y(k);
    rmse = sqrt(mean((ym - ys).^2));
    fit = 100 * (1 - norm(ym - ys) / norm(ym - mean(ym)));
end

function [r, rx, nf, lb, nfx, lim] = diagnostico(e, u, nl)
    % Autocorrelacion de los residuos (retardos 1..nl), correlacion cruzada residuo-entrada (retardos 0..nl),
    % cuantos retardos salen de +-1.96/sqrt(N) y estadistico de Ljung-Box.
    e = e(:) - mean(e);  u = u(:) - mean(u);  N = numel(e);
    r = zeros(1, nl);  rx = zeros(1, nl+1);
    for l = 1:nl, r(l) = sum(e(1:N-l) .* e(1+l:N)) / sum(e.^2); end
    for l = 0:nl, rx(l+1) = sum(e(1+l:N) .* u(1:N-l)) / sqrt(sum(e.^2) * sum(u.^2)); end
    lim = 1.96/sqrt(N);
    nf = sum(abs(r) > lim);  nfx = sum(abs(rx) > lim);
    lb = N*(N+2) * sum(r.^2 ./ (N - (1:nl)));
end

function s = ternario(c, a, b)
    if c, s = a; else, s = b; end
end

function [theta, rmse] = ajusta(y, u, k0)
    % Minimos cuadrados de y(k) = a y(k-1) + b0 u(k) + b1 u(k-1) + c
    k = k0:numel(y);
    Phi = [y(k-1)', u(k)', u(k-1)', ones(numel(k), 1)];
    theta = Phi \ y(k)';
    rmse = sqrt(mean((y(k)' - Phi*theta).^2));
end

function [ys, fit, rmse] = simula(theta, y, u, k0)
    % Simulacion libre: parte de la velocidad medida en k0-1 y solo usa la entrada u.
    a = theta(1);  b0 = theta(2);  b1 = theta(3);  c = theta(4);
    k = k0:numel(y);
    ys = zeros(1, numel(k));  prev = y(k0-1);
    for i = 1:numel(k)
        prev = a*prev + b0*u(k(i)) + b1*u(k(i)-1) + c;
        ys(i) = prev;
    end
    ym = y(k);
    rmse = sqrt(mean((ym - ys).^2));
    fit = 100 * (1 - norm(ym - ys) / norm(ym - mean(ym)));
end
