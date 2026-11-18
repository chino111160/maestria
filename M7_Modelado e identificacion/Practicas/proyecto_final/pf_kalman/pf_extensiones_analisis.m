% PROYECTO FINAL - ANALISIS DE LAS EXTENSIONES (E1, E2, E4, E7) con los datos de pf_extensiones_en_linea (no usa la myDAQ).
% Lee pf_extensiones_datos_corrida1.mat (corrida SIN ventana en vivo, lazo limpio) y, si existe, pf_extensiones_datos_gui.mat
% (corrida CON la ventana en vivo, E7) para medir cuanto retrasa la ventana al lazo. Guarda las figuras en figs_ext/.
clear; clc; close all;
if ~exist('figs_ext', 'dir'), mkdir('figs_ext'); end
L = load('pf_extensiones_datos_corrida1.mat');  r = L.reg;  t = r(:, 1);  Ts = L.Ts;  N = size(r, 1);
ev.brk = [22 27];  ev.f1 = [32 35];  ev.f2 = [40 44];  ev.l1 = [50 58];  ev.l2 = [66 74];
in = @(w, pad) t > w(1) & t <= w(2) + pad;

txtFTC = {'sin FTC', 'con FTC'};  txtCOMP = {'sin compensacion', 'con compensacion'};  SINCON = {'SIN', 'CON'};
%% Tiempos
dt = diff([0; t]);
fprintf('Periodo de lazo: media %.4f s, desviacion %.4f s, maximo %.4f s (nominal %.3f s)\n', mean(dt), std(dt), max(dt), Ts);
fprintf('Calculo por muestra (filtro principal + adaptativo + detectores + PI): media %.2f ms, maximo %.2f ms\n', 1e3*mean(r(:, 23)), 1e3*max(r(:, 23)));

%% Velocidad "verdadera" fuera de linea: pendiente por minimos cuadrados del angulo real (9 muestras, centrada)
m = 4;  yt = nan(N, 1);
for k = m+1:N-m
    pp = polyfit(t(k-m:k+m), r(k-m:k+m, 21), 1);  yt(k) = pp(1);
end
ref = r(:, 15);

%% E1: falsas alarmas y deteccion
fprintf('\n== E1: deteccion y aislamiento ==\n');
fprintf('Umbrales (fijados con la fase 1 sin falla): CUSUM de d: margen %.3f, umbral %.3f ; CUSUM de la innovacion: margen %.1f, umbral %.1f\n', L.kd, L.hd, L.ks, L.hs);
sin_falla = t > 2 & t <= 20;
fa_enc = sum(r(sin_falla, 12) > 0);  fa_car = sum(r(sin_falla, 13) > 0);
% replica de los CUSUM sobre el registro SIN falla de la fase 1 (14 s a velocidad constante)
gd1 = 0;  gs1 = 0;  fa1d = 0;  fa1s = 0;  nsk = round(3/Ts);
for k = nsk+1:numel(L.d1)
    gd1 = min(max(0, gd1 + (L.md - L.d1(k)) - L.kd), 2*L.hd);  gs1 = min(max(0, gs1 + abs(L.nu1(k))/sqrt(L.S1(k)) - L.ks), 3*L.hs);
    fa1d = fa1d + (gd1 > L.hd);  fa1s = fa1s + (gs1 > L.hs);
end
dur = (20 - 2) + (numel(L.d1) - nsk)*Ts;
fprintf('Registro sin falla: %.0f s (fase 1 + primeros 20 s del escenario): falsas alarmas de carga %d, de encoder %d (tasa %.2f por minuto)\n', dur, fa_car + fa1d, fa_enc + fa1s, 60*(fa_car + fa_enc + fa1d + fa1s)/dur);
for nm = {'f1', 'f2'}
    w = ev.(nm{1});  i = find(t > w(1) & r(:, 12) > 0, 1);
    fprintf('Falla del encoder %s (%g-%g s): detectada a los %.2f s del inicio (%d muestra[s]) ; ', nm{1}, w(1), w(2), t(i) - w(1), round((t(i) - w(1))/Ts));
    iw = in(w, 0);  fprintf('alarma de carga durante la falla: %d muestras ; ', sum(r(iw, 13) > 0));
    ig = find(t > w(2) + 0 & t < w(2) + 3 & r(:, 13) > 0, 1);
    if isempty(ig), fprintf('sin alarma de carga espuria despues\n'); else, fprintf('alarma de carga espuria %.2f s despues\n', t(ig) - w(2)); end
end
% freno: inicio real = primer instante con d bajo la linea base menos 0.1
for nm = {'brk', 'l1', 'l2'}
    w = ev.(nm{1});  i0 = find(t > w(1) & r(:, 6) < L.md - 0.10, 1);  ia = find(t > w(1) & r(:, 13) > 0, 1);
    fprintf('Aumento de carga %s: inicio efectivo (d < %.2f) en t = %.2f s, alarma en t = %.2f s -> retardo %.2f s ; d minima %.2f ; alarma de encoder en la ventana: %d muestras\n', ...
        nm{1}, L.md - 0.10, t(i0), t(ia), t(ia) - t(i0), min(r(in(w, 0), 6)), sum(r(in(w, 1), 12) > 0));
