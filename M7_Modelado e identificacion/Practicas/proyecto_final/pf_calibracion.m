% PROYECTO FINAL - PASO 1 EN EL LABORATORIO: calibracion a 2 V constantes (w0 y R). Necesita el equipo (myDAQ + EPC).
% Cableado: ao0 -> MOTOR DC IN ; ENCODER MDC -> ctr0 ; AGND de la myDAQ -> GND del EPC. Motor LIBRE (sin freno). Dura 14 s.
% Guarda pf_calibracion.mat (lo lee pf_escenario_en_linea).
clear; clc;
carpeta = fileparts(mfilename('fullpath'));
io = pf_io_hardware();
limpiar = onCleanup(@() io.cierre());                 % apagado seguro ante cualquier error (0 V en ao0)
input('Motor libre y EPC encendido. Enter para empezar (14 s a 2 V)... ');
cal = pf_calibrar(io);
save(fullfile(carpeta, 'pf_calibracion.mat'), '-struct', 'cal');
disp('Listo: pf_calibracion.mat guardado.');
