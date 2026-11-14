% PRACTICA 3 - Parte A: verificar LS y RLS con un sistema simulado (sin hardware)
% Sistema "de mentira" con respuesta conocida:   y(k) = 0.7 y(k-1) + 0.5 u(k-1) + ruido
% En la forma del manual:  y(k) + a1 y(k-1) = b1 u(k-1)   ->   a1 = -0.7,  b1 = 0.5
% Si LS y RLS encuentran a1 = -0.7 y b1 = 0.5, los algoritmos estan bien.
clear; clc; close all;
rng(1);                                   % semilla fija: los numeros salen iguales cada vez
carpetaFigs = fullfile(fileparts(mfilename('fullpath')), 'figs');
if ~exist(carpetaFigs, 'dir'), mkdir(carpetaFigs); end

a1 = -0.7;  b1 = 0.5;  N = 400;  sigma = 0.05;
u = idinput(N, 'prbs', [0 0.2], [-1 1]);  % PRBS entre -1 y 1
e = sigma*randn(N, 1);
y = zeros(N, 1);
for k = 2:N
    y(k) = -a1*y(k-1) + b1*u(k-1) + e(k);
end

[Phi, yv, k0] = arx_regresores(y, u, 1, 1, 1);

%% 1) LS por lotes
thLS = ls_por_lotes(Phi, yv);
fprintf('LS por lotes      : a1 = %7.4f   b1 = %7.4f   (verdad: %.2f, %.2f)\n', thLS(1), thLS(2), a1, b1);

%% 2) RLS con lambda = 1 y P0 grande
[thR, histR] = rls_recursivo(Phi, yv, 1, 1e4*eye(2), [0;0]);
fprintf('RLS lam=1 P0=1e4 : a1 = %7.4f   b1 = %7.4f   (diferencia con LS: %.1e)\n', thR(1), thR(2), norm(thR - thLS));

%% 3) Efecto de lambda (sistema CAMBIANTE: a los 200 muestras la ganancia b1 pasa de 0.5 a 0.8)
b1v = [0.5*ones(200,1); 0.8*ones(N-200,1)];
y2 = zeros(N,1);
for k = 2:N, y2(k) = -a1*y2(k-1) + b1v(k)*u(k-1) + e(k); end
[Phi2, yv2] = arx_regresores(y2, u, 1, 1, 1);
[~, h_l1 ] = rls_recursivo(Phi2, yv2, 1.00, 1e4*eye(2), [0;0]);
[~, h_l99] = rls_recursivo(Phi2, yv2, 0.99, 1e4*eye(2), [0;0]);
[~, h_l9 ] = rls_recursivo(Phi2, yv2, 0.90, 1e4*eye(2), [0;0]);
fprintf('\nSistema cambiante (b1: 0.5 -> 0.8 en k=200). b1 estimado al final / desviacion en los ultimos 100:\n');
fprintf('  lambda = 1.00 : %.3f / %.4f\n', h_l1(end,2),  std(h_l1(end-99:end,2)));
fprintf('  lambda = 0.99 : %.3f / %.4f\n', h_l99(end,2), std(h_l99(end-99:end,2)));
fprintf('  lambda = 0.90 : %.3f / %.4f\n', h_l9(end,2),  std(h_l9(end-99:end,2)));
% muestras que tarda en llegar al 90 % del cambio (a 0.5+0.9*0.3 = 0.77) despues de k=200
for q = 1:3
    hh = {h_l1, h_l99, h_l9}; nom = {'1.00','0.99','0.90'};
    idx = find(hh{q}(200:end,2) >= 0.77, 1);
    if isempty(idx), fprintf('  lambda = %s : nunca llega al 90 %% del cambio\n', nom{q});
    else,            fprintf('  lambda = %s : llega al 90 %% del cambio %d muestras despues\n', nom{q}, idx-1); end
end

%% 4) Efecto de P0 (sistema fijo, primeras 15 muestras)
[~, hP1 ] = rls_recursivo(Phi, yv, 1, 1e4*eye(2), [0;0]);
[~, hP2 ] = rls_recursivo(Phi, yv, 1, 1*eye(2),   [0;0]);
fprintf('\nEfecto de P0 (b1 estimado en las primeras muestras; verdad 0.5):\n');
fprintf('  k      P0=1e4*I    P0=1*I\n');
for k = [1 2 3 5 10 20 50]
    fprintf('  %2d     %7.4f    %7.4f\n', k, hP1(k,2), hP2(k,2));
end
[~, ~, K1a] = rls_recursivo(Phi, yv, 1, 1e4*eye(2), [0;0]);
[~, ~, K1b] = rls_recursivo(Phi, yv, 1, 1*eye(2),   [0;0]);
fprintf('  Ganancia K en la primera muestra: P0=1e4 -> [%.3f %.3f] ; P0=1 -> [%.3f %.3f]\n', K1a, K1b);

%% 5) Con ruido mas grande: LS contra la verdad (sesgo/varianza, Monte Carlo de 300 corridas)
ths = zeros(300, 2);
for m = 1:300
    em = sigma*randn(N,1);  ym = zeros(N,1);
    for k = 2:N, ym(k) = -a1*ym(k-1) + b1*u(k-1) + em(k); end
    [Pm, yvm] = arx_regresores(ym, u, 1, 1, 1);
    ths(m,:) = ls_por_lotes(Pm, yvm)';
end
fprintf('\nMonte Carlo 300 corridas (ruido blanco): a1 media %.4f desv %.4f ; b1 media %.4f desv %.4f\n', ...
    mean(ths(:,1)), std(ths(:,1)), mean(ths(:,2)), std(ths(:,2)));

%% Figuras
f = figure('Position', [100 100 900 360]);
subplot(1,2,1);
plot(k0:N, histR(:,1), 'LineWidth', 1.4); hold on; plot(k0:N, histR(:,2), 'LineWidth', 1.4);
yline(a1, '--k'); yline(b1, '--k'); grid on;
xlabel('muestra k'); ylabel('parametro estimado'); title('RLS en el sistema fijo');
legend('a_1 estimado', 'b_1 estimado', 'valor verdadero', 'Location', 'east');
subplot(1,2,2);
plot(h_l1(:,2), 'LineWidth', 1.3); hold on; plot(h_l99(:,2), 'LineWidth', 1.3); plot(h_l9(:,2), 'LineWidth', 1.3);
plot([1 200 200 N-1], [0.5 0.5 0.8 0.8], '--k'); grid on;
xlabel('muestra k'); ylabel('b_1 estimado'); title('Sistema cambiante: efecto de \lambda');
legend('\lambda = 1', '\lambda = 0.99', '\lambda = 0.9', 'verdad', 'Location', 'southeast');
exportgraphics(f, fullfile(carpetaFigs, 'p3_figA_rls_lambda.png'), 'Resolution', 200);

f = figure('Position', [100 100 450 330]);
plot(1:60, hP1(1:60,2), 'LineWidth', 1.4); hold on; plot(1:60, hP2(1:60,2), 'LineWidth', 1.4);
yline(b1, '--k'); grid on; xlabel('muestra k'); ylabel('b_1 estimado');
title('Efecto de P_0'); legend('P_0 = 10^4 I', 'P_0 = I', 'verdad', 'Location', 'southeast');
exportgraphics(f, fullfile(carpetaFigs, 'p3_figA_p0.png'), 'Resolution', 200);
