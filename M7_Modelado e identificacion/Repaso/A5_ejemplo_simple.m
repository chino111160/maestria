%% Repaso M7 - Bloque A5: modelo ARX de la valvula por minimos cuadrados (Assignment no. 2)
% Receta:  x(k) = a1*x(k-1) + b1*u(k-2) + c      (posicion de la valvula; retardo d = 1)
% Pasos: armar Phi -> theta = Phi\x -> simular -> medir con el FIT -> version recursiva (RLS).
% No necesita ningun toolbox.

clear; clc; close all

%% 1) Cargar los datos
ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Valve', 'valve_id_matlab', 'data', 'valveProp.csv');
M = readmatrix(ruta);
u = M(:,1);  x = M(:,3);          % voltaje (entrada) y posicion (salida)
N = numel(u);

%% 2) Armar la matriz Phi: una fila por instante k = 3..N
k = (3:N)';
Phi = [x(k-1), u(k-2), ones(numel(k),1)];      % [x(k-1)  u(k-2)  1]
Y   = x(k);
theta = Phi \ Y;                                % <- minimos cuadrados
fprintf('1) Phi tiene %d filas y %d columnas\n', size(Phi,1), size(Phi,2));
fprintf('   primera fila de Phi = %s\n', mat2str(Phi(1,:), 7));
fprintf('2) theta = [a1 b1 c] = %s\n\n', mat2str(theta', 5));

fit = @(y, yh) 100 * (1 - norm(y - yh) / norm(y - mean(y)));

%% 3) Prediccion a un paso: Phi*theta (usa la posicion MEDIDA del segundo anterior)
ypred = Phi * theta;
fprintf('3) FIT prediccion a un paso = %.1f %%\n', fit(Y, ypred));

%% 4) Simulacion libre: la salida se calcula con sus PROPIOS resultados anteriores
a1 = theta(1);  b1 = theta(2);  c = theta(3);
ysim = zeros(N,1);
for j = 1:N
    if j == 1, yprev = x(1); else, yprev = ysim(j-1); end
    ysim(j) = a1*yprev + b1*u(max(j-2,1)) + c;
end
fprintf('4) FIT simulacion libre     = %.1f %%\n\n', fit(x, ysim));

%% 5) Sintesis: ¿que hace la valvula con un escalon de 5 V (partiendo del reposo a 2 V)?
yss = (b1*2 + c) / (1 - a1);                   % posicion de reposo con 2 V
ys = yss * ones(150,1);
us = [2; 2; 5*ones(148,1)];                    % 2 V antes, luego 5 V
for j = 3:150
    ys(j) = a1*ys(j-1) + b1*us(j-2) + c;
end
fprintf('5) Escalon de 5 V: reposo inicial %.4f rad -> valor final %.4f rad\n', yss, ys(end));
fprintf('   (formula: (b1*5 + c)/(1 - a1) = %.4f)\n\n', (b1*5 + c)/(1 - a1));

%% 6) Minimos cuadrados RECURSIVOS: la misma estimacion, dato por dato
[th_rls, hist] = rls(x, u, 1.0);
fprintf('6) RLS (lambda = 1): theta final = %s\n', mat2str(th_rls', 5));
fprintf('   tras 10 datos: %s,  tras 100: %s\n', mat2str(hist(10,:), 3), mat2str(hist(100,:), 3));
th_olv = rls(x, u, 0.98);
fprintf('   RLS con olvido (lambda = 0.98): theta final = %s\n', mat2str(th_olv', 5));

%% Figura
figure('Position', [100 100 1050 420]);
subplot(1,2,1); plot(1:N, x, 'k', 1:N, ysim, 'r--', 3:N, ypred, 'b', 'LineWidth', 1.1); grid on
legend('medido', 'simulacion libre', 'prediccion 1 paso', 'Location', 'southeast');
title(sprintf('FIT: simulacion %.0f %%, prediccion %.0f %%', fit(x, ysim), fit(Y, ypred))); xlabel('k [s]');
subplot(1,2,2); plot(3:N, hist, 'LineWidth', 1.4); hold on; grid on
yline(theta(1), ':'); yline(theta(2), ':'); yline(theta(3), ':');
ylim([-1.2 1.6]); legend('a1', 'b1', 'c'); title('RLS: los parametros se van afinando'); xlabel('k [s]');

%% ---------------------- funcion local ----------------------------------
function [th, hist] = rls(x, u, lambda)
N = numel(x);  th = zeros(3,1);  P = 1e6 * eye(3);  hist = zeros(N-2, 3);
for k = 3:N
    phi = [x(k-1); u(k-2); 1];
    G  = P*phi / (lambda + phi'*P*phi);       % cuanto corregir
    th = th + G*(x(k) - phi'*th);             % nuevo = viejo + ganancia * error de prediccion
    P  = (P - G*phi'*P) / lambda;
    hist(k-2,:) = th';
end
end
