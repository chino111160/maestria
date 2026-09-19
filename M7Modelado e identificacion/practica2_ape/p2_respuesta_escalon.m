% Practica 2 APE - Parte B, pasos 3-4 y Reto: respuesta al escalon de voltaje del motor DC
% Escalon V1 -> V2 dentro de la region lineal. En el Reto (conFreno = true) frenar a mano
% el motor 1-2 s hacia la mitad del registro.

V1 = 1;  V2 = 3;                 % dentro de la region lineal hallada en p2_barrido_estatico
tPre = 0.5;  tTot = 5;           % s con V1 antes del escalon / duracion total del registro
fsAdq = 10000;  ppr = 36;
ventana = 0.02;                  % s por dato de velocidad (Ts del modelo): compromiso ruido/resolucion
conFreno = false;                % true en el Reto
archivo = 'epc_p2_sinFreno.mat'; % 'epc_p2_conFreno.mat' en el Reto

d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");
u = [V1*ones(round(tPre*fsAdq),1); V2*ones(round((tTot-tPre)*fsAdq),1)];

try
    readwrite(d, V1*ones(round(3*fsAdq),1));           % lleva el motor a V1 (se descarta)
    if conFreno
        fprintf('Registro de %.0f s: frenar a mano 1-2 s hacia la mitad (t = %.1f s).\n', tTot, tTot/2);
    end
    fprintf('El registro inicia en 3 s...\n');  pause(3);
    y = readwrite(d, u, "OutputFormat", "Matrix");
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));               % motor a 0 V

[w, tw] = velocidad_encoder(y, fsAdq, ppr, ventana);
save(archivo, 'y', 'u', 'w', 'tw', 'ventana', 'fsAdq', 'ppr', 'V1', 'V2', 'conFreno');

figure;
subplot(2,1,1); plot((0:numel(y)-1)'/fsAdq, y); grid on; ylabel('ai1 (V)'); title('Senal cruda del encoder')
subplot(2,1,2); plot(tw, w); grid on; xlabel('t (s)'); ylabel('w (rad/s)')
title(sprintf('Velocidad (ventana %.0f ms), escalon %.1f -> %.1f V', ventana*1000, V1, V2))
