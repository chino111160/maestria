% Practica 2 APE - Parte B, pasos 3-4 y Reto: respuesta al escalon de voltaje del motor DC
% Escalon V1 -> V2 dentro de la region lineal. En el Reto (conFreno = true) frenar a mano
% el motor 1-2 s hacia la mitad del registro.

V1 = 1;  V2 = 3;                 % dentro de la region lineal hallada en p2_barrido_estatico
tPre = 0.5;  tTot = 5;           % s con V1 antes del escalon / duracion total del registro
fsAdq = 10000;  ppr = 36;
ventana = 0.02;                  % s por dato de velocidad (Ts del modelo): compromiso ruido/resolucion
conFreno = true;                % true en el Reto
archivo = 'epc_p2_conFreno.mat'; % 'epc_p2_conFreno.mat' en el Reto

if exist('d', 'var'), clear d; end     % liberar hardware de una corrida anterior interrumpida

d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");   % ctr0 no sirve: no admite lectura con reloj junto a ao0
% Partido en dos tramos (antes/despues de la mitad) para poder avisar "FRENAR AHORA"
% en el instante exacto, en vez de que el usuario cuente segundos a ciegas.
tMitad = tTot/2;
u1 = [V1*ones(round(tPre*fsAdq),1); V2*ones(round((tMitad-tPre)*fsAdq),1)];
u2 = V2*ones(round((tTot-tMitad)*fsAdq),1);

try
    readwrite(d, V1*ones(round(3*fsAdq),1));           % lleva el motor a V1 (se descarta)
    if conFreno
        fprintf('Prepara la mano sobre el eje del motor.\n');
    end
    fprintf('El registro inicia en 3 s...\n');  pause(3);
    y1 = readwrite(d, u1, "OutputFormat", "Matrix");
    if conFreno
        fprintf('*** FRENAR AHORA (1-2 s) ***\n');
    end
    y2 = readwrite(d, u2, "OutputFormat", "Matrix");
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));               % motor a 0 V
y = [y1; y2];
u = [u1; u2];

[w, tw] = velocidad_encoder(y, fsAdq, ppr, ventana);
save(archivo, 'y', 'u', 'w', 'tw', 'ventana', 'fsAdq', 'ppr', 'V1', 'V2', 'conFreno');

figure;
subplot(2,1,1); plot((0:numel(y)-1)'/fsAdq, y); grid on; ylabel('ai1 (V)'); title('Senal cruda del encoder')
subplot(2,1,2); plot(tw, w); grid on; xlabel('t (s)'); ylabel('w (rad/s)')
title(sprintf('Velocidad (ventana %.0f ms), escalon %.1f -> %.1f V', ventana*1000, V1, V2))
