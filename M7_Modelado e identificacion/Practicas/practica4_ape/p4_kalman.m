% PRACTICA 4 APE - Parte B (analisis) y Reto: observador de Ackermann y filtro de Kalman sobre el motor real
% Lee epc_p4_kalman.mat (p4_adquisicion.m). Con sufijo = '_SIM' usa el ensayo general simulado.
% Genera figs/p4_figB_*.png e imprime los numeros del informe.
clearvars -except sufijo; clc; close all;
if ~exist('sufijo','var'), sufijo = ''; end        % '' = datos reales ; '_SIM' = ensayo general simulado
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');
if ~exist(figs, 'dir'), mkdir(figs); end
M = p4_modelo_motor();   G = M.G;  H = M.H;  C = M.C;  D = M.D;  n = 2;  Ts = M.Ts;
R4 = load(fullfile(carpeta, ['epc_p4_kalman' sufijo '.mat']));

%% Datos: alinear la lectura con la salida (mismo desfase de 49.2 ms de la Practica 3)
[wC, uC] = p3_alinear(R4.yC, R4.uC, R4.fsAdq, R4.ppr, R4.Ts, M.delta);
[wS, uS] = p3_alinear(R4.yS, R4.uS, R4.fsAdq, R4.ppr, R4.Ts, M.delta);
% Punto de trabajo de ESTOS registros: el modelo describe variaciones. La velocidad que el motor alcanza con
% 2 V constantes (w2V, medida en el registro 1) no es el promedio de la PRBS (293 rad/s): con la PRBS el motor
% giraba mas rapido que con voltaje constante (no linealidad). Por eso las variaciones se miden respecto a w2V.
w2V = mean(wC(10:end));
yC = wC - w2V;  uC = uC - 2;  yS = wS - w2V;  uS = uS - 2;
fprintf('=== %s ===\n', ifelse(isempty(sufijo), 'Datos REALES', 'Datos SIMULADOS (ensayo general)'));
fprintf('Registro constante: %d ventanas, u = 2 V, w medio = %.1f rad/s (PRBS de la Practica 3: %.1f ; recta estatica: %.1f), desv = %.2f rad/s\n', ...
    numel(yC), w2V, M.w0, 138.5*(2-0.42), std(wC(10:end)));
fprintf('Registro escalon  : %d ventanas, w antes = %.1f rad/s, despues = %.1f rad/s\n', numel(yS), mean(wS(20:90)), mean(wS(end-60:end)));

%% R: ruido de medicion estimado con el registro a voltaje constante
R_std = var(yC(10:end));                           % varianza alrededor del promedio (u constante)
R_dif = var(diff(yC(10:end)))/2;                   % igual, pero inmune a una deriva lenta
R = R_dif;
fprintf('Ruido de medicion: desv = %.2f rad/s (por varianza) y %.2f rad/s (por diferencias) ; se usa R = %.2f (rad/s)^2\n', sqrt(R_std), sqrt(R_dif), R);
fprintf('  (un pulso por ventana vale %.2f rad/s; ruido de cuantizacion esperado = %.2f rad/s)\n', 2*pi/36/Ts, 2*pi/36/Ts/sqrt(12));

%% Observador de Ackermann (Parte A) y filtro de Kalman (listing 5.3, con el termino D)
Ke = acker(G', C', [0.5 0.5])';
nis = @(qq) kalman_nis(G, H, C, D, qq*eye(n), R, uS, yS);
qs = 10.^(-4:0.25:3);  v = arrayfun(nis, qs);
[~, iq] = min(abs(v - 1));  q = qs(iq);
fprintf('\nSintonia de Q = q*I con el registro escalon: criterio = innovacion normalizada media = 1\n');
fprintf('  q = 1e-4 -> %.2f ; 1e-2 -> %.2f ; 1 -> %.2f ; 100 -> %.2f ;  elegido q = %.3g -> %.2f\n', nis(1e-4), nis(1e-2), nis(1), nis(100), q, v(iq));
Q = q*eye(n);

