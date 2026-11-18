% PROYECTO FINAL - PASO 0 EN EL LABORATORIO: prueba de vida del contador ctr0 y de la temporizacion (8 s). Necesita el equipo.
% Cableado: ao0 -> MOTOR DC IN ; ENCODER MDC -> ctr0 ; AGND (myDAQ) -> GND (EPC). Motor LIBRE.
% Que debe salir: con 0 V los pulsos por ventana son ~0 ; con 2 V son ~25 por ventana de 20 ms (la velocidad crece con el voltaje)
% y el periodo de cada ventana es ~20 ms. Si los pulsos NO cambian con el voltaje -> revisar AGND-GND y el cable al terminal de ctr0.
clear; clc;
io = pf_io_hardware();
limpiar = onCleanup(@() io.cierre());
Ts = 0.02;  N = 400;  kppr = 2*pi/36;
c = zeros(N+1,1);  tt = zeros(N+1,1);  uu = zeros(N,1);
io.escribir(0);  c(1) = io.leerCuentas();  tt(1) = io.ahora();  t_ini = tt(1);
for j = 1:N
    while io.ahora() < t_ini + j*Ts, end
    uu(j) = 2*(j*Ts > 2);                                 % 0 V los primeros 2 s, luego 2 V
    io.escribir(uu(j));
    c(j+1) = io.leerCuentas();  tt(j+1) = io.ahora();
end
io.escribir(0);
p = diff(c);  dt = diff(tt);  w = p*kppr./dt;
fprintf('Con 0 V (primeros 2 s):  pulsos por ventana = %.2f   (esperado ~0)\n', mean(p(1:90)));
fprintf('Con 2 V (ultimos 4 s):   pulsos por ventana = %.2f   -> w = %.1f rad/s (esperado ~25 pulsos, ~217 rad/s)\n', mean(p(end-200:end)), mean(w(end-200:end)));
fprintf('Periodo: media %.3f ms, desv %.3f ms, max %.1f ms (Ts = 20 ms)\n', 1000*mean(dt), 1000*std(dt), 1000*max(dt));
fprintf('Cuentas acumuladas: inicio %d, final %d\n', c(1), c(end));
figure; subplot(2,1,1); plot(tt(2:end)-t_ini, w, '.-'); grid on; ylabel('w (rad/s)'); subplot(2,1,2); plot(tt(2:end)-t_ini, 1000*dt, '.'); grid on; ylabel('periodo (ms)'); xlabel('t (s)');
