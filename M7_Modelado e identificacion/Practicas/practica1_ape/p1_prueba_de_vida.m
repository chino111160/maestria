% Practica 1 APE - prueba de vida del EPC (planta termica) con NI myDAQ
% Ejecutar con la fuente de 12 V conectada y el cableado de la Tabla 1.1 del manual.
% Logica inversa: false = LED encendido, true = LED apagado.

%% Verificar que MATLAB ve los subsistemas necesarios (con la myDAQ conectada por USB)
dev = daqlist("ni").DeviceInfo(1);
tipos = arrayfun(@(s) string(s.SubsystemType), dev.Subsystems);
fprintf('Subsistemas de %s: %s\n', dev.ID, strjoin(tipos, ', '));
assert(all(ismember(["AnalogInput","DigitalIO"], tipos)), ...
    'MATLAB no ve entradas analogicas y lineas digitales: revisar cable USB, alimentacion y que NI MAX muestre la myDAQ conectada.');

info = daqlist("ni");
disp(info)                                   % debe listar myDAQ1

dOut = daq("ni");
addoutput(dOut, "myDAQ1", "port0/line0", "Digital");   % TEMP IN (LED)
dIn = daq("ni");
addinput(dIn, "myDAQ1", "ai0", "Voltage");             % TEMP OUT

write(dOut, true);                                     % LED apagado
V0 = read(dIn, "OutputFormat", "Matrix");
fprintf('Reposo: V = %.4f V  ->  T = %.1f C\n', V0, V0*100);

write(dOut, false);  pause(2);                         % LED encendido 2 s
write(dOut, true);                                     % estado seguro
V1 = read(dIn, "OutputFormat", "Matrix");
fprintf('Tras 2 s de LED: V = %.4f V  ->  T = %.1f C\n', V1, V1*100);

clear dOut dIn
