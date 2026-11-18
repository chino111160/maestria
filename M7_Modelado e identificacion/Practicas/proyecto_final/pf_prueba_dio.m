% PROYECTO FINAL - DIAGNOSTICO: ¿llega la señal del encoder a la linea digital DIO? (sin usar el contador ctr0). Necesita el equipo.
% Cableado: ENCODER MDC -> DIO <linea> ; GND del EPC -> DGND (el terminal ANTES de 5V; NUNCA a 5V) ; AO0 -> MOTOR DC IN ; AGND -> GND del EPC.
% Lee la linea digital muestra a muestra: con el motor parado (0 V) debe quedarse fija; con el motor girando (1.5 V) debe cambiar
% muchas veces (el encoder da ~600 pulsos por segundo). Cambia 'linea' si el cable azul esta en otro DIO.
clear; clc;
linea = 0;
daqreset;                                              % libera la myDAQ si una corrida anterior dejo objetos abiertos
dio = daq("ni");  addinput(dio, "myDAQ1", "port0/line" + linea, "Digital");
ao  = daq("ni");  addoutput(ao, "myDAQ1", "ao0", "Voltage");
limpiar = onCleanup(@() cierre(ao));
for V = [0 1.5]
    write(ao, V);  pause(1.5);                           % deja que el motor llegue a su velocidad
    N = 3000;  x = zeros(N,1);  t0 = tic;
    for k = 1:N, x(k) = read(dio, "OutputFormat", "Matrix"); end
    T = toc(t0);
    fprintf('V = %.1f V : %d lecturas en %.2f s (%.0f lecturas/s) ; nivel alto %.0f %% ; cambios de nivel = %d\n', V, N, T, N/T, 100*mean(x), sum(diff(x) ~= 0));
end
write(ao, 0);
disp('Con 0 V: cambios ~0.  Con 1.5 V: muchos cambios (cientos) = la señal del encoder SI llega a DIO.');
disp('Si con 1.5 V tambien da 0 cambios: revisar DGND (no 5V), que el azul este en el DIO elegido y que el EPC este encendido.');

function cierre(ao)
    try, write(ao, 0); catch, end
end