[~, yoC] = observador_ss(G, H, C, D, Ke, uC, yC);   [~, yoS] = observador_ss(G, H, C, D, Ke, uS, yS);
[~, ykC, KkC] = kalman_ss(G, H, C, D, Q, R, uC, yC);
[~, ykS] = kalman_ss(G, H, C, D, Q, R, uS, yS);
fprintf('\nCOMPARACION (registro constante de 2 V; el voltaje no cambia, asi que lo que se mueve es ruido):\n');
fprintf('  desv. medicion cruda = %.2f ; observador = %.2f ; Kalman = %.2f rad/s\n', std(yC), std(yoC), std(ykC));
fprintf('  variacion paso a paso (desv. de la diferencia)  cruda = %.2f ; observador = %.2f ; Kalman = %.2f\n', std(diff(yC)), std(diff(yoC)), std(diff(ykC)));
t90 = @(y) (find(y(100:end) > y(95)+0.9*(mean(y(end-40:end))-y(95)), 1)-1)*Ts;
fprintf('COMPARACION (registro escalon 2->3 V): tiempo en llegar al 90 %% del escalon  cruda = %.2f s ; observador = %.2f s ; Kalman = %.2f s\n', t90(yS), t90(yoS), t90(ykS));
fprintf('  desv. de la variacion paso a paso en la meseta final (ultimas 60)  cruda = %.2f ; observador = %.2f ; Kalman = %.2f\n', ...
    std(diff(yS(end-60:end))), std(diff(yoS(end-60:end))), std(diff(ykS(end-60:end))));
gMod = M.C*((eye(n)-G)\H) + D;
fprintf('  meseta final (+1 V): medicion = %+.1f, Kalman = %+.1f, observador = %+.1f rad/s ; el modelo sin corregir daria %+.1f rad/s\n', ...
    mean(yS(end-60:end)), mean(ykS(end-60:end)), mean(yoS(end-60:end)), gMod);

