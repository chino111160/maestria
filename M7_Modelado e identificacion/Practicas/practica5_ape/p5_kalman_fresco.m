% PRACTICA 5 APE - Parte B (opcional): filtro de Kalman de la Practica 4 sobre datos FRESCOS del motor DC
% Lee epc_p5_fresco.mat (p5_adquisicion.m). El modelo (G,H,C,D) y las covarianzas Q y R son los de la
% Practica 4, SIN reajustarlos: el registro fresco no participo en la identificacion ni en la sintonia.
% Calcula el error de prediccion a un paso e(k) = y(k) - C x(k|k-1) - D u(k) y verifica su blancura.
% Genera figs/p5_figB_kalman_fresco.png. Necesita las carpetas practica3_ape y practica4_ape.
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');
if ~exist(figs, 'dir'), mkdir(figs); end
p4 = fullfile(carpeta, '..', 'practica4_ape');  addpath(p4);
M = p4_modelo_motor();   G = M.G;  H = M.H;  C = M.C;  D = M.D;  n = 2;  Ts = M.Ts;
P4 = load(fullfile(p4, 'p4_resultados.mat'));    R = P4.R;  Q = P4.q*eye(n);  Ke = P4.Ke;
F = load(fullfile(carpeta, 'epc_p5_fresco.mat'));

%% Datos frescos alineados; variaciones respecto al punto de la PRBS (el mismo del modelo)
[w, u] = p3_alinear(F.yF, F.uF, F.fsAdq, F.ppr, F.Ts, M.delta);
y = w - M.w0;  u = u - M.u0;  N = numel(y);  t = (0:N-1)'*Ts;
fprintf('Registro fresco: %d ventanas ; w medio = %.1f rad/s (PRBS de la Practica 3: %.1f) ; desv = %.1f rad/s\n', N, mean(w), M.w0, std(w));
fprintf('Se usan R = %.2f (rad/s)^2 y Q = %.3g*I de la Practica 4 (sin reajustar)\n', R, P4.q);

%% Filtro de Kalman y error de prediccion a un paso
[~, yk, Kk, nisv, e] = kalman_ss(G, H, C, D, Q, R, u, y);
e = e(5:end);  tn = t(5:end);                    % se descartan las 4 primeras ventanas (arranque del filtro)
band = 1.96/sqrt(numel(e));
[r, Qlb, exc] = blancura(e - mean(e), 20);
fprintf('\nError de prediccion e(k): media = %+.2f ; desv = %.2f rad/s ; (desv. de la medicion cruda = %.2f)\n', mean(e), std(e), std(y));
fprintf('Innovacion normalizada media = %.2f (debe ser ~1 si Q y R son coherentes)\n', mean(nisv(5:end)));
fprintf('Blancura de e(k): Ljung-Box Q = %.1f (limite 31.41) ; retardos fuera de +-%.3f: %d de 20 ; rho(1) = %+.3f\n', Qlb, band, exc, r(1));

%% Comparacion con el modelo solo (simulacion libre) y con el observador de Ackermann
[~, yo] = observador_ss(G, H, C, D, Ke, u, y);
ysim = zeros(N,1);  x = zeros(n,1);
for k = 1:N, ysim(k) = C*x + D*u(k);  x = G*x + H*u(k); end
fit = @(a, b) 100*(1 - norm(a - b)/norm(a - mean(a)));
fprintf('\nEn los datos frescos: FIT del modelo solo (simulacion) = %.1f %% ; observador de Ackermann (1 paso) = %.1f %% ; Kalman (1 paso) = %.1f %%\n', ...
    fit(y, ysim), fit(y(5:end), yo(5:end)), fit(y(5:end), y(5:end) - e));
eo = y - yo;  [ro, Qo, xo] = blancura(eo(5:end) - mean(eo(5:end)), 20);
fprintf('Observador de Ackermann: error a un paso desv = %.2f ; Ljung-Box Q = %.1f ; fuera %d de 20 ; rho(1) = %+.3f\n', std(eo(5:end)), Qo, xo, ro(1));

%% Figura
figure('Position', [100 100 950 750]);
subplot(3,1,1); plot(t, y + M.w0, '.', 'Color', [0.6 0.6 0.6]); hold on; plot(t, ysim + M.w0, 'b--', 'LineWidth', 1); plot(t, yk + M.w0, 'r', 'LineWidth', 1.2);
grid on; ylabel('w (rad/s)'); legend('medicion fresca', 'modelo solo', 'Kalman', 'Location', 'best'); title('Datos frescos del motor DC (no usados en la identificacion)');
subplot(3,1,2); plot(tn, e, 'k'); grid on; ylabel('e(k) (rad/s)'); xlabel('t (s)'); title('Error de prediccion a un paso del filtro de Kalman');
subplot(3,1,3); stem(1:20, r, 'filled'); hold on; yline(band, 'r--'); yline(-band, 'r--'); grid on; ylim([-0.5 1]);
xlabel('retardo \tau'); ylabel('\rho(\tau)'); title(sprintf('Autocorrelacion de e(k): Q de Ljung-Box = %.1f', Qlb));
exportgraphics(gcf, fullfile(figs, 'p5_figB_kalman_fresco.png'), 'Resolution', 150);

function [r, Q, exc] = blancura(e, L)
    n = numel(e);  r0 = sum(e.^2);  r = zeros(L,1);
    for k = 1:L, r(k) = sum(e(1+k:end).*e(1:end-k))/r0; end
    Q = n*(n+2)*sum(r.^2./(n-(1:L)'));
    exc = sum(abs(r) > 1.96/sqrt(n));
end
