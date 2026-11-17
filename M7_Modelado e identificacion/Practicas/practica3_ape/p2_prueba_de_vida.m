% Practica 2 APE - prueba de vida del motor DC y del encoder del EPC
% Cableado (Tabla 1.1): MOTOR DC IN -> ao0 ; ENCODER MDC -> ai1. Fuente de 12 V conectada.
% El DAQ entrega 0-5 V y el EPC lo amplifica a 0-12 V: no alimentar el motor de otra forma.
% El contador de hardware (ctr0) NO sirve aqui: en el myDAQ solo admite lectura
% on-demand, no puede grabarse con reloj junto con la salida analogica (probado:
% "readwrite supports only clocked operations"). Se vuelve a ai1.
% IMPORTANTE: el retorno/GND del encoder debe ir al terminal diferencial AI1-
% (junto a ai1), no a un AGND generico - mismo problema que tuvimos con AI0-.
% Objetivo: ver la forma de onda real del encoder y su frecuencia de pulsos a distintos voltajes.
% Si la frecuencia de pulsos supera fsAdq/8, el conteo por muestreo analogico NO es fiable:
% subir fsAdq (hasta unos 50 kHz).

%% Verificar que MATLAB ve los subsistemas necesarios (con la myDAQ conectada por USB)
dev = daqlist("ni").DeviceInfo(1);
tipos = arrayfun(@(s) string(s.SubsystemType), dev.Subsystems);
fprintf('Subsistemas de %s: %s\n', dev.ID, strjoin(tipos, ', '));
assert(all(ismember(["AnalogInput","AnalogOutput"], tipos)), ...
    'MATLAB no ve entradas y salidas analogicas: revisar cable USB, alimentacion y que NI MAX muestre la myDAQ conectada.');

fsAdq = 10000;  ppr = 36;
voltajes = [1 3 5];                              % no mantener 5 V mas de un par de minutos

% Liberar objetos daq que hayan quedado reservando el hardware de una corrida
% anterior interrumpida (mismo sintoma: error "Hardware is reserved...").
if exist('d', 'var'), clear d; end

d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");

try
    for V = voltajes
        y = readwrite(d, V*ones(round(3*fsAdq),1), "OutputFormat", "Matrix");
        y = y(end-fsAdq+1:end);                  % ultimo segundo (regimen)
        w = velocidad_encoder(y, fsAdq, ppr);
        fp = w*ppr/(2*pi);
        fprintf('V = %.1f V: amplitud = %.2f V, pulsos = %.1f Hz, w = %.1f rad/s\n', ...
                V, max(y)-min(y), fp, w);
        if fp > fsAdq/8, warning('Pulsos demasiado rapidos para fsAdq = %d Hz', fsAdq); end
        figure; plot((0:499)'/fsAdq, y(1:500)); grid on
        xlabel('t (s)'); ylabel('ai1 (V)'); title(sprintf('Encoder a %.1f V (primeros 50 ms)', V))
    end
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));         % motor a 0 V