%% P1: la ganancia de Kalman converge a un valor fijo; relacion con un observador de Ackermann "optimo"
Pss = dare(G', C', Q, R);                          % covarianza del error de prediccion en regimen
Kss = Pss*C'/(C*Pss*C' + R);                       % ganancia de actualizacion (la del listing 5.3)
Lss = G*Kss;                                       % la misma ganancia escrita como observador de prediccion
polosKF = eig(G - Lss*C);
Kopt = acker(G', C', polosKF.')';
fprintf('\nP1: K_k de Kalman (Q = %.3g I, R = %.2f): k = 1 -> [%.3f %.3f] ; k = 5 -> [%.3f %.3f] ; k = 50 -> [%.3f %.3f] ; regimen (dare) -> [%.3f %.3f]\n', ...
    q, R, KkC(:,1), KkC(:,5), KkC(:,50), Kss);
fprintf('    Kalman en regimen es un observador con polos %s ; Ackermann con esos polos da Ke = [%.4f %.4f] contra L = G*K = [%.4f %.4f]\n', ...
    mat2str(polosKF.', 4), Kopt, Lss);

%% RETO: cuatro relaciones Q/R (Q = (Q/R)*R*I)
rel = [1e-4 q/R 1 1e4];
nombres = {'Q << R  (Q/R = 1e-4)', sprintf('sintonizado (Q/R = %.2g)', q/R), 'Q ~ R  (Q/R = 1)', 'Q >> R  (Q/R = 1e4)'};
fprintf('\nRETO (R = %.2f fijo): K en regimen estacionario, error de la estimacion contra la medicion y suavidad\n', R);
est = cell(1,4);  Ksc = zeros(2,4);
for s = 1:4
    Qs = rel(s)*R*eye(n);
    P = dare(G', C', Qs, R);  Ks = P*C'/(C*P*C' + R);  Ksc(:,s) = Ks;
    [~, yk] = kalman_ss(G, H, C, D, Qs, R, uS, yS);  est{s} = yk;
    fprintf('  %-26s K = [%.4f %.4f] ; desv(medicion - estimacion) = %.2f ; suavidad (desv. de la diferencia, meseta) = %.2f ; t90 = %.2f s\n', ...
        nombres{s}, Ks, std(yS - yk), std(diff(yk(end-60:end))), t90(yk));
end
for r = [1e-8 1e8]
    P = dare(G', C', r*R*eye(n), R);  Ks = P*C'/(C*P*C' + R);
    fprintf('  limite Q/R = %g : K = [%.6f %.6f]\n', r, Ks);
end

%% Figuras
tC = (0:numel(yC)-1)'*Ts;  tS = (0:numel(yS)-1)'*Ts;  off = w2V;
figure('Position', [100 100 950 650]);
subplot(2,1,1); plot(tC, yC+off, '.', 'Color', [0.6 0.6 0.6]); hold on;
plot(tC, yoC+off, 'b', 'LineWidth', 1.1); plot(tC, ykC+off, 'r', 'LineWidth', 1.6); grid on;
ylabel('w (rad/s)'); title('Voltaje constante de 2 V'); legend('medicion cruda (encoder)', 'observador (Ackermann)', 'filtro de Kalman', 'Location', 'best');
subplot(2,1,2); plot(tS, yS+off, '.', 'Color', [0.6 0.6 0.6]); hold on;
plot(tS, yoS+off, 'b', 'LineWidth', 1.1); plot(tS, ykS+off, 'r', 'LineWidth', 1.6); grid on;
xlabel('t (s)'); ylabel('w (rad/s)'); title('Escalon de 2 V a 3 V a los 2 s');
exportgraphics(gcf, fullfile(figs, ['p4_figB_comparacion' sufijo '.png']), 'Resolution', 150);

figure('Position', [100 100 950 650]);
subplot(2,1,1); plot(tS, yS+off, '.', 'Color', [0.6 0.6 0.6]); hold on;
cc = {[0 0.5 0.8], 'r', [0 0.6 0], [0.8 0.5 0]};
for s = 1:4, plot(tS, est{s}+off, 'Color', cc{s}, 'LineWidth', 1.5); end
grid on; xlabel('t (s)'); ylabel('w (rad/s)'); title('Reto: efecto de Q/R sobre la estimacion (escalon 2 V a 3 V)');
lg = {'medicion cruda'};  for s = 1:4, lg{end+1} = sprintf('%s  K=[%.3f %.3f]', nombres{s}, Ksc(:,s)); end  %#ok<AGROW>
legend(lg, 'Location', 'southeast');
subplot(2,1,2); plot(1:size(KkC,2), KkC(1,:), 'r', 'LineWidth', 1.5); hold on; plot(1:size(KkC,2), KkC(2,:), 'b', 'LineWidth', 1.5);
yline(Kss(1), 'r:'); yline(Kss(2), 'b:'); grid on; xlabel('k'); ylabel('K_k'); xlim([1 60]);
legend('K_k(1)', 'K_k(2)', 'regimen (dare)'); title('P1: la ganancia de Kalman converge a un valor fijo');
exportgraphics(gcf, fullfile(figs, ['p4_figB_reto' sufijo '.png']), 'Resolution', 150);
save(fullfile(carpeta, ['p4_resultados' sufijo '.mat']), 'R', 'q', 'Ke', 'Kss', 'Lss', 'Ksc', 'w2V');

%% funciones
function m = kalman_nis(G, H, C, D, Q, R, u, y)
% media de la innovacion normalizada (debe ser ~1 si Q y R son coherentes con los datos)
    [~, ~, ~, v] = kalman_ss(G, H, C, D, Q, R, u, y);
    m = mean(v(10:end));
end

function r = ifelse(c, a, b)
    if c, r = a; else, r = b; end
end
