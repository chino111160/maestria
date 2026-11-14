% PRACTICA 5 APE - Parte B (opcional): datos FRESCOS del motor DC (NI myDAQ + EPC)
% Un registro nuevo de 500 ventanas de Ts = 20 ms (10 s) con una PRBS corta de 1 V <-> 3 V que NO se uso en
% las Practicas 3 y 4 (otra toma del registro de desplazamiento y otra semilla). Se guarda en epc_p5_fresco.mat.
% Cableado igual que en las Practicas 3 y 4: ao0 -> MOTOR DC IN ; encoder -> ai1+ ; ai1- -> GND del EPC ;
% y AGND de la myDAQ unido a GND del EPC. Motor libre (sin frenar).
% La lectura arranca ~49 ms despues de la salida: se corrige con p3_alinear en el analisis.

addpath(fullfile(fileparts(mfilename('fullpath')), '..', 'practica3_ape'));   % prbs_lfsr, velocidad_encoder
Vbajo = 1;  Valto = 3;
Ts = 0.02;  fsAdq = 20000;  ppr = 36;
N = 500;  nVent = round(Ts*fsAdq);  nPad = 5;  tPrevia = 3;

if exist('d', 'var'), clear d; end                 % liberar hardware de una corrida anterior interrumpida
d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");

sF = prbs_lfsr(N, 10, 3, 777);                      % otra toma (3) y otra semilla (777) que las de las Practicas 3 y 4
uF = Vbajo + (Valto - Vbajo)*(sF + 1)/2;

try
    readwrite(d, mean(uF)*ones(round(tPrevia*fsAdq),1));            % motor estabilizado (se descarta)
    fprintf('Registrando: PRBS fresca (%.1f s)...\n', N*Ts);
    yF = readwrite(d, [repelem(uF, nVent); uF(end)*ones(nPad*nVent, 1)], "OutputFormat", "Matrix");
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));            % motor a 0 V
yF = yF(:);
wF = velocidad_encoder(yF(1:N*nVent), fsAdq, ppr, Ts);   wF = wF(:);      % velocidad SIN alinear (vista rapida)
yF = single(yF);
save('epc_p5_fresco.mat', 'uF', 'wF', 'yF', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto', 'nPad');
fprintf('Guardado epc_p5_fresco.mat ; w medio = %.1f rad/s, desv = %.1f rad/s (sin alinear)\n', mean(wF), std(wF));

figure; t = (0:N-1)'*Ts;
subplot(2,1,1); stairs(t, uF); grid on; ylabel('u (V)'); title('PRBS fresca (sin alinear)')
subplot(2,1,2); plot(t, wF); grid on; ylabel('w (rad/s)'); xlabel('t (s)');
