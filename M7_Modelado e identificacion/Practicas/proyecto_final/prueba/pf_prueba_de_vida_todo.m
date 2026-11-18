% PROYECTO FINAL - PRUEBA DE VIDA CON TODO JUNTO (todo con terminales digitales).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% Un solo recorrido de 60 s: apagado, escalones de velocidad (PWM por software en DIO 1, Tpwm = 50 ms) y dos aplicaciones
% del freno de friccion MANUAL. Cada segundo imprime el ciclo de trabajo y los pulsos/s del encoder (EdgeCount).
% Perfil del ciclo de trabajo:  0-5 s: 0 % | 5-15 s: 50 % | 15-30 s: 75 % | 30-40 s: 50 % | 40-55 s: 75 % | 55-60 s: 0 %
% Freno (el script avisa en pantalla):  1.ª vez de 20 a 25 s ; 2.ª vez, mas fuerte, de 45 a 50 s. Aplicarlo poco a poco.
% Al final grafica el ciclo de trabajo y la velocidad. Termina siempre con la salida en 0.
% Seguridad: conectar la fuente de 12 V al final y desconectarla primero; al terminar desconectarla antes de cerrar MATLAB.
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
Tpwm = 0.05;  N = 60;
u = zeros(1, N);                               % ciclo de trabajo de cada segundo
u(6:15) = 0.5;  u(16:30) = 0.75;  u(31:40) = 0.5;  u(41:55) = 0.75;
write(d, 0);
input('Salida en 0. Conecta la fuente de 12 V del EPC y pulsa Enter... ', 's');
c0 = read(d, "OutputFormat", "Matrix");  v = zeros(1, N);
for s = 1:N
    if s == 20, fprintf('   >>> APLICA EL FRENO poco a poco (1.a vez)\n'); end
    if s == 25, fprintf('   >>> SUELTA EL FRENO\n'); end
    if s == 45, fprintf('   >>> APLICA EL FRENO poco a poco, mas fuerte (2.a vez)\n'); end
    if s == 50, fprintf('   >>> SUELTA EL FRENO\n'); end
    t0 = tic;
    pwm(d, u(s), Tpwm, 1);
    c1 = read(d, "OutputFormat", "Matrix");  T = toc(t0);
    v(s) = (c1 - c0)/T;  c0 = c1;
    fprintf('t = %2d s : ciclo %3.0f %% : %5.0f pulsos/s\n', s, 100*u(s), v(s));
end
write(d, 0);
figure;
subplot(2, 1, 1);  stairs(1:N, 100*u, 'LineWidth', 1.5);  grid on;  ylabel('ciclo de trabajo [%]');  title('Prueba de vida: todo junto');
subplot(2, 1, 2);  plot(1:N, v, '-o', 'LineWidth', 1);  grid on;  ylabel('pulsos/s');  xlabel('t [s]');
xline([20 25 45 50], '--r');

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
