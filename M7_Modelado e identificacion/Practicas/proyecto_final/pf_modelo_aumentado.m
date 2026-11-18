function A = pf_modelo_aumentado(R, qx, qd, escala)
% Modelo de estimacion del proyecto final: motor DC con una perturbacion de carga EQUIVALENTE EN LA ENTRADA.
%   x(k+1) = G x(k) + H (u(k) + d(k))        w(k) = C x(k) + D (u(k) + d(k))
%   d(k+1) = d(k) + wd(k)                    (caminata aleatoria; d esta en VOLTIOS)
% Con el estado aumentado xa = [x; d]:   xa(k+1) = Ga xa(k) + Ha u(k) ,  w(k) = Ca xa(k) + Da u(k)
%   Ga = [G H; 0 1]   Ha = [H; 0]   Ca = [C D]   Da = D
% (la guia usa D = 0; el modelo identificado en la Practica 4 tiene D ~ 7.8 porque la velocidad es el promedio de la
%  ventana y u(k) ya actua sobre w(k), por eso la perturbacion tambien entra por D).
% Un freno equivale a quitarle voltaje al motor: d < 0.
%   R       varianza del ruido de medicion (rad/s)^2        qx   varianza del ruido de proceso de los estados del motor
%   qd      varianza del ruido de proceso de la perturbacion (V^2)      escala  factor para la ganancia del modelo (1 = tal cual)
    if nargin < 4, escala = 1; end
    persistent Mc
    if isempty(Mc)
        addpath(fullfile(fileparts(mfilename('fullpath')), '..', 'practica4_ape'));
        Mc = p4_modelo_motor();
    end
    M = Mc;  n = size(M.G, 1);
    G = M.G;  H = M.H*escala;  C = M.C;  D = M.D*escala;
    A.G = G;  A.H = H;  A.C = C;  A.D = D;  A.n = n;  A.Ts = M.Ts;  A.escala = escala;
    A.Ga = [G H; zeros(1,n) 1];  A.Ha = [H; 0];  A.Ca = [C D];  A.Da = D;
    A.rangoObs = rank(obsv(A.Ga, A.Ca));
    assert(A.rangoObs == n+1, 'Modelo aumentado NO observable');
    A.gananciaEstatica = C/(eye(n)-G)*H + D;          % rad/s por voltio: debe ser distinta de 0 para que d sea observable
    A.R = R;  A.qx = qx;  A.qd = qd;  A.Q = blkdiag(qx*eye(n), qd);
    A.P0 = blkdiag(eye(n), 1);                        % incertidumbre inicial (d desconocida: 1 V^2)
    Pss = dare(A.Ga', A.Ca', A.Q, R);                 % covarianza de prediccion en regimen
    A.Kss = Pss*A.Ca'/(A.Ca*Pss*A.Ca' + R);            % ganancia de Kalman en regimen estacionario
    A.polosKF = eig(A.Ga - A.Ga*A.Kss*A.Ca);
    % modelo SIN aumentar (Practica 4) para el observador de Ackermann de comparacion
    A.Ke = acker(G', C', [0.5 0.5])';
    A.u0 = 2;                                         % punto de trabajo (V); w0 lo fija la calibracion
end
