% Practica 2 APE - Parte B, paso 2 (VERSION 2, para repetir en el taller): curva estatica voltaje-velocidad.
% NO se uso para los datos del informe (esos salieron de p2_barrido_estatico.m). No probado con el equipo.
%
% Que cambia respecto a p2_barrido_estatico.m:
%  1) La velocidad se calcula por VENTANAS CORTAS (50 ms) y luego se promedia. El script original
%     contaba los pulsos con un solo umbral sobre todo el segundo de medicion; con pulsos de ~0.09 V
%     basta una deriva pequena de la linea base para perder pulsos (sospecha de por que dio 138 rad/s
%     a 3 V cuando el escalon dio 362 rad/s).
%  2) Muestreo de 20 kHz (antes 10 kHz): a 3 V hay ~2100 pulsos/s y a 10 kHz solo caben ~4.8 muestras
%     por pulso (la regla del script es pulsos < fs/8 = 1250 Hz). Con 20 kHz la regla sube a 2500 Hz.
%  3) Guarda la deriva de la linea base y la frecuencia de pulsos de cada voltaje, para poder
%     diagnosticar si algo falla.
%  4) Guarda en epc_p2_estatico_v2.mat (no pisa los datos del informe).
%
% CALIBRACION con cronometro (hacer una vez, antes del barrido): con el motor a 3 V, marcar el eje con
% cinta y contar vueltas durante 10 s (o grabar el eje en camara lenta con el celular). Comparar:
%   vueltas/10 s * 2*pi   contra   w que imprime este script a 3 V.
% Si difieren mas de ~10 %, no reportar valores absolutos sin explicar la diferencia.

fsAdq = 20000;  ppr = 36;
ventana = 0.05;                  % s por dato de velocidad dentro de cada medicion
Vs = 0:0.25:5;
tAsent = 1.5;  tMed = 1;
Vlin = 0.6;  VlinSup = 3.25;     % ajustar mirando la curva

if exist('d', 'var'), clear d; end
d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");
nA = round(tAsent*fsAdq);  nM = round(tMed*fsAdq);
wss = zeros(size(Vs));  deriva = zeros(size(Vs));  fpulso = zeros(size(Vs));

try
    for k = 1:numel(Vs)
        y  = readwrite(d, Vs(k)*ones(nA+nM,1), "OutputFormat", "Matrix");
        ym = y(nA+1:end);
        wv = velocidad_encoder(ym, fsAdq, ppr, ventana);   % velocidad por ventanas de 50 ms
        wss(k)    = mean(wv);                               % velocidad en regimen = promedio
        deriva(k) = max(movmean(ym, round(0.01*fsAdq))) - min(movmean(ym, round(0.01*fsAdq)));  % V
        fpulso(k) = wss(k)*ppr/(2*pi);                      % Hz
        fprintf('V = %.2f V -> w = %.2f rad/s (%.0f Hz de pulsos, deriva %.3f V, %.1f muestras/pulso)\n', ...
            Vs(k), wss(k), fpulso(k), deriva(k), fsAdq/max(fpulso(k), eps));
    end
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));         % motor a 0 V

idx  = Vs >= Vlin & Vs <= VlinSup;
p    = polyfit(Vs(idx), wss(idx), 1);
Varr = -p(2)/p(1);
kArr = find(wss > 0.05*max(wss), 1);
fprintf('\nPendiente = %.2f rad/s/V ; V de arranque extrapolado = %.2f V\n', p(1), Varr);
fprintf('Primer voltaje con w > 5%% del maximo: %.2f V (zona muerta por debajo)\n', Vs(kArr));
fprintf('Region lineal usada para el ajuste: %.2f - %.2f V\n', Vlin, VlinSup);
if any(fpulso > fsAdq/8), warning('Hay voltajes con pulsos > fs/8: subir fsAdq.'); end

figure; plot(Vs, wss, 'o-'); grid on; hold on
plot(Vs(idx), polyval(p, Vs(idx)), 'r--', 'LineWidth', 1.5)
xlabel('Voltaje de accionamiento (V)'); ylabel('Velocidad estacionaria (rad/s)')
title('Curva estatica del motor DC del EPC (v2)'); legend('medida', 'ajuste lineal', 'Location', 'northwest')
save('epc_p2_estatico_v2.mat', 'Vs', 'wss', 'p', 'Vlin', 'VlinSup', 'deriva', 'fpulso', 'fsAdq', 'ventana');
