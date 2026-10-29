%% Actividad no. 2 - Estimacion de modelos parametricos lineales (Least squares algorithm)
% Fuente: 03_parametricModeling.pdf, slides 26-27/56
%
% Sistema "real" (no lineal, desconocido para el estimador):
%   y0 = tan(u0 * 0.9 * pi/2)
% Modelo de aproximacion, lineal EN LOS PARAMETROS theta_i:
%   yhat(t) = sum_{i=0}^{n} theta_i * u0^i(t)
% Se estima theta por minimos cuadrados para distintos valores de n
% y se valida con la senal de error.

clear; clc; close all;
if ~exist('figs', 'dir'), mkdir('figs'); end

%% Paso 1: senal de entrada y salida real
N  = 100;
u0 = linspace(0, 1, N)';        % N x 1
y0 = tan(u0 * 0.9 * pi/2);      % salida real, N x 1

%% Paso 2-5: ajuste por minimos cuadrados para los n resaltados en la diapositiva de solucion
n_highlight = [2 3 5];
results = struct('n', {}, 'theta', {}, 'yhat', {}, 'e', {}, 'ecm', {});

for k = 1:numel(n_highlight)
    n = n_highlight(k);
    [theta_hat, y_hat, e, ecm] = fitPolyLS(u0, y0, n);
    results(k).n     = n;
    results(k).theta = theta_hat;
    results(k).yhat  = y_hat;
    results(k).e     = e;
    results(k).ecm   = ecm;

    fprintf('n = %d\n', n);
    fprintf('  theta = %s\n', mat2str(theta_hat', 4));
    fprintf('  ECM   = %.6g\n\n', ecm);
end

%% Figura 1: y0 vs yhat para cada n (reproduce la diapositiva 27/56)
figure('Position', [100 100 1200 380]);
for k = 1:numel(n_highlight)
    subplot(1, numel(n_highlight), k);
    plot(u0, y0, 'b-', 'LineWidth', 1.5); hold on;
    plot(u0, results(k).yhat, 'r--', 'LineWidth', 1.5);
    xlabel('u_0'); ylabel('y');
    title(sprintf('Estimaci\\''on del modelo n = %d', results(k).n), 'Interpreter', 'latex');
    legend('y_0 (real)', '$\hat{y}$', 'Interpreter', 'latex', 'Location', 'northwest');
    grid on;
end
sgtitle('Actividad 2: ajuste polinomial por m\''inimos cuadrados', 'Interpreter', 'latex');
exportgraphics(gcf, fullfile('figs', 'actividad2_ajuste_matlab.png'), 'Resolution', 150);

%% Figura 2: senal de error e(t) = y0(t) - yhat(t) para cada n
figure('Position', [100 100 1200 380]);
for k = 1:numel(n_highlight)
    subplot(1, numel(n_highlight), k);
    plot(u0, results(k).e, 'k-', 'LineWidth', 1.2);
    xlabel('u_0'); ylabel('e(t) = y_0 - yhat');
    title(sprintf('Error, n = %d (ECM = %.3g)', results(k).n, results(k).ecm));
    grid on; yline(0, 'r:');
end
sgtitle('Actividad 2: señal de error por orden del modelo');
exportgraphics(gcf, fullfile('figs', 'actividad2_error_matlab.png'), 'Resolution', 150);

%% Figura 3: ECM vs n (barrido mas amplio, muestra la convergencia)
n_sweep = 1:8;
ecm_sweep = zeros(size(n_sweep));
for k = 1:numel(n_sweep)
    [~, ~, ~, ecm_sweep(k)] = fitPolyLS(u0, y0, n_sweep(k));
end

figure('Position', [100 100 600 420]);
semilogy(n_sweep, ecm_sweep, 'o-', 'LineWidth', 1.5, 'MarkerFaceColor', 'b');
xlabel('orden del modelo n'); ylabel('ECM (escala log)');
title('Actividad 2: convergencia del ECM al aumentar n');
grid on;
exportgraphics(gcf, fullfile('figs', 'actividad2_ecm_vs_n_matlab.png'), 'Resolution', 150);

fprintf('Barrido n = 1..8, ECM:\n');
for k = 1:numel(n_sweep)
    fprintf('  n = %d -> ECM = %.6g\n', n_sweep(k), ecm_sweep(k));
end

%% Guardar resultados numericos
save('actividad2_resultados_matlab.mat', 'u0', 'y0', 'results', 'n_sweep', 'ecm_sweep');

%% ------------------------------------------------------------------
function [theta_hat, y_hat, e, ecm] = fitPolyLS(u0, y0, n)
% Ajusta yhat(t) = sum_{i=0}^n theta_i * u0^i(t) por minimos cuadrados.
% Phi es la matriz de regresores N x (n+1): columnas [u0^0 ... u0^n]
Phi = u0 .^ (0:n);              % broadcasting implicito
theta_hat = Phi \ y0;            % minimos cuadrados via mldivide (QR), no inv()
y_hat = Phi * theta_hat;
e = y0 - y_hat;
ecm = mean(e.^2);
end
