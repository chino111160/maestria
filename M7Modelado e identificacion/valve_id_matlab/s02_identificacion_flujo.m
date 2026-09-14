%% =======================================================================
%  Incisos 2 y 3 - Identificacion grafica del FOPDT del FLUJO DE SALIDA
%  Entrada  : voltaje de control  u [V]
%  Respuesta: flujo de salida     q [l/min]
%  Metodos  : Miller, Analitico (dos puntos) y Ziegler-Nichols (tangente)
% ========================================================================
clear; clc;

aqui = fileparts(mfilename('fullpath'));
addpath(aqui);
if ~exist(fullfile(aqui, 'figs'), 'dir'), mkdir(fullfile(aqui, 'figs')); end

RUTA = fullfile(aqui, 'data', 'valveProp.xlsx');
Ts   = 1.0;

datos = valveid.cargar_datos(RUTA, Ts);
t = datos.t;  u = datos.u;  q = datos.q;

% --- Escalon usado para identificar -------------------------------------
% #3: k = 132, 2 V -> 6 V, aplicado en t = 130 s. Cambia N_ESCALON para probar otro.
N_ESCALON = 3;
VENTANA   = 9;      % media movil para estimar la pendiente (el flujo es ruidoso)

idx   = valveid.indices_escalon(u);
k_esc = idx(N_ESCALON);
info  = valveid.analizar_escalon(t, u, q, k_esc, VENTANA, 20, 0.25);
mods  = valveid.modelos_fopdt(info, 'flujo');
lista = {mods.Miller, mods.Analitico, mods.ZN};

%% --- Resultados del analisis grafico ------------------------------------
fprintf('\n=== Analisis grafico del escalon (flujo de salida) ===\n');
fprintf('Escalon aplicado en t = %.0f s   (u: %.0f V -> %.0f V, du = %.0f V)\n', ...
        info.t_esc, info.u0, info.u1, info.du);
fprintf('Valor inicial  y0   = %.4f l/min\n', info.y0);
fprintf('Valor final    yinf = %.4f l/min   (dy = %.4f)\n', info.yinf, info.dy);
fprintf('Ganancia       K    = dy/du = %.4f (l/min)/V\n', info.K);
fprintf('Punto de inflexion  t = %.1f s, pendiente maxima = %.4f (l/min)/s\n', ...
        info.t_infl - info.t_esc, info.pendiente);
fprintf('La tangente corta y0 en t = %.2f s y yinf en t = %.2f s (desde el escalon)\n', ...
        info.t_corte_y0 - info.t_esc, info.t_corte_yinf - info.t_esc);
fprintf('t(28.3%%) = %.2f s      t(63.2%%) = %.2f s\n', info.t283, info.t632);

fprintf('\n=== Modelos FOPDT obtenidos ===\n');
for i = 1:numel(lista)
    m = lista{i};
    fprintf('  %-16s K = %.4f   tau = %.3f s   theta = %.3f s\n', ...
            m.metodo, m.K, m.tau, m.theta);
    fprintf('      %s\n', valveid.tf_continua(m));
end

%% --- Figura con la construccion grafica ---------------------------------
rango = (info.k_esc-5) : min(info.k_fin, info.k_esc+60);
tt    = t(rango) - info.t_esc;                 % tiempo relativo al escalon
qq    = q(rango);
qs    = valveid.media_movil(qq, VENTANA);

fig = figure('Name', 'Identificacion grafica - flujo', 'Position', [80 80 950 700]);

subplot(4,1,1:3); hold on; grid on;
plot(tt, qq, 'Color', [0.65 0.65 0.65], 'LineWidth', 1);
plot(tt, qs, 'Color', [0.20 0.45 0.70], 'LineWidth', 2);
plot([tt(1) tt(end)], [info.y0   info.y0],   'Color', [0.95 0.60 0.10], 'LineWidth', 1.5);
plot([tt(1) tt(end)], [info.yinf info.yinf], 'r', 'LineWidth', 1.5);
plot([tt(1) tt(end)], info.y0 + 0.283*info.dy*[1 1], '--', 'Color', [0.5 0.1 0.6]);
plot([tt(1) tt(end)], info.y0 + 0.632*info.dy*[1 1], '--', 'Color', [0.1 0.6 0.2]);

% recta tangente en el punto de inflexion
t_tan = linspace(info.t_corte_y0 - info.t_esc - 1, info.t_corte_yinf - info.t_esc + 1, 50);
y_tan = info.y_infl + info.pendiente * (t_tan + info.t_esc - info.t_infl);
plot(t_tan, y_tan, 'k:', 'LineWidth', 2);
plot(info.t_infl - info.t_esc, info.y_infl, 'ko', 'MarkerFaceColor', 'k', 'MarkerSize', 6);

ylim([info.y0 - 0.25*abs(info.dy), info.yinf + 0.25*abs(info.dy)]);
ylabel('Flujo [l/min]');
title('Identificacion grafica - flujo de salida');
legend({'medido', sprintf('suavizado (media movil %d)', VENTANA), ...
        sprintf('y0 = %.3f', info.y0), sprintf('yinf = %.3f', info.yinf), ...
        '28.3 %', '63.2 %', 'tangente', 'punto de inflexion'}, ...
        'Location', 'southeast');

subplot(4,1,4);
stairs(tt, u(rango), 'Color', [0.80 0.30 0.25], 'LineWidth', 1.8); grid on;
ylabel('Voltaje [V]'); xlabel('Tiempo desde el escalon [s]'); ylim([0 8]);

print(fig, '-dpng', '-r150', fullfile(aqui, 'figs', '02_identificacion_flujo.png'));

%% --- Respuesta al escalon: medida vs. los tres modelos ------------------
u_esc = repmat(info.u1, numel(rango), 1);
u_esc(1:5) = info.u0;

fig2 = figure('Name', 'Escalon: medida vs modelos', 'Position', [120 120 900 480]);
hold on; grid on;
plot(tt, qq, 'Color', [0.65 0.65 0.65], 'LineWidth', 1);
colores = {[0 0.35 0.85], [0.10 0.60 0.25], [0.85 0.15 0.15]};
etiq    = {'medido'};
for i = 1:numel(lista)
    yh = valveid.simular(lista{i}, u_esc, Ts, info.y0);
    plot(tt, yh, 'Color', colores{i}, 'LineWidth', 2);
    etiq{end+1} = lista{i}.metodo; %#ok<SAGROW>
end
xlabel('Tiempo desde el escalon [s]'); ylabel('Flujo [l/min]');
title('Respuesta al escalon: medida vs. modelos');
legend(etiq, 'Location', 'southeast');

print(fig2, '-dpng', '-r150', fullfile(aqui, 'figs', '02_escalon_modelos_flujo.png'));
fprintf('\n-> figuras guardadas en figs/02_identificacion_flujo.png y figs/02_escalon_modelos_flujo.png\n');