end

%% E2a: falla del encoder con y sin reconfiguracion
fprintf('\n== E2a: falla del encoder, sin y con reconfiguracion ==\n');
for nm = {'f1', 'f2'}
    w = ev.(nm{1});  iw = t > w(1) & t <= w(2) + 3;  e = yt(iw) - ref(iw);
    fprintf('%s (%s): error de la velocidad real contra la referencia en la ventana (+3 s): RMSE %.1f, maximo %.1f rad/s ; voltaje maximo %.2f ; velocidad real min/max %.0f/%.0f ; estimacion min/max %.0f/%.0f\n', ...
        nm{1}, txtFTC{strcmp(nm{1}, 'f2')+1}, sqrt(mean(e(~isnan(e)).^2)), max(abs(e)), max(r(iw, 2)), min(yt(iw)), max(yt(iw)), min(r(iw, 5)), max(r(iw, 5)));
end

%% E2b: actuador al 60 %
fprintf('\n== E2b: actuador al 60 %%, sin y con compensacion de la carga estimada ==\n');
for nm = {'l1', 'l2'}
    w = ev.(nm{1});  iw = t > w(1) & t <= w(2);  e = yt(iw) - ref(iw);  tw = t(iw);
    pico = max(abs(e));  fuera = find(abs(e) > 5, 1, 'last');
    if isempty(fuera), ts = 0; else, ts = tw(fuera) - w(1); end
    fprintf('%s (%s): RMSE %.1f rad/s, desviacion maxima %.1f rad/s, ultima vez fuera de +-5 rad/s a los %.1f s, voltaje medio %.2f\n', nm{1}, ...
        txtCOMP{strcmp(nm{1}, 'l2')+1}, sqrt(mean(e(~isnan(e)).^2)), pico, ts, mean(r(iw, 2)));
end

%% E4: filtro adaptativo
fprintf('\n== E4: filtro adaptativo (Q estimada en linea) ==\n');
sensor = in(ev.f1, 3) | in(ev.f2, 3);
reg = {'sin falla (4-20 s)', t > 4 & t <= 20; 'freno (22-30 s)', t > 22 & t <= 30; 'actuador sin comp.', in(ev.l1, 0); 'actuador con comp.', in(ev.l2, 0); 'todo salvo fallas del encoder', ~sensor & t > 4};
fprintf('  %-30s %10s %10s %12s %12s\n', 'tramo', 'NIS fijo', 'NIS adapt.', 'RMSE fijo', 'RMSE adapt.');
for i = 1:size(reg, 1)
    w = reg{i, 2};  e1 = yt(w) - r(w, 5);  e2 = yt(w) - r(w, 16);
    fprintf('  %-30s %10.2f %10.2f %12.2f %12.2f\n', reg{i, 1}, mean(r(w, 9)), mean(r(w, 18)), sqrt(mean(e1(~isnan(e1)).^2)), sqrt(mean(e2(~isnan(e2)).^2)));
end
fprintf('  qd adaptativa: nominal %.2e, minima %.2e, maxima %.2e (en el freno %.2e)\n', L.Q(2, 2), min(r(:, 19)), max(r(:, 19)), max(r(in(ev.brk, 0), 19)));
M = 100;  nm_ = movmean(r(:, 9), M);  na_ = movmean(r(:, 18), M);

%% E7: ventana en vivo (corrida con la ventana)
if exist('pf_extensiones_datos_gui.mat', 'file')
    G = load('pf_extensiones_datos_gui.mat');  dg = diff([0; G.reg(:, 1)]);
    fprintf('\n== E7: ventana en vivo ==\nCon la ventana: periodo medio %.4f s, desviacion %.4f s, maximo %.4f s ; %d de %d periodos pasaron de 60 ms ; costo tipico de cada actualizacion %.0f ms (%d actualizaciones)\n', ...
        mean(dg), std(dg), max(dg), sum(dg > 0.06), numel(dg), 1e3*G.gcost, G.gui_n);
    fprintf('Falsas alarmas de encoder en 0-20 s con la ventana: %d muestras (sin ventana: %d)\n', sum(G.reg(G.reg(:, 1) > 2 & G.reg(:, 1) <= 20, 12) > 0), fa_enc);
end

%% Figuras
col = struct('c', [0.65 0.65 0.65], 'e', [0 0.45 0.74], 'r', [0.85 0.33 0.1], 'g', [0.2 0.6 0.2], 'p', [0.49 0.18 0.56]);
sombra = @(ax, w, c) patch(ax, [w(1) w(2) w(2) w(1)], [-1e4 -1e4 1e4 1e4], c, 'FaceAlpha', 0.12, 'EdgeColor', 'none', 'HandleVisibility', 'off');

