% PROYECTO FINAL - PRUEBA DE VIDA CON VELOCIDAD VARIABLE (todo con terminales digitales).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% Una salida digital solo da 0 o 5 V, asi que la velocidad se varia con PWM por software:
% DIO 1 se enciende una fraccion u (ciclo de trabajo) de cada periodo Tpwm y el motor promedia.
% El script deja la salida en 0, te pide conectar la fuente de 12 V y recien entonces empieza.
% Escalones de ciclo de trabajo: 0, 25, 50, 75, 100, 50 y 0 %, 3 s cada uno. Cuenta pulsos/s del encoder (EdgeCount).
% Termina siempre con la salida en 0. Al terminar: desconectar los 12 V antes de cerrar MATLAB o hacer daqreset.
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
Tpwm  = 0.05;                                  % periodo del PWM [s]
duty  = [0 0.25 0.5 0.75 1 0.5 0];             % ciclo de trabajo de cada escalon
tramo = 3;                                     % duracion de cada escalon [s]
write(d, 0);
input('Salida en 0. Conecta la fuente de 12 V del EPC y pulsa Enter... ', 's');
for k = 1:numel(duty)
    pwm(d, duty(k), Tpwm, 0.5);                % el motor llega a su velocidad
    c0 = read(d, "OutputFormat", "Matrix");  t0 = tic;
    pwm(d, duty(k), Tpwm, tramo - 0.5);
    c1 = read(d, "OutputFormat", "Matrix");  T = toc(t0);
    fprintf('Ciclo de trabajo %3.0f %% : %6.0f pulsos en %.2f s -> %5.0f pulsos/s\n', 100*duty(k), c1 - c0, T, (c1 - c0)/T);
end
write(d, 0);

function pwm(d, u, Tpwm, dur)
    % Mantiene el ciclo de trabajo u durante dur segundos (espera activa para no depender de pause).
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
