% PROYECTO FINAL - PRUEBA DE VIDA del motor DC del EPC con la NI myDAQ.
% Conexiones: ENCODER MDC -> DIO 0 (entrada de ctr0) ; DGND (myDAQ) -> GND (EPC) ;
%             ao0 -> MOTOR DC IN ; AGND (myDAQ) -> otro GND (EPC). Fuente de 12 V conectada al final.
% Si no cuenta pulsos con el motor girando, mover el cable del encoder a DIO 1 y luego a DIO 2.
% Aplica 0, 1, 2 y 3 V y cuenta los pulsos del encoder con el contador de hardware (EdgeCount).
% Termina siempre con 0 V en ao0.
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
for V = [0 1 2 3]
    write(d, V);  pause(1);                          % el motor llega a su velocidad
    c0 = read(d, "OutputFormat", "Matrix");  t0 = tic;
    pause(2);
    c1 = read(d, "OutputFormat", "Matrix");  T = toc(t0);
    fprintf('V = %.1f V : %d pulsos en %.2f s -> %.0f pulsos/s\n', V, c1 - c0, T, (c1 - c0)/T);
end
write(d, 0);

function apagar(d)
    try, write(d, 0); catch, end
end