figure('Position', [100 100 900 700]);
a1 = subplot(3, 1, 1);  hold on;  grid on;  plot(t, r(:, 4), '.', 'Color', col.c, 'MarkerSize', 4);  plot(t, ref, 'k--');  plot(t, r(:, 5), 'Color', col.e, 'LineWidth', 1.2);
ylabel('velocidad [rad/s]');  legend('conteo', 'referencia', 'estimacion', 'Location', 'southeast');  ylim([150 340]);
a2 = subplot(3, 1, 2);  hold on;  grid on;  plot(t, r(:, 6), 'Color', col.r, 'LineWidth', 1.2);  plot(t(r(:, 13) > 0), 0.25*ones(sum(r(:, 13) > 0), 1), 'rs', 'MarkerFaceColor', 'r', 'MarkerSize', 3);
plot(t(r(:, 12) > 0), 0.35*ones(sum(r(:, 12) > 0), 1), 'ks', 'MarkerFaceColor', 'k', 'MarkerSize', 3);  ylabel('carga estimada d');  ylim([-0.7 0.45]);
text(0.5, 0.40, 'rojo: alarma de carga ; negro: alarma de encoder', 'FontSize', 8);
a3 = subplot(3, 1, 3);  hold on;  grid on;  plot(t, r(:, 11)/L.hd, 'Color', col.p);  plot(t, min(r(:, 10)/L.hs, 5), 'Color', col.g);  yline(1, 'r--');  ylabel('CUSUM / umbral');  xlabel('t [s]');  ylim([0 5]);
legend('carga (d)', 'encoder (innovacion)', 'umbral', 'Location', 'northeast');
for a = [a1 a2 a3]
    sombra(a, ev.brk, [1 0 0]);  sombra(a, ev.f1, [0 0 0]);  sombra(a, ev.f2, [0 0 0]);  sombra(a, ev.l1, [0 0.4 1]);  sombra(a, ev.l2, [0 0.8 0.2]);  xlim(a, [0 80]);
end
exportgraphics(gcf, 'figs_ext/e1_escenario.png', 'Resolution', 200);

figure('Position', [100 100 900 600]);
for i = 1:2
    WF = [ev.f1; ev.f2];  w = WF(i, :);  iw = t > w(1) - 3 & t <= w(2) + 5;  subplot(2, 1, i);  hold on;  grid on;
    plot(t(iw), r(iw, 4), '.', 'Color', col.c, 'MarkerSize', 5);  plot(t(iw), yt(iw), 'k', 'LineWidth', 1.2);  plot(t(iw), r(iw, 5), 'Color', col.e, 'LineWidth', 1.3);  plot(t(iw), ref(iw), 'k--');
    xline(w(1), 'r--');  xline(w(2), 'r--');  ylabel('velocidad [rad/s]');  ylim([100 400]);
    title(sprintf('Falla del encoder %s reconfiguracion', SINCON{i}));
    if i == 1, legend('conteo', 'velocidad real (fuera de linea)', 'estimacion usada por el PI', 'referencia', 'Location', 'northeast'); end
end
xlabel('t [s]');  exportgraphics(gcf, 'figs_ext/e2a_encoder.png', 'Resolution', 200);

figure('Position', [100 100 900 600]);
for i = 1:2
    WL = [ev.l1; ev.l2];  w = WL(i, :);  iw = t > w(1) - 3 & t <= w(2) + 5;  subplot(2, 1, i);  hold on;  grid on;
    plot(t(iw), yt(iw), 'k', 'LineWidth', 1.2);  plot(t(iw), r(iw, 5), 'Color', col.e);  plot(t(iw), ref(iw), 'k--');  yyaxis right;  plot(t(iw), r(iw, 2), 'Color', col.r);  ylabel('voltaje (ciclo)');  ylim([0 0.9]);  yyaxis left;
    xline(w(1), 'r--');  xline(w(2), 'r--');  ylabel('velocidad [rad/s]');  ylim([180 340]);
    title(sprintf('Actuador al 60 %% %s compensacion de la carga estimada', SINCON{i}));
    if i == 1, legend('velocidad real', 'estimacion', 'referencia', 'voltaje', 'Location', 'southeast'); end
end
xlabel('t [s]');  exportgraphics(gcf, 'figs_ext/e2b_actuador.png', 'Resolution', 200);

figure('Position', [100 100 900 600]);
subplot(2, 1, 1);  hold on;  grid on;  plot(t, nm_, 'Color', col.e, 'LineWidth', 1.2);  plot(t, na_, 'Color', col.r, 'LineWidth', 1.2);  yline(1, 'k--');  ylim([0 6]);
ylabel(sprintf('NIS (media de %d muestras)', M));  legend('Q fija', 'Q adaptativa', 'ideal = 1');  xlim([0 80]);
for a = {ev.f1, ev.f2}, xline(a{1}(1), ':', 'HandleVisibility', 'off'); xline(a{1}(2), ':', 'HandleVisibility', 'off'); end
subplot(2, 1, 2);  semilogy(t, r(:, 19), 'Color', col.r, 'LineWidth', 1.2);  hold on;  grid on;  yline(L.Q(2, 2), 'k--');  ylabel('q_d adaptativa');  xlabel('t [s]');  xlim([0 80]);
legend('adaptativa', 'q_d fija');  exportgraphics(gcf, 'figs_ext/e4_adaptativo.png', 'Resolution', 200);
