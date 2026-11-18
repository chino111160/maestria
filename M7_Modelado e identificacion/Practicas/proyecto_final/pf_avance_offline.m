% PROYECTO FINAL (plataforma A, motor DC) - AVANCE: filtro de Kalman AUMENTADO fuera de linea sobre datos REALES ya registrados
% Datos: Practica 4 (2 V constantes y escalon 2->3 V) y Practica 5 (PRBS fresca). NO hay freno en estos registros, asi que
% aqui solo se comprueba el modelo aumentado, su observabilidad, R y Q, y la comparacion con otros estimadores.
% La estimacion de la carga (freno) se evalua con el escenario en linea (pf_escenario_en_linea + pf_analisis_escenario).
% Corre SIN el equipo. Necesita System Identification, Control System y (opcional) Signal Processing Toolbox.
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');  if ~exist(figs, 'dir'), mkdir(figs); end
p3 = fullfile(carpeta, '..', 'practica3_ape');  p4 = fullfile(carpeta, '..', 'practica4_ape');  p5 = fullfile(carpeta, '..', 'practica5_ape');
addpath(p3, p4);
R4 = load(fullfile(p4, 'epc_p4_kalman.mat'));  F5 = load(fullfile(p5, 'epc_p5_fresco.mat'));  P4 = load(fullfile(p4, 'p4_resultados.mat'));
Mo = p4_modelo_motor();  delta = Mo.delta;  Ts = Mo.Ts;
[wC, uC] = p3_alinear(R4.yC, R4.uC, R4.fsAdq, R4.ppr, R4.Ts, delta);
[wS, uS] = p3_alinear(R4.yS, R4.uS, R4.fsAdq, R4.ppr, R4.Ts, delta);
[wF, uF] = p3_alinear(F5.yF, F5.uF, F5.fsAdq, F5.ppr, F5.Ts, delta);

%% R (ruido de medicion) a partir del registro a velocidad constante (2 V) y comparacion con la cuantizacion teorica
w2V = mean(wC(10:end));  R = var(diff(wC(10:end)))/2;
q1 = 2*pi/36/Ts;                                         % un pulso por ventana (rad/s)
fprintf('R medida = %.2f (rad/s)^2 (desv %.2f) ; cuantizacion teorica q^2/12 = %.2f (desv %.2f) ; w a 2 V = %.1f rad/s\n', R, sqrt(R), q1^2/12, q1/sqrt(12), w2V);
fprintf('  La medida es %.1f veces la teorica: ademas de redondear, el numero de pulsos por ventana cambia por pequenas variaciones reales de velocidad y por la\n  fase del encoder respecto a la ventana.\n', R/(q1^2/12));

