%% Assignment no. 2 (item 4) - Minimos cuadrados RECURSIVOS (RLS) sobre el dataset de la valvula
% Mismo modelo ARX del item 3 (primer orden, con termino constante):
%       y_k = a1*y_{k-1} + b1*u_{k-1-d} + c
% LS (item 3): usa los 501 datos de golpe.   RLS: actualiza el estimado con cada dato nuevo.
%   Cada paso:   K = P*phi / (lambda + phi'*P*phi)
%                theta = theta + K*(y_k - phi'*theta)      (se corrige con el error de prediccion)
%                P = (P - K*phi'*P) / lambda
%   lambda = 1: recuerda todos los datos por igual (debe terminar igual que LS)
%   lambda < 1: "olvida" los datos viejos (sigue cambios del sistema, pero el estimado es mas nervioso)
% Solo MATLAB base. Datos: data/valveProp.csv (u [V], flujo q [l/min], posicion x [rad], Ts = 1 s).

clear; clc; close all
aqui = fileparts(mfilename('fullpath'));
if ~exist(fullfile(aqui,'figs'),'dir'), mkdir(fullfile(aqui,'figs')); end

M = readmatrix(fullfile(aqui,'data','valveProp.csv'));
u = M(:,1);  q = M(:,2);  x = M(:,3);  N = numel(u);
sal = struct('nombre',{'Posicion x','Flujo q'}, 'y',{x,q}, 'd',{1,5});   % retardos elegidos en el item 3
lambdas = [1 0.98];
P0 = 1e3;                                                                % incertidumbre inicial grande: "no se nada"

figure('Position',[60 40 1250 700]);
figure('Position',[80 60 1100 600]);
resumen = zeros(2,2);
fprintf('%-12s %-8s %-9s %-9s %-9s | %-9s %-9s %-9s | %s\n', 'salida', 'lambda', 'a1', 'b1', 'c', 'dif a1', 'dif b1', 'dif c', 'RMS error 1 paso');
for s = 1:2
    y = sal(s).y;  d = sal(s).d;
    km = d + 2;  rows = km:N;                         % primera fila con todos los regresores disponibles (na = nb = 1)
    Phi = [y(rows-1), u(rows-1-d), ones(numel(rows),1)];  Y = y(rows);
    th_ls = Phi \ Y;                                  % LS de lote (item 3, modelo B)
    fprintf('%-12s %-8s %-9.5f %-9.5f %-9.5f | LS de lote con los %d datos\n', sal(s).nombre, 'LS', th_ls, numel(Y));
    for L = 1:numel(lambdas)
        [TH, E] = rls(Phi, Y, lambdas(L), P0);
        thF = TH(end,:)';
        fprintf('%-12s %-8g %-9.5f %-9.5f %-9.5f | %-9.1e %-9.1e %-9.1e | %.4f\n', sal(s).nombre, lambdas(L), thF, abs(thF - th_ls), sqrt(mean(E.^2)));
        % cuando el estimado queda a menos del 10 % del de LS (si lo logra)
        rel = vecnorm(TH - th_ls', 2, 2) / norm(th_ls);
        kk = find(rel > 0.10, 1, 'last');  if isempty(kk), kk = 0; end
        fprintf('             el estimado queda dentro del 10 %% del de LS desde la muestra %d (t = %d s)\n', kk+1, rows(1) + kk);
        T_all{s,L} = TH;  E_all{s,L} = E;
    end
    fprintf('\n');
    % figura 1: trayectoria de cada parametro
    figure(1);
    nombresP = {'a_1', 'b_1', 'c'};
    for j = 1:3
        subplot(2,3,(s-1)*3+j); hold on; grid on
        plot(rows, T_all{s,1}(:,j), 'b', 'LineWidth', 1.6);
        plot(rows, T_all{s,2}(:,j), 'r', 'LineWidth', 1.2);
        yline(th_ls(j), 'k--', 'LineWidth', 1.2);
        title(sprintf('%s: %s', sal(s).nombre, nombresP{j})); xlabel('muestra k');
        if s == 1 && j == 1, legend('RLS \lambda = 1', 'RLS \lambda = 0.98', 'LS de lote', 'Location', 'southeast'); end
        % el recuadro inicial (primeros pasos) tiene valores extremos: se limita el eje
        yl = th_ls(j) + [-1 1]*max(0.5*abs(th_ls(j)), 0.05);  ylim(yl);
    end
    % figura 2: error de prediccion a un paso
    figure(2);
    subplot(2,1,s); hold on; grid on
    plot(rows, E_all{s,1}, 'b'); plot(rows, E_all{s,2}, 'r');
    ylabel(sprintf('error 1 paso (%s)', sal(s).nombre)); xlabel('muestra k');
    if s == 1, legend('\lambda = 1', '\lambda = 0.98'); title('Error de prediccion a un paso del RLS'); end
    ylim([-1 1]*0.5*max(abs(Y - mean(Y))));
end
figure(1); exportgraphics(gcf, fullfile(aqui,'figs','a2_rls_parametros_matlab.png'), 'Resolution', 150);
figure(2); exportgraphics(gcf, fullfile(aqui,'figs','a2_rls_error_matlab.png'), 'Resolution', 150);

%% Comprobacion: con lambda = 1 y P0 muy grande, RLS reproduce a LS (diferencia -> 0 al crecer P0)
fprintf('Diferencia RLS(lambda=1) - LS en la posicion segun P0:\n');
y = sal(1).y; d = sal(1).d; rows = (d+2):N;
Phi = [y(rows-1), u(rows-1-d), ones(numel(rows),1)];  Y = y(rows);  th_ls = Phi\Y;
for P0t = [1 1e2 1e4 1e6]
    TH = rls(Phi, Y, 1, P0t);  fprintf('  P0 = %-8g  max |dif| = %.2e\n', P0t, max(abs(TH(end,:)' - th_ls)));
end
save(fullfile(aqui,'assignment2_rls_resultados_matlab.mat'), 'T_all', 'E_all');

%% ---------------------- funcion local ------------------------------
function [TH, E] = rls(Phi, Y, lambda, P0)
% RLS con factor de olvido. TH(k,:) = estimado despues del dato k;  E(k) = error de prediccion a un paso ANTES de corregir.
n = size(Phi,2);  N = size(Phi,1);
th = zeros(n,1);  P = P0*eye(n);  TH = zeros(N,n);  E = zeros(N,1);
for k = 1:N
    phi = Phi(k,:)';
    E(k) = Y(k) - phi'*th;
    K = P*phi / (lambda + phi'*P*phi);
    th = th + K*E(k);
    P = (P - K*phi'*P) / lambda;
    TH(k,:) = th';
end
end
