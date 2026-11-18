% PROYECTO FINAL - PASO 2 EN EL LABORATORIO: filtro de Kalman aumentado EN LINEA con el escenario de 60 s. Necesita el equipo.
% Antes: correr pf_calibracion (genera pf_calibracion.mat con w0 y R). Mismo cableado que la calibracion.
% Durante la corrida el programa AVISA (texto y pitido) cuando aplicar y soltar el freno de friccion:
%   16-20 s: freno SUAVE      46-50 s: freno FUERTE      (aplicarlo GRADUALMENTE sobre el eje; no mas de 5 s)
% Seguridad: no dejar el motor a voltaje alto mas de un par de minutos; si algo falla, el programa escribe 0 V en ao0.
% Guarda epc_pf_escenario.mat. Luego correr pf_analisis_escenario (sin equipo).
clear; clc;
carpeta = fileparts(mfilename('fullpath'));
cal = load(fullfile(carpeta, 'pf_calibracion.mat'));
P4 = load(fullfile(carpeta, '..', 'practica4_ape', 'p4_resultados.mat'));
% La ganancia del modelo identificado con PRBS (99 rad/s por V) queda por debajo de la pendiente de la curva estatica (138.51,
% Practica 2) y del salto de 2 a 3 V (139): sin corregirla, la carga d saldria sobrestimada en el mismo factor. Se calibra la
% ganancia del modelo (escala de H y D) con la curva estatica.
qx = P4.q;  qd = 1e-2;                               % qd se afina despues sobre los datos registrados (barrido en pf_analisis_escenario)
escala = 138.51/pf_modelo_aumentado(cal.R, qx, qd, 1).gananciaEstatica;
A = pf_modelo_aumentado(cal.R, qx, qd, escala);  A.w0 = cal.w0;
fprintf('Modelo aumentado: rango obsv = %d (n+1 = %d) ; R = %.2f ; qx = %.2f ; qd = %.0e ; K en regimen = [%.3f %.3f %.4f]\n', A.rangoObs, A.n+1, A.R, qx, qd, A.Kss);
io = pf_io_hardware();
limpiar = onCleanup(@() io.cierre());
input('Una mano LISTA junto al freno, motor libre. Enter para empezar (60 s)... ');
LOG = pf_kf_lazo(io, A, @pf_perfil, 60, true);
io.escribir(0);
fprintf('Periodo logrado: media %.3f ms, desv %.3f ms (Ts = %.0f ms) ; tiempo de calculo del lazo: media %.3f ms, max %.3f ms\n', ...
    1000*mean(LOG.dt), 1000*std(LOG.dt), 1000*A.Ts, 1000*mean(LOG.tlazo), 1000*max(LOG.tlazo));
R = A.R;  w0 = A.w0;  u0 = A.u0;  Ts = A.Ts;                                   %#ok<NASGU>
save(fullfile(carpeta, 'epc_pf_escenario.mat'), '-struct', 'LOG');
save(fullfile(carpeta, 'epc_pf_escenario.mat'), 'R', 'qx', 'qd', 'escala', 'w0', 'u0', 'Ts', '-append');
disp('Listo: epc_pf_escenario.mat guardado. Correr pf_analisis_escenario.');
