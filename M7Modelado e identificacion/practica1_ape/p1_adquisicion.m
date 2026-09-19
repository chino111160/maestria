% Practica 1 APE - adquisicion del escalon de temperatura (Parte B y Reto)
% Secuencia: LED encendido 60 s -> LED apagado 60 s -> LED apagado 60 s
% (con ventilador encendido solo si usarVentilador = true, para el Reto).
% Logica inversa: false = encendido, true = apagado.
% NUNCA dejar el LED encendido mas de 2 min por encima de 80 C.

usarVentilador = false;                       % true para el Reto
archivo = 'epc_p1_sinVent.mat';               % epc_p1_conVent.mat para el Reto

d = daq("ni");
d.Rate = 100;
addinput(d,  "myDAQ1", "ai0", "Voltage");              % TEMP OUT
addoutput(d, "myDAQ1", "port0/line0", "Digital");      % TEMP IN (LED)
addoutput(d, "myDAQ1", "port0/line1", "Digital");      % VENTILAD IN

try
    write(d, [false true]);                            % LED ON, ventilador OFF
    V1 = read(d, seconds(60), "OutputFormat", "Matrix");
    write(d, [true true]);                             % LED OFF (enfriamiento natural)
    V2 = read(d, seconds(60), "OutputFormat", "Matrix");
    write(d, [true ~usarVentilador]);                  % ventilador ON si es el Reto
    V3 = read(d, seconds(60), "OutputFormat", "Matrix");
catch ME
    stop(d); write(d, [true true]);                    % estado seguro
    rethrow(ME)
end
stop(d); write(d, [true true]);                        % estado seguro

fs = d.Rate;
Tc = [V1; V2; V3] * 100;                               % C = V * 100
t  = (0:numel(Tc)-1)' / fs;
save(archivo, 'Tc', 't', 'fs', 'usarVentilador');

figure; plot(t, Tc); grid on
xlabel('Tiempo (s)'); ylabel('Temperatura (^oC)')
title('Respuesta de la planta termica del EPC')
