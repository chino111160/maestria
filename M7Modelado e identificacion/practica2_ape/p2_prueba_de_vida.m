% Practica 2 APE - prueba de vida del motor DC y del encoder del EPC
% Cableado (Tabla 1.1): MOTOR DC IN -> ao0 ; ENCODER MDC -> ai1. Fuente de 12 V conectada.
% El DAQ entrega 0-5 V y el EPC lo amplifica a 0-12 V: no alimentar el motor de otra forma.
% Objetivo: ver la forma de onda real del encoder y su frecuencia de pulsos a distintos voltajes.
% Si la frecuencia de pulsos supera fsAdq/8, el conteo por muestreo analogico NO es fiable:
% subir fsAdq (hasta unos 50 kHz) o usar el contador de hardware ctr0.

%% Verificar que MATLAB ve los subsistemas necesarios (con la myDAQ conectada por USB)
dev = daqlist("ni").DeviceInfo(1);
tipos = arrayfun(@(s) string(s.SubsystemType), dev.Subsystems);
fprintf('Subsistemas de %s: %s\n', dev.ID, strjoin(tipos, ', '));
assert(all(ismember(["AnalogInput","AnalogOutput"], tipos)), ...
    'MATLAB no ve entradas y salidas analogicas: revisar cable USB, alimentacion y que NI MAX muestre la myDAQ conectada.');

fsAdq = 10000;  ppr = 36;
voltajes = [1 3 5];                              % no mantener 5 V mas de un par de minutos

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
