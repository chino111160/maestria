% PROYECTO FINAL - PRUEBA DE VIDA del motor DC del EPC con la NI myDAQ, TODO CON TERMINALES DIGITALES.
% Conexiones: DIO 1 (salida digital) -> MOTOR DC IN ; ENCODER MDC -> DIO 0 (entrada de ctr0) ; DGND (myDAQ) -> GND (EPC).
% Fuente de 12 V del EPC conectada al final.
% Una salida digital solo da 0 V o 5 V: el motor esta apagado (0) o a plena velocidad (1).
% Secuencia: apagado 2 s, encendido 3 s, apagado 2 s. Cuenta los pulsos del encoder con el contador de hardware (EdgeCount).
% Si no cuenta pulsos con el motor girando, mover el cable del encoder a DIO 2 (o a DIO 1 y la salida al DIO 0 de arriba).
% Termina siempre con la salida en 0.
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
estados = [0 1 0];  duracion = [2 3 2];
for k = 1:3
    write(d, estados(k));  pause(0.5);               % el motor llega a su estado
    c0 = read(d, "OutputFormat", "Matrix");  t0 = tic;
    pause(duracion(k) - 0.5);
    c1 = read(d, "OutputFormat", "Matrix");  T = toc(t0);
    fprintf('Motor %s : %d pulsos en %.2f s -> %.0f pulsos/s\n', ternario(estados(k), 'ENCENDIDO', 'apagado'), c1 - c0, T, (c1 - c0)/T);
end
write(d, 0);

function apagar(d)
    try, write(d, 0); catch, end
end

function s = ternario(c, a, b)
    if c, s = a; else, s = b; end
end
