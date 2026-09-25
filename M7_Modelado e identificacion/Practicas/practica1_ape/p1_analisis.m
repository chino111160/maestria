% Practica 1 APE - analisis estadistico (Parte A con valveProp.txt y Parte B con el EPC)
% Requiere Signal Processing Toolbox (periodogram). Ejecutar por secciones.
%
% Si el tramo elegido aun deriva (la planta sigue enfriandose), la varianza y la ACF crudas
% miden la deriva y no el ruido del sensor. Por eso se reportan la varianza cruda y la varianza
% sin tendencia, y con quitarTendencia = true la ACF y el periodograma se calculan sin tendencia.
% Comparar ambas en el informe es parte de la respuesta a P1 y P3.

quitarTendencia = true;
carpeta = fileparts(mfilename('fullpath'));

%% Parte A - datos de ejemplo (valveProp.txt, columna 3 = flujo, Ts = 1 s)
A = load(fullfile(carpeta, '..', '..', 'valveProp.txt'));
yA = A(:,3);
[muA, vcA, vsA] = caracterizar(yA, 1, 'Parte A - valvula (flujo)', 40, quitarTendencia);

%% Parte B - EPC, ultimos 30 s del enfriamiento sin ventilador
load(fullfile(carpeta, 'epc_p1_sinVent.mat'), 'Tc', 'fs');
N   = 30*fs;
seg = Tc(end-N+1:end);
[muB, vcB, vsB] = caracterizar(seg, fs, 'Parte B - EPC (ruido de medicion)', 40, quitarTendencia);
fprintf('Deriva del tramo B: %.3f (primera menos ultima muestra)\n', seg(1) - seg(end));

%% Tabla comparativa
fprintf('\n%-28s %10s %16s %18s\n', 'Serie', 'media', 'varianza cruda', 'var. sin tendencia');
fprintf('%-28s %10.4f %16.6f %18.6f\n', 'Ejemplo (valvula, flujo)', muA, vcA, vsA);
fprintf('%-28s %10.4f %16.6f %18.6f\n', 'EPC (tramo final)', muB, vcB, vsB);

function [mu, vc, vs] = caracterizar(y, fs, etiqueta, maxLag, quitar)
    y  = y(:);
    mu = mean(y);
    vc = var(y);
    yd = detrend(y, 1);
    vs = var(yd);
    if quitar, s = yd; sufijo = ' (sin tendencia)'; else, s = y - mu; sufijo = ''; end
    [acf, lags] = xcorr(s, maxLag, 'coeff');
    banda = 1.96/sqrt(numel(y));
    figure('Name', etiqueta);
    subplot(3,1,1); plot((0:numel(y)-1)/fs, y); grid on
    xlabel('t (s)'); title([etiqueta ' - serie'])
    subplot(3,1,2); stem(lags(lags>=0), acf(lags>=0)); grid on; hold on
    yline([banda -banda], 'r--'); xlabel('rezago'); title(['ACF' sufijo ' (banda 95%)'])
    subplot(3,1,3); periodogram(s, [], [], fs); title(['Periodograma' sufijo])
end
