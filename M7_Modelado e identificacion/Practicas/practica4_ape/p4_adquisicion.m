% PRACTICA 4 APE - Parte B: adquisicion del motor DC a voltaje CONSTANTE (NI myDAQ + EPC)
% Se guardan DOS registros de 250 ventanas de Ts = 20 ms (5 s cada uno) en epc_p4_kalman.mat:
%   1) voltaje CONSTANTE de 2 V (lo que pide el manual)            -> uC, yC (senal cruda), wC
%   2) escalon de 2 V a 3 V a los 2 s (para ver al filtro SEGUIR un cambio) -> uS, yS, wS
% Cableado igual que en la Practica 3: ao0 -> MOTOR DC IN ; encoder -> ai1+ ; ai1- -> GND del EPC ;
% y AGND de la myDAQ unido a GND del EPC (sin ese cable el motor gira a tope sin obedecer a ao0).
% 2 V es el centro de la PRBS de la Practica 3 (1 V <-> 3 V): ahi el modelo identificado es valido.
% La lectura arranca ~49 ms despues de la salida (se corrige con p3_alinear en el analisis).

addpath(fullfile(fileparts(mfilename('fullpath')), '..', 'practica3_ape'));   % velocidad_encoder.m y p3_alinear.m
Vc = 2;  Vbajo = 2;  Valto = 3;             % [V] constante del registro 1 y niveles del escalon
Ts = 0.02;  fsAdq = 20000;  ppr = 36;
N = 250;                                     % ventanas por registro (5 s)
nVent = round(Ts*fsAdq);  nPad = 5;  tPrevia = 3;

if exist('d', 'var'), clear d; end           % liberar hardware de una corrida anterior interrumpida
d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");

uC = Vc*ones(N,1);
uS = [Vbajo*ones(100,1); Valto*ones(N-100,1)];

try
    [yC, wC] = registrar(d, uC, nVent, fsAdq, ppr, Ts, tPrevia, nPad, 'voltaje constante de 2 V');
    [yS, wS] = registrar(d, uS, nVent, fsAdq, ppr, Ts, tPrevia, nPad, 'escalon 2 V -> 3 V');
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));     % motor a 0 V

yC = single(yC);  yS = single(yS);
save('epc_p4_kalman.mat', 'uC', 'wC', 'yC', 'uS', 'wS', 'yS', 'Ts', 'fsAdq', 'ppr', 'nPad');
fprintf('Guardado epc_p4_kalman.mat\n');
fprintf('Vista rapida (sin alinear): w medio = %.1f rad/s, desv = %.2f rad/s (registro constante)\n', mean(wC), std(wC));

figure;
t = (0:N-1)'*Ts;
subplot(2,1,1); plot(t, wC, '.-'); grid on; ylabel('w (rad/s)'); title('Registro 1: voltaje constante 2 V (sin alinear)')
subplot(2,1,2); plot(t, wS, '.-'); grid on; ylabel('w (rad/s)'); xlabel('t (s)'); title('Registro 2: escalon 2 V -> 3 V')

function [y, w] = registrar(d, u, nVent, fsAdq, ppr, Ts, tPrevia, nPad, texto)
% Lleva el motor al voltaje inicial 3 s, avisa y registra una secuencia u (un nivel por ventana).
    readwrite(d, u(1)*ones(round(tPrevia*fsAdq),1));        % motor estabilizado (se descarta)
    fprintf('Registrando: %s (%.1f s)...\n', texto, numel(u)*Ts);
    uRapida = [repelem(u, nVent); u(end)*ones(nPad*nVent, 1)];
    y = readwrite(d, uRapida, "OutputFormat", "Matrix");
    y = y(:);
    w = velocidad_encoder(y(1:numel(u)*nVent), fsAdq, ppr, Ts);
    w = w(:);
    if numel(w) ~= numel(u)
        error('Se esperaban %d ventanas y salieron %d', numel(u), numel(w));
    end
end
