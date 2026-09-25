% Practica 1 APE - Reto: efecto del ventilador como perturbacion
% Usa epc_p1_conVent.mat (ventilador encendido en los ultimos 60 s).
% Tramo sin ventilador: 90-120 s ; tramo con ventilador: 150-180 s (estadisticos).
% Constante de tiempo: ajuste exponencial a 60-120 s (sin) y 120-180 s (con).
%
% Ambos tramos derivan (la planta se sigue enfriando). Comparar la varianza cruda mezclaria la
% deriva con el ruido, y hasta podria invertir la conclusion; por eso se compara la varianza
% despues de restar un polinomio de grado gr.

gr = 2;                                     % grado del polinomio de deriva a restar
carpeta = fileparts(mfilename('fullpath'));
load(fullfile(carpeta, 'epc_p1_conVent.mat'), 'Tc', 't', 'fs');

sinV = Tc(90*fs+1  : 120*fs);
conV = Tc(150*fs+1 : 180*fs);
sinD = detrend(sinV, gr);
conD = detrend(conV, gr);
fprintf('%-18s %10s %16s %18s\n', 'Tramo', 'media', 'varianza cruda', 'var. sin tendencia');
fprintf('%-18s %10.4f %16.6f %18.6f\n', 'sin ventilador', mean(sinV), var(sinV), var(sinD));
fprintf('%-18s %10.4f %16.6f %18.6f\n', 'con ventilador', mean(conV), var(conV), var(conD));

figure;
subplot(2,1,1); periodogram(sinD, [], [], fs); title('Periodograma sin ventilador (sin tendencia)')
subplot(2,1,2); periodogram(conD, [], [], fs); title('Periodograma con ventilador (sin tendencia)')

tauSin = ajustar_tau(Tc(60*fs+1  : 120*fs), fs);
tauCon = ajustar_tau(Tc(120*fs+1 : 180*fs), fs);
fprintf('\nConstante de tiempo de enfriamiento: sin = %.1f s, con = %.1f s\n', tauSin, tauCon);

figure; plot(t, Tc); grid on; hold on
xline([60 120], 'k--'); xlabel('Tiempo (s)'); ylabel('Temperatura (^oC)')
title('Reto: perturbacion por ventilador (ultimos 60 s)')

function tau = ajustar_tau(yy, fs)
    % Ajuste y(t) = a + b*exp(-t/tau): para cada tau, a y b salen por minimos cuadrados lineales;
    % solo se optimiza tau (busqueda acotada, robusta).
    yy = yy(:);
    tt = (0:numel(yy)-1)' / fs;
    sse = @(tau) sum((yy - [ones(size(tt)) exp(-tt/tau)] * ([ones(size(tt)) exp(-tt/tau)] \ yy)).^2);
    tau = fminbnd(sse, 0.5, 20*tt(end));
end
