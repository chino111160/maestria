% PROYECTO FINAL - ANALISIS del escenario en linea (sin equipo): temporizacion (R5), estimacion de la carga (R6),
% metricas R7 (RMSE contra referencia, NIS, blancura) y comparacion con otros estimadores. Genera figs/pf_fig_escenario*.png.
% Con sufijo = '_SIM' analiza la corrida simulada de prueba (pf_probar_simulado): sirve solo para comprobar el codigo.
clearvars -except sufijo; clc; close all;
if ~exist('sufijo', 'var'), sufijo = ''; end
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');  if ~exist(figs, 'dir'), mkdir(figs); end
D = load(fullfile(carpeta, ['epc_pf_escenario' sufijo '.mat']));
sim = isfield(D, 'H');
fprintf('=== %s ===\n', ternario(sim, 'CORRIDA SIMULADA (solo prueba del codigo)', 'DATOS REALES del equipo'));
A = pf_modelo_aumentado(D.R, D.qx, D.qd, D.escala);  A.w0 = D.w0;  Ts = D.Ts;  kppr = 2*pi/36;
t = D.t;  N = numel(t);  y = D.y - D.w0;  u = D.u - D.u0;  skip = 10;

%% R5: temporizacion
fprintf('\nTemporizacion (R5): periodo logrado media %.3f ms, desv %.3f ms, min %.1f, max %.1f (Ts = %.0f ms) ; calculo del lazo media %.3f ms, max %.3f ms\n', ...
    1000*mean(D.dt), 1000*std(D.dt), 1000*min(D.dt), 1000*max(D.dt), 1000*Ts, 1000*mean(D.tlazo), 1000*max(D.tlazo));
fprintf('  ventanas con periodo fuera de +-10 %% de Ts: %d de %d\n', sum(abs(D.dt - Ts) > 0.1*Ts), N);

%% Reproducir offline el mismo filtro y comprobar que coincide con el de linea
F = kf_offline(y, u, A);
fprintf('Verificacion: el mismo filtro fuera de linea difiere del de linea en %.2e rad/s (max)\n', max(abs(F.w + D.w0 - D.w)));

%% Referencia de verdad fuera de linea (guia A5)
if sim
    H = D.H;  ref = diff(H(:,2))./diff(H(:,1));  fprintf('Referencia: velocidad verdadera del simulador (promedio de cada ventana)\n');
else
    ref = pf_referencia([0; D.cnt(:)*kppr], D.dt, 9);  fprintf('Referencia: angulo acumulado de los pulsos suavizado con ajuste polinomial local (fuera de linea)\n');
end
ref = ref - D.w0;

%% Estimadores de referencia y comparacion (guia A6)
Ana = A;  Ana.Ga = A.G;  Ana.Ha = A.H;  Ana.Ca = A.C;  Ana.Da = A.D;  Ana.Q = A.qx*eye(A.n);  Ana.P0 = eye(A.n);
Fn = kf_offline(y, u, Ana);
[~, yo] = observador_ss(A.G, A.H, A.C, A.D, A.Ke, u, y);
ma = movmean(y, [2 0]);
E = [y ma yo Fn.w F.w];
nom = {'medicion cruda (conteo)', 'media movil (3 muestras)', 'observador de Ackermann (P4)', 'Kalman sin aumentar (P4)', 'Kalman aumentado'};
fprintf('\nEvaluacion sobre %d ventanas (se descartan las %d primeras):\n', N - skip, skip);
Rm = pf_metricas(ref, E, nom, F, skip, true);

%% Estimacion de la carga: freno 1 (cue 1) y freno 2 (cue 2)
fprintf('\nEstimacion de la perturbacion d (V equivalentes; un freno quita voltaje, d < 0). ganancia estatica del modelo = %.1f rad/s por V\n', A.gananciaEstatica);
fr = struct('nivel', {}, 'ta', {}, 'tb', {}, 'dpre', {}, 'ddur', {}, 'dd', {}, 'wpre', {}, 'wdur', {}, 'ddRef', {}, 't50', {});
for c = 1:2
    k = find(D.cue == c);  if isempty(k), continue; end
    ta = t(k(1));  tb = t(k(end));
    pre = t >= ta - 3 & t < ta - 0.4;  dur = t >= tb - 1.5 & t <= tb;
    f.nivel = c;  f.ta = ta;  f.tb = tb;
    f.dpre = mean(F.d(pre));  f.ddur = mean(F.d(dur));  f.dd = f.ddur - f.dpre;
    f.wpre = mean(ref(pre)) + D.w0;  f.wdur = mean(ref(dur)) + D.w0;
    f.ddRef = (f.wdur - f.wpre)/A.gananciaEstatica;                                % cambio de voltaje equivalente que explicaria la caida de velocidad
    idx = find(t > ta & F.d < f.dpre + 0.5*f.dd, 1);  f.t50 = ternario(isempty(idx), NaN, t(idx) - ta);
    fr(c) = f;
    fprintf('  freno %d (%s, %.1f a %.1f s): d antes = %+.3f V ; d durante = %+.3f V ; cambio = %+.3f V ; velocidad %.1f -> %.1f rad/s (equivale a %+.3f V con el modelo) ; d llega a la mitad del cambio %.2f s despues\n', ...
        c, ternario(c == 1, 'suave', 'fuerte'), ta, tb, f.dpre, f.ddur, f.dd, f.wpre, f.wdur, f.ddRef, f.t50);
    if sim, fprintf('     (verdad del simulador: %+.1f V)\n', ternario(c == 1, -0.5, -1.0)); end
