% Practica 2 APE - avance del proyecto final: preprocesamiento + modelo estocastico preliminar
% Por defecto usa los datos de la Practica 1 (planta termica, tramo estacionario = ruido del sensor).
% Si el equipo definio otro dataset, adaptar solo la seccion "Datos".
% Si el tramo aun deriva, quitar la tendencia (gradoTendencia = 1): en simulacion, dejarla
% infla el FIT de validacion en ~4.6 puntos sin cambiar el orden ni la blancura de los residuos.
% No estimar la tendencia solo con datos de estimacion y extrapolarla: empeora mucho el FIT.

%% Datos
carpeta = fileparts(mfilename('fullpath'));
load(fullfile(carpeta, '..', 'practica1_ape', 'epc_p1_sinVent.mat'), 'Tc', 'fs');
x = Tc(end-30*fs+1:end);                 % ultimos 30 s del enfriamiento

%% Preprocesamiento (documentar cada decision en el informe)
fprintf('Valores atipicos detectados: %d de %d\n', sum(isoutlier(x, 'movmedian', fs)), numel(x));
x  = filloutliers(x, 'linear', 'movmedian', fs);
r  = 1;                                  % factor de decimacion (subir si el muestreo sobra)
if r > 1, x = decimate(x, r); end
Ts = r/fs;
ne = round(0.7*numel(x));                % separacion 70/30 en el tiempo
gradoTendencia = 2;                      % 0 = solo restar media; 1 = lineal; 2 = cuadratica (probando
                                          % si mejora el FIT: el enfriamiento real es exponencial,
                                          % no lineal, sobre una ventana de 30 s)
if gradoTendencia == 0
    x = x - mean(x(1:ne));               % el FIT resulta inflado si el tramo deriva
else
    x = detrend(x, gradoTendencia);      % quita la deriva del enfriamiento antes de separar 70/30
end
ze = iddata(x(1:ne),     [], Ts);
zv = iddata(x(ne+1:end), [], Ts);

%% Seleccion de orden por AIC (AR y ARMA)
aicAR = zeros(1, 6);
for na = 1:6, aicAR(na) = aic(ar(ze, na, 'yw')); end
[~, nAR] = min(aicAR);
aicARMA = inf(4, 3);
for na = 1:4
    for nc = 1:3
        aicARMA(na, nc) = aic(armax(ze, [na nc]));
    end
end
[~, iMin] = min(aicARMA(:));  [naM, ncM] = ind2sub(size(aicARMA), iMin);
fprintf('AR: orden %d ; ARMA: (%d,%d)\n', nAR, naM, ncM);

%% Validacion con datos no usados en el ajuste
mAR   = ar(ze, nAR, 'yw');
mARMA = armax(ze, [naM ncM]);
[~, fAR]   = compare(zv, mAR,   1);
[~, fARMA] = compare(zv, mARMA, 1);
fprintf('FIT validacion (1 paso): AR = %.1f%%, ARMA = %.1f%%\n', fAR, fARMA);
figure; compare(zv, mAR, mARMA, 1);
figure; resid(zv, mARMA);                % blancura y correlacion de residuos (banda 95 %)