%% Modelo aumentado y observabilidad
qx = P4.q;  qd = 1e-3;
A = pf_modelo_aumentado(R, qx, qd, 1);
fprintf('\nModelo aumentado: n+1 = %d estados ; rango de la matriz de observabilidad = %d ; ganancia estatica del modelo = %.1f rad/s por V (!= 0)\n', A.n+1, A.rangoObs, A.gananciaEstatica);
fprintf('  Ganancia de Kalman en regimen (qd = %.0e): K = [%.3f %.3f %.4f] ; polos del filtro = %s\n', qd, A.Kss, mat2str(A.polosKF.', 3));
Ana = A;  Ana.Ga = A.G;  Ana.Ha = A.H;  Ana.Ca = A.C;  Ana.Da = A.D;  Ana.Q = qx*eye(A.n);  Ana.P0 = eye(A.n);  % KF sin aumentar (Practica 4)

%% Registros: (variaciones respecto a u0 = 2 V y a la velocidad de cada registro)
reg(1) = struct('nombre', 'Escalon 2->3 V (P4)', 'w', wS, 'u', uS - 2, 'w0', w2V);
reg(2) = struct('nombre', 'PRBS fresca 1-3 V (P5)', 'w', wF, 'u', uF - Mo.u0, 'w0', Mo.w0);
for r = 1:numel(reg)
    w = reg(r).w - reg(r).w0;  u = reg(r).u;  N = numel(w);
    ref = pf_referencia([0; cumsum(reg(r).w(:))*Ts], Ts) - reg(r).w0;
    Fa = kf_offline(w, u, A);
    Fn = kf_offline(w, u, Ana);                                           % KF sin aumentar (n = 2)
    [~, yo] = observador_ss(A.G, A.H, A.C, A.D, A.Ke, u, w);              % observador de Ackermann (P4)
    ma = movmean(w, [2 0]);                                               % media movil causal de 3 muestras
    fprintf('\n=== %s : %d ventanas ; referencia fuera de linea (angulo suavizado) ===\n', reg(r).nombre, N);
    E = [w ma yo Fn.w Fa.w];
    Rm = pf_metricas(ref, E, {'medicion cruda', 'media movil (3 muestras)', 'observador de Ackermann (P4)', 'Kalman sin aumentar (P4)', 'Kalman aumentado'}, Fa, 10);
    fprintf('  d estimada: media %+.2f V, desv %.2f V (en estos registros no hay freno: d absorbe el error del modelo, no una carga)\n', mean(Fa.d(10:end)), std(Fa.d(10:end)));
    reg(r).Fa = Fa;  reg(r).E = E;  reg(r).ref = ref;  reg(r).Rm = Rm;
end

%% Barrido documentado de Q/R (criterio: NIS medio en el intervalo de confianza)
fprintf('\nBarrido de qd (qx = %.2f, R = %.2f) sobre el escalon 2->3 V y la PRBS fresca: NIS medio (intervalo 95 %% ~ 0.84 a 1.17 con N ~ 450)\n', qx, R);
qds = 10.^(-6:1:0);  nisb = zeros(numel(qds), 2);
for i = 1:numel(qds)
    Ai = pf_modelo_aumentado(R, qx, qds(i), 1);
    for r = 1:2, Fi = kf_offline(reg(r).w - reg(r).w0, reg(r).u, Ai);  nisb(i,r) = mean(Fi.nis(10:end)); end
    fprintf('  qd = %-8.0e  NIS escalon = %.2f   NIS PRBS fresca = %.2f\n', qds(i), nisb(i,:));
end

%% Figura
fig = figure('Position', [100 100 950 780]);
for r = 1:2
    t = (0:numel(reg(r).w)-1)'*Ts;  tl = [0 min(t(end), 10)];
    subplot(3,2,r); plot(t, reg(r).w, '.', 'Color', [0.65 0.65 0.65]); hold on;
    plot(t, reg(r).ref, 'k', 'LineWidth', 1.2); plot(t, reg(r).E(:,3), 'b', 'LineWidth', 1.0); plot(t, reg(r).E(:,5), 'r', 'LineWidth', 1.4);
    grid on; xlim(tl); ylabel('\Delta w (rad/s)'); title(reg(r).nombre);
    if r == 1, legend('cruda', 'referencia', 'Ackermann', 'Kalman aumentado', 'Location', 'southeast'); end
    subplot(3,2,2+r); plot(t, reg(r).Fa.d, 'r', 'LineWidth', 1.3); hold on;
    plot(t, reg(r).Fa.d + 3*reg(r).Fa.dstd, 'r:'); plot(t, reg(r).Fa.d - 3*reg(r).Fa.dstd, 'r:'); grid on; xlim(tl);
    ylabel('d estimada (V)'); title('Perturbacion equivalente (\pm3\sigma)');
    subplot(3,2,4+r); plot(t, reg(r).Fa.nis, '.', 'Color', [0.4 0.4 0.8]); hold on; yline(1, 'k'); grid on; xlim(tl); ylim([0 12]);
    xlabel('t (s)'); ylabel('NIS'); title(sprintf('NIS medio = %.2f', reg(r).Rm.nisMedia));
end
exportgraphics(fig, fullfile(figs, 'pf_fig_avance_offline.png'), 'Resolution', 150);
save(fullfile(carpeta, 'pf_avance_offline.mat'), 'R', 'qx', 'qd', 'qds', 'nisb', 'w2V');
