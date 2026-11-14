function M = p4_modelo_motor()
% Modelo en espacio de estados del motor DC a partir de los datos de la Practica 3 (PRBS, 14-nov-2026).
% 1) alinea la lectura con la salida (p3_alinear: la lectura arranca 49.2 ms tarde), 2) quita el promedio
% (el modelo describe cambios alrededor de 2 V / 293 rad/s), 3) estima un modelo de 2 estados con ssest
% (con termino directo D: u(k) ya actua sobre w(k) porque la velocidad es el promedio de la ventana) y
% 4) lo reescribe en forma canonica observable: x1 = velocidad (menos D*u), x2 = parte "oculta".
%   M.G, M.H, M.C, M.D   modelo   x(k+1) = G x(k) + H u(k) ,  w(k) = C x(k) + D u(k)   (en variaciones)
%   M.u0, M.w0           punto de trabajo (promedios de la PRBS de identificacion)
%   M.ui, M.wi / M.uv, M.wv   datos de identificacion / validacion alineados y sin promedio
    carpeta = fileparts(mfilename('fullpath'));
    p3 = fullfile(carpeta, '..', 'practica3_ape');  addpath(p3);
    P = load(fullfile(p3, 'epc_p3_prbs.mat'));
    [wI, uI, delta] = p3_alinear(P.yI, P.uI, P.fsAdq, P.ppr, P.Ts);
    [wV, uV]        = p3_alinear(P.yV, P.uV, P.fsAdq, P.ppr, P.Ts, delta);
    M.Ts = P.Ts;  M.delta = delta;
    M.u0 = mean(uI);  M.w0 = mean(wI);
    M.ui = uI - M.u0;  M.wi = wI - M.w0;  M.uv = uV - M.u0;  M.wv = wV - M.w0;

    M.sysID = ssest(iddata(M.wi, M.ui, M.Ts), 2, 'Feedthrough', true, 'Ts', M.Ts);
    [num, den] = tfdata(M.sysID, 'v');               % (b0 z^2 + b1 z + b2)/(z^2 + a1 z + a2)
    a = den(2:3);  b = num;
    M.G = [-a(1) 1; -a(2) 0];
    M.H = [b(2) - a(1)*b(1); b(3) - a(2)*b(1)];
    M.C = [1 0];
    M.D = b(1);
    M.a = a;  M.b = b;
    M.polos = eig(M.G);
    [~, M.fitValid] = compare(iddata(M.wv, M.uv, M.Ts), M.sysID, Inf);
end
