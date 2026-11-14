% PRACTICA 3 APE - ENSAYO GENERAL con un motor SIMULADO (no son datos reales)
% Sirve para comprobar que toda la cadena (PRBS -> encoder -> velocidad por conteo de pulsos ->
% ARX -> validacion -> Reto) funciona ANTES de ir al laboratorio. Guarda archivos con sufijo _SIM
% para no confundirlos nunca con datos del motor real.
%
% Motor simulado: primer orden  tau*dw/dt = K*(u - V0) - w   (V0 = 0.44 V = arranque medido en P2),
% encoder de 36 pulsos/rev con pulsos de 5 V (como el equipo con la tierra comun), linea de base que deriva un poco, ruido 20 mV,
% adquisicion a 10 kHz. La velocidad se obtiene con el MISMO velocidad_encoder.m del laboratorio.
clear; clc;
rng(3);
K = 100;  tau = 0.03;  V0 = 0.44;           % ganancia [rad/s/V], constante de tiempo [s], arranque [V]
Vbajo = 1;  Valto = 3;  Ts = 0.02;  fsAdq = 20000;  ppr = 36;  N = 1023;  nVent = round(Ts*fsAdq);
dt = 1/fsAdq;

nivel = @(s) Vbajo + (Valto - Vbajo)*(s + 1)/2;
uI = nivel(prbs_lfsr(N, 10, 7, 1));
uV = nivel(prbs_lfsr(N, 10, 3, 345));
uE = nivel([-ones(100,1); ones(N-100,1)]);

nPad = 5;  retrasoAI = 1050;      % la lectura arranca 1050 muestras (52.5 ms) DESPUES de la salida, como en el equipo real
[wI, yI] = medir_motor(uI, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retrasoAI);
[wV, yV] = medir_motor(uV, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retrasoAI);
[wE, yE] = medir_motor(uE, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retrasoAI);
yI = single(yI); yV = single(yV); yE = single(yE);
save('epc_p3_prbs_SIM.mat',    'uI', 'wI', 'yI', 'uV', 'wV', 'yV', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto', 'nPad', 'retrasoAI');
save('epc_p3_escalon_SIM.mat', 'uE', 'wE', 'yE', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto', 'nPad', 'retrasoAI');
fprintf('Simulado: K = %g rad/s/V, tau = %g s  ->  polo teorico en tiempo discreto = %.4f, ganancia DC = %g rad/s/V\n', ...
    K, tau, exp(-Ts/tau), K);
fprintf('Guardado epc_p3_prbs_SIM.mat y epc_p3_escalon_SIM.mat\n');

function [w, yy] = medir_motor(u, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retraso)
    dt = 1/fsAdq;
    nExtra = nPad + ceil(retraso/nVent) + 1;               % ventanas extra con el ultimo nivel
    ur = repelem([u(:); u(end)*ones(nExtra,1)], nVent);  n = numel(ur);
    th = 0;  yy = zeros(n,1);
    om = K*(mean(u) - V0);                                  % empieza ya girando (el laboratorio lo calienta 3 s)
    deriva = 0;
    for i = 1:n
        om = om + dt*(K*max(ur(i) - V0, 0) - om)/tau;
        th = th + dt*om;
        fase = mod(th/(2*pi/ppr), 1);
        deriva = 0.9999*deriva + 0.0005*randn;               % linea de base que se mueve (como el EPC real)
        yy(i) = deriva + 5*(fase < 0.5) + 0.02*randn;
    end
    yy = yy(retraso+1 : retraso + (numel(u)+nPad)*nVent);   % la lectura arranca tarde
    w = velocidad_encoder(yy(1:numel(u)*nVent), fsAdq, ppr, Ts);   % velocidad SIN alinear
    w = w(:);
end
