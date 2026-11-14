% PRACTICA 4 APE - Avance del proyecto: modelo en espacio de estados y filtro de Kalman sobre datos propios
% Datos: valvula de la Tarea 2 (la misma de la Practica 3): entrada u = voltaje de control [V], salidas
% x = posicion [rad] y q = flujo [l/min], Ts = 1 s, 501 muestras. Se usa el ARX de la Practica 3
% (posicion [1 1 2], flujo [1 1 6]), se pasa a espacio de estados (los retardos se vuelven estados),
% se comprueba controlabilidad/observabilidad y se filtra la salida con un filtro de Kalman.
% Si el equipo del proyecto define otro dataset, cambiar solo la seccion "Datos".
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');
if ~exist(figs, 'dir'), mkdir(figs); end
p3 = fullfile(carpeta, '..', 'practica3_ape');  addpath(p3);   % arx_regresores, ls_por_lotes, ajuste_fit

%% Datos
Mv = readmatrix(fullfile(p3, 'valveProp.csv'));
u = Mv(:,1);  q = Mv(:,2);  x = Mv(:,3);  N = numel(u);  Ts = 1;
ne = round(0.7*N);                                 % 70 % para ajustar, 30 % para validar
salidas = {'Posicion x (rad)', x, 2; 'Flujo q (l/min)', q, 6};
f = figure('Position', [100 100 900 650]);
fprintf('Valvula: N = %d, Ts = %g s, ajuste = %d muestras, validacion = %d muestras\n', N, Ts, ne, N - ne);
for s = 1:2
    nombre = salidas{s,1};  y = salidas{s,2};  nk = salidas{s,3};
    mu = mean(u(1:ne));  my = mean(y(1:ne));       % promedios solo de los datos de ajuste
    ue = u(1:ne) - mu;  ye = y(1:ne) - my;  uv = u(ne+1:end) - mu;  yv = y(ne+1:end) - my;
    [Phi, yy] = arx_regresores(ye, ue, 1, 1, nk);
    th = Phi \ yy;                                  % ARX [1 1 nk] por minimos cuadrados (Practica 3)

    % ARX -> espacio de estados: los nk-1 retardos de la entrada pasan a ser estados
    sys = absorbDelay(ss(tf(th(2), [1 th(1)], Ts, 'InputDelay', nk-1)));
    [G, H, C, D] = ssdata(sys);  n = size(G,1);
    fprintf('\n--- %s: ARX [1 1 %d]  ->  espacio de estados de %d estados ---\n', nombre, nk, n);
    fprintf('a1 = %.4f, b1 = %.4f ; polos de G: %s\n', th(1), th(2), mat2str(sort(eig(G)).', 3));
    fprintf('rank(ctrb) = %d / %d   rank(obsv) = %d / %d   (valores singulares minimos: %.2g y %.2g)\n', ...
        rank(ctrb(G,H)), n, rank(obsv(G,C)), n, min(svd(ctrb(G,H))), min(svd(obsv(G,C))));

    % R del ruido de medicion (por diferencias, en los datos de ajuste) y Q = q*I sintonizada con la innovacion
    R = var(diff(ye))/2;
    qs = 10.^(-8:0.25:2);
    v = arrayfun(@(qq) mean(nis_kalman(G,H,C,D,qq*eye(n),R,ue,ye)), qs);
    [~, iq] = min(abs(v - 1));  qk = qs(iq);  Q = qk*eye(n);
    fprintf('R = %.5f (desv %.4f) ; q = %.3g (innovacion normalizada media %.2f)\n', R, sqrt(R), qk, v(iq));

    % filtro sobre la validacion
    [~, yk] = kalman_ss(G, H, C, D, Q, R, uv, yv);
    [Pv, yvv] = arx_regresores(yv, uv, 1, 1, nk);
    fprintf('Validacion (30 %% final): desv. medicion - Kalman = %.4f ; ruido por diferencias: medicion = %.4f, Kalman = %.4f\n', ...
        std(yv - yk), std(diff(yv))/sqrt(2), std(diff(yk))/sqrt(2));
    fprintf('  residuo del ARX a 1 paso = %.4f\n', std(yvv - Pv*th));

    subplot(2,1,s);
    tv = (ne+1:N)';
    plot(tv, yv + my, '.', 'Color', [0.65 0.65 0.65]); hold on;
    plot(tv, yk + my, 'r', 'LineWidth', 1.5); grid on;
    ylabel(nombre); xlim([ne+1 N]);
    legend('medicion', sprintf('Kalman (%d estados)', n), 'Location', 'best');
    if s == 1, title('Filtro de Kalman sobre la valvula (30 % final de los datos)'); else, xlabel('muestra k (Ts = 1 s)'); end
end
exportgraphics(f, fullfile(figs, 'p4_figC_valvula.png'), 'Resolution', 200);

function v = nis_kalman(G, H, C, D, Q, R, u, y)
    [~, ~, ~, v] = kalman_ss(G, H, C, D, Q, R, u, y);
    v = v(20:end);
end
