%% =======================================================================
%  Inciso 1 - Lectura del archivo y reconocimiento de las columnas
%  -----------------------------------------------------------------------
%  Columna 1: voltaje de control [V]      -> entrada    u
%  Columna 2: flujo de salida [l/min]     -> salida     q   (incisos 2, 3, 4)
%  Columna 3: posicion de valvula [rad]   -> salida     x   (inciso 5)
%  Tiempo de muestreo Ts = 1 s
% ========================================================================
clear; clc;

aqui = fileparts(mfilename('fullpath'));
addpath(aqui);                                   % para ver el paquete +valveid
if ~exist(fullfile(aqui, 'figs'), 'dir'), mkdir(fullfile(aqui, 'figs')); end

RUTA = fullfile(aqui, 'data', 'valveProp.xlsx');
Ts   = 1.0;

datos = valveid.cargar_datos(RUTA, Ts);
t = datos.t;  u = datos.u;  q = datos.q;  x = datos.x;

%% --- Resumen del registro ----------------------------------------------
fprintf('\n=== Archivo leido ===\n');
fprintf('Ruta       : %s\n', RUTA);
fprintf('Columnas   : %s\n', strjoin(datos.encabezados, ' | '));
fprintf('Muestras   : %d   (t = 0 ... %.0f s, Ts = %.1f s)\n', numel(t), t(end), Ts);
fprintf('Voltaje u  : min %.2f V, max %.2f V, niveles [%s]\n', ...
        min(u), max(u), num2str(unique(u)'));
fprintf('Flujo q    : min %.3f, max %.3f l/min\n', min(q), max(q));
fprintf('Posicion x : min %.3f, max %.3f rad\n', min(x), max(x));

%% --- Escalones presentes en el experimento ------------------------------
idx = valveid.indices_escalon(u);
fprintf('\n=== Escalones detectados ===\n');
fprintf('  #   k      t [s]    u_antes -> u_despues   duracion\n');
for i = 1:numel(idx)
    k = idx(i);
    [~, kf] = valveid.segmento_escalon(u, k);
    fprintf('  %-3d %-6d %-8.0f %.0f V -> %.0f V             %d s\n', ...
            i, k, t(k-1), u(k-1), u(k), kf - k + 1);
end
fprintf(['\n  Sugerencia: el escalon #3 (k = 132, 2 V -> 6 V) es el mejor para identificar:\n' ...
         '  el escalon se aplica en t = 130 s (primera muestra a 6 V en t = 131 s) y\n' ...
         '  viene precedido de un tramo estacionario largo y limpio.\n']);

%% --- Grafica de las series completas ------------------------------------
fig = figure('Name', 'Series completas', 'Position', [80 80 950 720]);

subplot(3,1,1);
plot(t, q, 'Color', [0.20 0.45 0.70], 'LineWidth', 1); grid on;
ylabel('Flujo [l/min]'); title('Flujo de salida');

subplot(3,1,2);
plot(t, x, 'Color', [0.15 0.55 0.35], 'LineWidth', 1.4); grid on;
ylabel('Posicion [rad]'); title('Posicion de la valvula');

subplot(3,1,3);
stairs(t, u, 'Color', [0.80 0.30 0.25], 'LineWidth', 1.5); grid on;
ylabel('Voltaje [V]'); xlabel('Tiempo [s]'); title('Voltaje de control');
ylim([0 8]);

print(fig, '-dpng', '-r150', fullfile(aqui, 'figs', '01_series_completas.png'));
fprintf('\n-> figura guardada en figs/01_series_completas.png\n');
