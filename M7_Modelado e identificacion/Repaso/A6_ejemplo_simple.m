%% Repaso M7 - Bloque A6: validacion de un modelo (examen con datos nuevos + analisis de residuos)
% 1) Se divide el registro: 70 % para estimar ("estudiar") y 30 % para validar ("el examen").
% 2) Se mide el FIT en ambos conjuntos.
% 3) Se miran los residuos (lo que el modelo NO explico): deben parecer ruido.
% Modelos de la posicion de la valvula:
%   A: 1er orden             x(k) = a1 x(k-1) + b u(k-2) + c
%   B: sin velocidad         x(k) = a1 x(k-1) + b1 u(k-1) + b2 u(k-2) + c
%   C: 2do orden (completo)  x(k) = a1 x(k-1) + a2 x(k-2) + b1 u(k-1) + b2 u(k-2) + c
% No necesita ningun toolbox.

clear; clc; close all

ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Valve', 'valve_id_matlab', 'data', 'valveProp.csv');
M = readmatrix(ruta);
u = M(:,1);  x = M(:,3);  N = numel(u);
Ne = 350;                                  % datos para estimar: 1..350  (validacion: 351..501)
L = 20;                                    % rezagos que se miran en los residuos

modelos = {'A: 1er orden', [1], [2]; ...
           'B: sin velocidad', [1], [1 2]; ...
           'C: 2do orden', [1 2], [1 2]};

fprintf('Estimacion: 1..%d   Validacion: %d..%d   (Q critico = 31.41, banda = +-%.3f)\n\n', Ne, Ne+1, N, 1.96/sqrt(N-Ne));
fprintf('%-18s FIT est.(sim/pred)  FIT val.(sim/pred)  rho(1)   Q     fuera de banda\n', 'Modelo');
R = cell(1,3);
for m = 1:3
    ylags = modelos{m,2};  ulags = modelos{m,3};
    km = max([ylags ulags]) + 1;
    re = (km:Ne)';  rv = (Ne+1:N)';
    th = regresores(x,u,ylags,ulags,re) \ x(re);                  % se estima SOLO con los datos de estimacion
    pe = regresores(x,u,ylags,ulags,re) * th;                     % prediccion a un paso (estimacion)
    pv = regresores(x,u,ylags,ulags,rv) * th;                     % prediccion a un paso (validacion)
    se = simular(th,x,u,ylags,ulags,re);                          % simulacion libre (estimacion)
    sv = simular(th,x,u,ylags,ulags,rv);                          % simulacion libre (validacion)
    e  = x(rv) - pv;                                              % residuos de validacion
    [rho, Q, fuera] = prueba_blancura(e, L);
    fit = @(y, yh) 100 * (1 - norm(y - yh) / norm(y - mean(y)));
    fprintf('%-18s   %5.1f / %5.1f       %5.1f / %5.1f     %5.2f  %6.1f   %2d de %d\n', modelos{m,1}, ...
            fit(x(re), se), fit(x(re), pe), fit(x(rv), sv), fit(x(rv), pv), rho(1), Q, fuera, L);
    R{m} = struct('rho', rho, 'sv', sv, 'fv', fit(x(rv), sv));
end

%% Figura: residuos del modelo A y del C, y la simulacion en validacion
band = 1.96 / sqrt(N-Ne);
figure('Position', [100 100 1000 650]);
nom = {'A: 1er orden', 'C: 2do orden'};  idx = [1 3];
for i = 1:2
    subplot(2,2,i); stem(1:L, R{idx(i)}.rho, 'filled'); hold on; grid on
    yline(band, 'r--'); yline(-band, 'r--'); ylim([-1 1]); xlabel('rezago \tau');
    title(['Autocorrelacion de los residuos - ' nom{i}]);
    subplot(2,2,2+i); plot(Ne+1:N, x(Ne+1:N), 'k', Ne+1:N, R{idx(i)}.sv, 'r--', 'LineWidth', 1.4); grid on
    title(sprintf('Validacion (simulacion libre), FIT = %.1f %%', R{idx(i)}.fv)); xlabel('k [s]');
end

%% ---------------------- funciones locales ------------------------------
function Phi = regresores(x, u, ylags, ulags, rows)
Phi = zeros(numel(rows), numel(ylags) + numel(ulags) + 1);
for i = 1:numel(ylags), Phi(:,i) = x(rows - ylags(i)); end
for i = 1:numel(ulags), Phi(:, numel(ylags)+i) = u(rows - ulags(i)); end
Phi(:,end) = 1;
end

function yh = simular(th, x, u, ylags, ulags, rows)
yy = x;                                    % antes del tramo, los datos medidos
for k = rows(:)'
    s = th(end);
    for i = 1:numel(ylags), s = s + th(i) * yy(k - ylags(i)); end
    for i = 1:numel(ulags), s = s + th(numel(ylags)+i) * u(k - ulags(i)); end
    yy(k) = s;                             % dentro del tramo, sus propios resultados
end
yh = yy(rows);
end

function [rho, Q, fuera] = prueba_blancura(e, L)
n = numel(e);  e = e - mean(e);  rho = zeros(L,1);
for k = 1:L, rho(k) = sum(e(1+k:end) .* e(1:end-k)) / sum(e.^2); end
Q = n*(n+2) * sum(rho.^2 ./ (n - (1:L)'));               % estadistico de Ljung-Box
fuera = sum(abs(rho) > 1.96/sqrt(n));
end
