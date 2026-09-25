% Practica 1 APE - adquisicion del escalon de temperatura (Parte B y Reto)
% Secuencia: LED encendido 60 s -> LED apagado 60 s -> LED apagado 60 s
% (con ventilador encendido solo si usarVentilador = true, para el Reto).
% Logica inversa: false = encendido, true = apagado.
% NUNCA dejar el LED encendido mas de 2 min por encima de 80 C.

usarVentilador = true;                       % true para el Reto
archivo = 'epc_p1_conVent.mat';               % epc_p1_conVent.mat para el Reto

% Liberar objetos daq que hayan quedado reservando el hardware de una corrida
% anterior interrumpida (mismo sintoma: error "Hardware is reserved...").
if exist('dOut', 'var'), clear dOut; end
if exist('dIn',  'var'), clear dIn;  end

% Dos objetos daq separados: las lineas digitales del myDAQ solo admiten
% operacion "on-demand" (sin reloj), por lo que no pueden compartir objeto
% con la entrada analogica cuando se pide un read(d, seconds(...)) con reloj.
dOut = daq("ni");
addoutput(dOut, "myDAQ1", "port0/line0", "Digital");   % TEMP IN (LED)
addoutput(dOut, "myDAQ1", "port0/line1", "Digital");   % VENTILAD IN

dIn = daq("ni");
dIn.Rate = 100;
addinput(dIn, "myDAQ1", "ai0", "Voltage");             % TEMP OUT

fprintf('Duracion total: 3 min. MATLAB no muestra nada mientras cada fase corre: es normal, NO presionar Ctrl+C.\n');
try
    fprintf('Fase 1/3: LED encendido, 60 s...\n');
    write(dOut, [false true]);                          % LED ON, ventilador OFF
    V1 = read(dIn, seconds(60), "OutputFormat", "Matrix");
    fprintf('Fase 2/3: LED apagado, enfriamiento natural, 60 s...\n');
    write(dOut, [true true]);                           % LED OFF (enfriamiento natural)
    V2 = read(dIn, seconds(60), "OutputFormat", "Matrix");
    etiquetaFase3 = 'sin ventilador';
    if usarVentilador, etiquetaFase3 = 'ventilador ON (Reto)'; end
    fprintf('Fase 3/3: %s, 60 s...\n', etiquetaFase3);
    write(dOut, [true ~usarVentilador]);                % ventilador ON si es el Reto
    V3 = read(dIn, seconds(60), "OutputFormat", "Matrix");
    fprintf('Adquisicion completa.\n');
catch ME
    stop(dIn); write(dOut, [true true]);                % estado seguro
    rethrow(ME)
end
stop(dIn); write(dOut, [true true]);                    % estado seguro

fs = dIn.Rate;
Tc = [V1; V2; V3] * 100;                               % C = V * 100
t  = (0:numel(Tc)-1)' / fs;
save(archivo, 'Tc', 't', 'fs', 'usarVentilador');

figure; plot(t, Tc); grid on
xlabel('Tiempo (s)'); ylabel('Temperatura (^oC)')
title('Respuesta de la planta termica del EPC')
