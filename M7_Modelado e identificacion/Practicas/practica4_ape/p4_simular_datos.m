% PRACTICA 4 APE - ENSAYO GENERAL con un motor SIMULADO (no son datos reales)
% Genera epc_p4_kalman_SIM.mat con los MISMOS campos que p4_adquisicion.m, para probar p4_kalman.m
% antes de ir al laboratorio. Motor simulado de primer orden  tau*dw/dt = K*(u - V0) - w, encoder de
% 36 pulsos/rev con pulsos de 5 V, la lectura arranca 985 muestras despues de la salida (como en el equipo).
clear; clc;
rng(11);
K = 130;  tau = 0.1;  V0 = 0.44;                % ganancia [rad/s/V], constante de tiempo [s], arranque [V]
Ts = 0.02;  fsAdq = 20000;  ppr = 36;  N = 250;  nVent = round(Ts*fsAdq);  nPad = 5;  retrasoAI = 985;
addpath(fullfile(fileparts(mfilename('fullpath')), '..', 'practica3_ape'));   % velocidad_encoder.m

uC = 2*ones(N,1);
uS = [2*ones(100,1); 3*ones(N-100,1)];
[wC, yC] = medir_motor(uC, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retrasoAI);
[wS, yS] = medir_motor(uS, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retrasoAI);
yC = single(yC);  yS = single(yS);
save('epc_p4_kalman_SIM.mat', 'uC', 'wC', 'yC', 'uS', 'wS', 'yS', 'Ts', 'fsAdq', 'ppr', 'nPad');
fprintf('Simulado: K = %g rad/s/V, tau = %g s. Guardado epc_p4_kalman_SIM.mat\n', K, tau);

function [w, yy] = medir_motor(u, K, tau, V0, nVent, fsAdq, ppr, Ts, nPad, retraso)
    dt = 1/fsAdq;
    nExtra = nPad + ceil(retraso/nVent) + 1;
    ur = repelem([u(:); u(end)*ones(nExtra,1)], nVent);  n = numel(ur);
    th = 0;  yy = zeros(n,1);
    om = K*(u(1) - V0);                                     % empieza ya girando
    deriva = 0;
    for i = 1:n
        om = om + dt*(K*max(ur(i) - V0, 0) - om)/tau;
        th = th + dt*om;
        fase = mod(th/(2*pi/ppr), 1);
        deriva = 0.9999*deriva + 0.0005*randn;
        yy(i) = deriva + 5*(fase < 0.5) + 0.02*randn;
    end
    yy = yy(retraso+1 : retraso + (numel(u)+nPad)*nVent);
    w = velocidad_encoder(yy(1:numel(u)*nVent), fsAdq, ppr, Ts);
    w = w(:);
end
