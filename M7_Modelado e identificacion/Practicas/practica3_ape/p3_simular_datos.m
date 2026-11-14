% PRACTICA 3 APE - ENSAYO GENERAL con un motor SIMULADO (no son datos reales)
% Sirve para comprobar que toda la cadena (PRBS -> encoder -> velocidad por conteo de pulsos ->
% ARX -> validacion -> Reto) funciona ANTES de ir al laboratorio. Guarda archivos con sufijo _SIM
% para no confundirlos nunca con datos del motor real.
%
% Motor simulado: primer orden  tau*dw/dt = K*(u - V0) - w   (V0 = 0.44 V = arranque medido en P2),
% encoder de 36 pulsos/rev con pulsos de 0.09 V sobre una linea de base que deriva, ruido 10 mV,
% adquisicion a 10 kHz. La velocidad se obtiene con el MISMO velocidad_encoder.m del laboratorio.
clear; clc;
rng(3);
K = 100;  tau = 0.03;  V0 = 0.44;           % ganancia [rad/s/V], constante de tiempo [s], arranque [V]
Vbajo = 1;  Valto = 3;  Ts = 0.02;  fsAdq = 10000;  ppr = 36;  N = 1023;  nVent = round(Ts*fsAdq);
dt = 1/fsAdq;

nivel = @(s) Vbajo + (Valto - Vbajo)*(s + 1)/2;
uI = nivel(prbs_lfsr(N, 10, 7, 1));
uV = nivel(prbs_lfsr(N, 10, 3, 345));
uE = nivel([-ones(100,1); ones(N-100,1)]);

wI = medir_motor(uI, K, tau, V0, nVent, fsAdq, ppr, Ts);
wV = medir_motor(uV, K, tau, V0, nVent, fsAdq, ppr, Ts);
wE = medir_motor(uE, K, tau, V0, nVent, fsAdq, ppr, Ts);
save('epc_p3_prbs_SIM.mat',    'uI', 'wI', 'uV', 'wV', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto');
save('epc_p3_escalon_SIM.mat', 'uE', 'wE', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto');
fprintf('Simulado: K = %g rad/s/V, tau = %g s  ->  polo teorico en tiempo discreto = %.4f, ganancia DC = %g rad/s/V\n', ...
    K, tau, exp(-Ts/tau), K);
fprintf('Guardado epc_p3_prbs_SIM.mat y epc_p3_escalon_SIM.mat\n');

function w = medir_motor(u, K, tau, V0, nVent, fsAdq, ppr, Ts)
    dt = 1/fsAdq;  n = numel(u)*nVent;
    ur = repelem(u, nVent);
    om = 0;  th = 0;  yy = zeros(n,1);
    om = K*(mean(u) - V0);                          % empieza ya girando (el laboratorio lo calienta 3 s)
    deriva = 0;
    for i = 1:n
        om = om + dt*(K*max(ur(i) - V0, 0) - om)/tau;
        th = th + dt*om;
        fase = mod(th/(2*pi/ppr), 1);
        deriva = 0.9999*deriva + 0.002*randn;      % linea de base que se mueve (como el EPC real)
        yy(i) = deriva + 0.09*(fase < 0.5) + 0.01*randn;
    end
    w = velocidad_encoder(yy, fsAdq, ppr, Ts);
    w = w(:);
end
