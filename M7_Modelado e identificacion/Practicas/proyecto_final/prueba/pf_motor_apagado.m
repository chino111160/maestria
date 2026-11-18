% PROYECTO FINAL - MANTENER EL MOTOR APAGADO (todo con terminales digitales).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND -> GND (EPC).
% Escribe 0 en DIO 1 una sola vez y cada segundo muestra los pulsos/s del encoder (DIO 0).
% Conecta la fuente de 12 V con el script corriendo. Si el motor esta parado, debe salir ~0 pulsos/s.
% Detener con Ctrl+C (la salida queda en 0).
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
write(d, 0);
c0 = read(d, "OutputFormat", "Matrix");  t0 = tic;
while true
    pause(1);                                  % el 0 se escribio una sola vez, arriba
    c1 = read(d, "OutputFormat", "Matrix");  T = toc(t0);
    fprintf('Motor apagado (DIO 1 = 0): %.0f pulsos/s\n', (c1 - c0)/T);
    c0 = c1;  t0 = tic;
end

function apagar(d)
    try, write(d, 0); catch, end
end