end
if numel(fr) == 2 && ~any(isnan([fr.dd]))
    fprintf('  la estimacion distingue los dos niveles de freno: |cambio fuerte| / |cambio suave| = %.2f\n', fr(2).dd/fr(1).dd);
end

%% Barrido documentado de Q y de la escala de ganancia (se recalcula el filtro con los mismos datos registrados)
fprintf('\nBarrido (mismos datos): NIS medio (intervalo %.3f a %.3f), RMSE del Kalman aumentado y cambio de d en cada freno\n', Rm.nisLim);
qds = 10.^(-5:1:0);  escs = unique([1 D.escala]);
for e = escs
    for qd = qds
        Ai = pf_modelo_aumentado(D.R, D.qx, qd, e);  Ai.w0 = D.w0;  Fi = kf_offline(y, u, Ai);
        jj = (skip+1):N;  rm = sqrt(mean((Fi.w(jj) - ref(jj)).^2));
        dd = NaN(1,2);
        for c = 1:numel(fr)
            pre = t >= fr(c).ta - 3 & t < fr(c).ta - 0.4;  dur = t >= fr(c).tb - 1.5 & t <= fr(c).tb;
            dd(c) = mean(Fi.d(dur)) - mean(Fi.d(pre));
        end
        fprintf('  escala %.2f  qd = %-6.0e  NIS = %.2f  RMSE = %.2f rad/s  cambio d: freno1 %+.3f V, freno2 %+.3f V\n', e, qd, mean(Fi.nis(jj)), rm, dd);
    end
end

%% Figuras
sombra = @(ax, ta, tb, col) patch(ax, [ta tb tb ta], [-1e4 -1e4 1e4 1e4], col, 'FaceAlpha', 0.15, 'EdgeColor', 'none');
fig = figure('Position', [100 100 1000 820]);
ax1 = subplot(3,1,1); hold on; yl = [min(D.y(t > 3)) - 15, max(D.y(t > 3)) + 15];
for c = 1:numel(fr), sombra(ax1, fr(c).ta, fr(c).tb, [0.8 0.4 0.1]); end
plot(t, D.y, '.', 'Color', [0.65 0.65 0.65]); plot(t, ref + D.w0, 'k', 'LineWidth', 1.0);
plot(t, yo + D.w0, 'b', 'LineWidth', 0.9); plot(t, F.w + D.w0, 'r', 'LineWidth', 1.4); ylim(yl); grid on; ylabel('w (rad/s)');
legend('', '', 'medicion cruda', 'referencia (fuera de linea)', 'Ackermann', 'Kalman aumentado', 'Location', 'southwest'); title('Velocidad: medicion, referencia y estimadores (zonas sombreadas = freno)');
ax2 = subplot(3,1,2); hold on;
for c = 1:numel(fr), sombra(ax2, fr(c).ta, fr(c).tb, [0.8 0.4 0.1]); end
plot(t, F.d, 'r', 'LineWidth', 1.4); plot(t, F.d + 3*F.dstd, 'r:'); plot(t, F.d - 3*F.dstd, 'r:'); grid on; kv = t > 3;   % la escala ignora el arranque (motor parado, filtro que parte de w0)
ylim([min(F.d(kv) - 3*F.dstd(kv)) - 0.1, max(F.d(kv) + 3*F.dstd(kv)) + 0.1]);
ylabel('d estimada (V)'); title('Perturbacion de carga estimada (con bandas \pm3\sigma de P_k)');
ax3 = subplot(3,1,3); plot(t, D.u, 'k', 'LineWidth', 1.2); grid on; ylim([0 4]); xlabel('t (s)'); ylabel('u (V)'); title('Voltaje aplicado');
linkaxes([ax1 ax2 ax3], 'x'); xlim([0 t(end)]);
exportgraphics(fig, fullfile(figs, ['pf_fig_escenario' sufijo '.png']), 'Resolution', 150);

fig2 = figure('Position', [100 100 1000 420]);
subplot(1,3,1); nisv = movmean(F.nis, 25); plot(t, nisv, 'r', 'LineWidth', 1.2); hold on; yline(1, 'k'); yline(Rm.nisMedia, 'r--'); grid on; ylim([0 4]);
xlabel('t (s)'); ylabel('NIS (promedio de 25)'); title(sprintf('NIS medio = %.2f', Rm.nisMedia));
subplot(1,3,2); stem(1:20, Rm.acf, 'filled'); hold on; yline(Rm.banda, 'r--'); yline(-Rm.banda, 'r--'); grid on; xlabel('retardo'); ylabel('autocorrelacion'); title(sprintf('Innovacion: Q = %.1f (lim. 31.4)', Rm.lbQ));
subplot(1,3,3); histogram(1000*D.dt, 30); grid on; xlabel('periodo del lazo (ms)'); ylabel('ventanas'); title(sprintf('Periodo: %.2f \\pm %.2f ms', 1000*mean(D.dt), 1000*std(D.dt)));
exportgraphics(fig2, fullfile(figs, ['pf_fig_consistencia' sufijo '.png']), 'Resolution', 150);
save(fullfile(carpeta, ['pf_resultados_escenario' sufijo '.mat']), 'Rm', 'fr', 'qds', 'escs');

function s = ternario(c, a, b)
    if c, s = a; else, s = b; end
end
