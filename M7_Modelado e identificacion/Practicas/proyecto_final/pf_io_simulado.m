function io = pf_io_simulado(semilla)
% SOLO PARA PROBAR EL CODIGO (no son datos del proyecto): motor DC simulado con el reloj y el contador de pulsos que
% usa pf_kf_lazo. Es de primer orden (tau = 0.08 s, ganancia 139 rad/s/V, zona muerta 0.42 V), distinto del modelo del filtro
% a proposito (ganancia 99), y el freno quita voltaje equivalente: -0.5 V (suave) y -1.0 V (fuerte) segun pf_perfil.
    if nargin < 1, semilla = 1; end
    rng(semilla);
    kppr = 2*pi/36;  tick = 2e-4;  tau = 0.08;  ganancia = 139;  arranque = 0.42;
    S = struct('t', 0, 'theta', 0, 'w', 0, 'u', 0);
    H = zeros(0, 3);                                   % historial en cada lectura: [t angulo velocidad]
    io.ahora = @ahora;  io.leerCuentas = @leer;  io.escribir = @escribir;  io.historial = @historial;
    io.dverdad = @(t) dfreno(t);  io.cierre = @() [];

    function t = ahora()
        S.t = S.t + tick;
        ueff = S.u + dfreno(S.t);
        wss = min(ganancia*max(ueff - arranque, 0), 440);
        S.theta = S.theta + S.w*tick;  S.w = S.w + (wss - S.w)/tau*tick;
        t = S.t;
    end
    function c = leer()
        c = floor(S.theta/kppr);  H(end+1,:) = [S.t, S.theta, S.w];
    end
    function escribir(u), S.u = u; end
    function h = historial(), h = H; end
    function d = dfreno(t)
        [~, cue] = pf_perfil(t);  d = -0.5*(cue == 1) - 1.0*(cue == 2);
    end
end
