% PROYECTO FINAL - PRUEBA DE VIDA CON EL FRENO (todo con terminales digitales).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% El motor gira a ciclo de trabajo constante (75 %, PWM por software en DIO 1) durante 30 s. Cada segundo imprime los
% pulsos/s del encoder. Los segundos 2 a 6 (sin tocar el motor) fijan la velocidad de referencia.
% Tu aplicas el freno de friccion MANUAL de forma GRADUAL, dos veces de 3 a 5 s (la segunda mas fuerte), y lo sueltas.
% Cuando la velocidad cae por debajo del 85 % de la referencia el script escribe FRENO.
% Seguridad: no mantener el motor a plena velocidad mucho tiempo (aqui es 75 %), aplicar el freno poco a poco,
% conectar la fuente de 12 V al final y desconectarla primero. Termina siempre con la salida en 0.
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
duty = 0.75;  Tpwm = 0.05;  N = 30;            % ciclo de trabajo, periodo del PWM [s], segundos totales
write(d, 0);
input('Salida en 0. Conecta la fuente de 12 V del EPC y pulsa Enter... ', 's');
fprintf('Primeros 6 s: no toques el motor. Despues aplica el freno poco a poco (2 veces) y sueltalo.\n');
c0 = read(d, "OutputFormat", "Matrix");  ref = NaN;  v = zeros(1, N);
for s = 1:N
    t0 = tic;
    pwm(d, duty, Tpwm, 1);
    c1 = read(d, "OutputFormat", "Matrix");  T = toc(t0);
    v(s) = (c1 - c0)/T;  c0 = c1;
    if s == 6, ref = mean(v(2:6)); end         % referencia sin freno (el 1.er segundo es el arranque)
    if isnan(ref)
        fprintf('t = %2d s : %5.0f pulsos/s\n', s, v(s));
    else
        marca = '';
        if v(s) < 0.85*ref, marca = 'FRENO'; end
        fprintf('t = %2d s : %5.0f pulsos/s  (%3.0f %% de la referencia %.0f)  %s\n', s, v(s), 100*v(s)/ref, ref, marca);
    end
end
write(d, 0);

function pwm(d, u, Tpwm, dur)
    % Mantiene el ciclo de trabajo u durante dur segundos.
    t0 = tic;
    if u <= 0
        write(d, 0);  pause(dur);
    elseif u >= 1
        write(d, 1);  pause(dur);
    else
        while toc(t0) < dur
            t1 = tic;
            write(d, 1);
            while toc(t1) < u*Tpwm, end
            write(d, 0);
            while toc(t1) < Tpwm, end
        end
    end
end

function apagar(d)
    try, write(d, 0); catch, end
end
