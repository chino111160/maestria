% PRUEBA DEL CODIGO SIN EQUIPO: corre el mismo lazo en linea (pf_kf_lazo) contra un motor SIMULADO y analiza el resultado.
% Estos datos son simulados: sirven solo para comprobar que el programa funciona y NO se usan en el reporte como resultados
% experimentales (la guia anula los criterios si se presentan datos simulados como reales). Tarda ~1 min.
clear; clc;
carpeta = fileparts(mfilename('fullpath'));
io = pf_io_simulado(1);
cal = pf_calibrar(io);
P4 = load(fullfile(carpeta, '..', 'practica4_ape', 'p4_resultados.mat'));
qx = P4.q;  qd = 1e-2;
escala = 138.51/pf_modelo_aumentado(cal.R, qx, qd, 1).gananciaEstatica;      % ganancia calibrada con la curva estatica (ver pf_escenario_en_linea)
A = pf_modelo_aumentado(cal.R, qx, qd, escala);  A.w0 = cal.w0;
io = pf_io_simulado(2);                                   % motor nuevo (nueva semilla) para el escenario
LOG = pf_kf_lazo(io, A, @pf_perfil, 60, true);
H = io.historial();                                       %#ok<NASGU>
R = A.R;  w0 = A.w0;  u0 = A.u0;  Ts = A.Ts;                           %#ok<NASGU>
save(fullfile(carpeta, 'epc_pf_escenario_SIM.mat'), '-struct', 'LOG');
save(fullfile(carpeta, 'epc_pf_escenario_SIM.mat'), 'R', 'qx', 'qd', 'escala', 'w0', 'u0', 'Ts', 'H', '-append');
sufijo = '_SIM';                                          %#ok<NASGU>
pf_analisis_escenario
