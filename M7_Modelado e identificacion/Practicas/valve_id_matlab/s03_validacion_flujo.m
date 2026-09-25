%% =======================================================================
%  Inciso 4 - Validacion grafica de los modelos del FLUJO con la serie completa
%  Cada FOPDT se simula con el voltaje real medido (las 501 muestras) y se
%  compara contra el flujo medido: RMSE, MAE, FIT (%) y R2.
% ========================================================================
clear; clc;

aqui = fileparts(mfilename('fullpath'));
addpath(aqui);
if ~exist(fullfile(aqui, 'figs'), 'dir'), mkdir(fullfile(aqui, 'figs')); end

RUTA = fullfile(aqui, 'data', 'valveProp.xlsx');
Ts   = 1.0;

datos = valveid.cargar_datos(RUTA, Ts);
t = datos.t;  u = datos.u;  q = datos.q;

N_ESCALON = 3;
VENTANA   = 9;

idx   = valveid.indices_escalon(u);
info  = valveid.analizar_escalon(t, u, q, idx(N_ESCALON), VENTANA);
mods  = valveid.modelos_fopdt(info, 'flujo');
lista = {mods.Miller, mods.Analitico, mods.ZN};

%% --- Tabla comparativa ---------------------------------------------------
fprintf('\n=== Validacion sobre la serie completa (flujo de salida) ===\n');
T = valveid.tabla_metricas(lista, q, u, Ts);

fprintf('\nEcuaciones en diferencias (Ts = %.1f s):\n', Ts);
for i = 1:numel(lista)
    fprintf('  %-17s %s\n', [lista{i}.metodo ':'], valveid.tf_discreta(lista{i}, Ts));
end

%% --- Grafica de validacion ----------------------------------------------
fig = figure('Name', 'Validacion - flujo', 'Position', [80 80 1050 700]);

subplot(4,1,1:3); hold on; grid on;
plot(t, q, 'Color', [0.62 0.62 0.62], 'LineWidth', 1);
colores = {[0 0.35 0.85], [0.10 0.60 0.25], [0.85 0.15 0.15]};
etiq    = {'Real'};
for i = 1:numel(lista)
    plot(t, valveid.simular(lista{i}, u, Ts), 'Color', colores{i}, 'LineWidth', 1.8);
    etiq{end+1} = lista{i}.metodo; %#ok<SAGROW>
end
ylabel('Flujo [l/min]'); title('Validacion del modelo - flujo de salida');
legend(etiq, 'Location', 'southeast');

subplot(4,1,4);
stairs(t, u, 'Color', [0.80 0.30 0.25], 'LineWidth', 1.5); grid on;
ylabel('Voltaje [V]'); xlabel('Tiempo [s]'); ylim([0 8]);

print(fig, '-dpng', '-r150', fullfile(aqui, 'figs', '03_validacion_flujo.png'));

%% --- Residuos del mejor modelo -------------------------------------------
[~, mejor] = max(T(:, 5));              % columna 5 = FIT %
m_best = lista{mejor};
res    = q - valveid.simular(m_best, u, Ts);

fprintf('\nMejor ajuste: %s (FIT = %.2f %%)\n', m_best.metodo, T(mejor, 5));
fprintf('Residuo: media = %.4f, desviacion estandar = %.4f l/min\n', mean(res), std(res));

fig2 = figure('Name', 'Residuos', 'Position', [120 120 950 400]);
hold on; grid on;
plot(t, res, 'Color', [0.45 0.15 0.65], 'LineWidth', 1);
plot([t(1) t(end)], [0 0], 'k', 'LineWidth', 1);
xlabel('Tiempo [s]'); ylabel('Error [l/min]');
title(sprintf('Error de prediccion - %s', m_best.metodo));

print(fig2, '-dpng', '-r150', fullfile(aqui, 'figs', '03_residuos_flujo.png'));

fprintf(['\n-> figuras guardadas en figs/03_validacion_flujo.png y figs/03_residuos_flujo.png\n\n' ...
         'Observaciones esperables:\n' ...
         '  * El flujo tiene bastante ruido de medicion (sigma ~ 0.04 l/min en\n' ...
         '    estacionario), asi que un FIT de 55-60 %% es un buen resultado para\n' ...
         '    un modelo de primer orden con tiempo muerto.\n' ...
         '  * La valvula es no lineal: la ganancia entre 2 y 3 V es ~0.5, mientras\n' ...
         '    que entre 2 y 6 V es ~0.23. El modelo lineal solo vale alrededor del\n' ...
         '    punto de operacion en el que se identifico.\n']);
