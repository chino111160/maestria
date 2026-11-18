function io = pf_io_hardware()
% Capa de hardware para NI myDAQ + EPC (bloque del motor DC), modo "bajo demanda" (una lectura y una escritura por ventana).
%   MOTOR DC IN <- ao0 (0-5 V, el EPC lo amplifica a 0-12 V)
%   ENCODER MDC -> ctr0 (contador de hardware en modo EdgeCount: cuenta cada pulso sin depender de la frecuencia de muestreo)
%   AGND (myDAQ) -> GND (EPC)   <- OBLIGATORIO (sin este cable el motor gira a tope sin obedecer a ao0)
% Verificar en el equipo: nombres de canales, terminal fisico de ctr0 (se muestra al correr) y tiempo de cada llamada.
    d = daq("ni");
    addoutput(d, "myDAQ1", "ao0", "Voltage");
    addinput(d, "myDAQ1", "ctr0", "EdgeCount");
    disp(d.Channels);                                  % muestra canales y terminales: confirmar que ctr0 es donde esta conectado el encoder
    write(d, 0);                                       % arranca con el motor apagado
    t0 = tic;
    io.d = d;
    io.ahora = @() toc(t0);
    io.leerCuentas = @() double(read(d, "OutputFormat", "Matrix"));
    io.escribir = @(u) write(d, u);
    io.cierre = @() write(d, 0);
end
