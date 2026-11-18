function LOG = pf_kf_lazo(io, A, perfil, Tfin, avisar)
% LAZO EN LINEA del filtro de Kalman aumentado (muestra a muestra, prediccion y correccion escritas aqui).
% Es el mismo codigo para el equipo real (io = pf_io_hardware) y para la prueba simulada (io = pf_io_simulado).
%   io.ahora()        tiempo [s]            io.leerCuentas()  pulsos acumulados del encoder        io.escribir(u)  voltaje en ao0
%   A                 modelo aumentado (pf_modelo_aumentado) con A.w0 (velocidad a u0) ya asignada
%   perfil(t)         [u, cue] del escenario (pf_perfil)      Tfin  duracion [s]     avisar  mostrar avisos del freno
% Convencion de tiempo: la ventana j empieza cuando se escribe u(j) y termina cuando se leen los pulsos; por eso la
% velocidad medida en la ventana j depende de u(j) (igual que el modelo identificado, con termino directo D).
    Ts = A.Ts;  N = round(Tfin/Ts);  kppr = 2*pi/36;  na = size(A.Ga, 1);
    LOG = struct('t', zeros(N,1), 'cnt', zeros(N,1), 'dt', zeros(N,1), 'u', zeros(N,1), 'cue', zeros(N,1), 'y', zeros(N,1), ...
        'w', zeros(N,1), 'd', zeros(N,1), 'dstd', zeros(N,1), 'nu', zeros(N,1), 'S', zeros(N,1), 'nis', zeros(N,1), ...
        'K', zeros(na,N), 'tlazo', zeros(N,1));
    xp = zeros(na,1);  Pp = A.P0;
    [uabs, cue] = perfil(0);  io.escribir(uabs);                % ventana 1: arranca con este voltaje
    t_ini = io.ahora();  c_prev = io.leerCuentas();  t_prev = t_ini;  cue_prev = cue;
    for j = 1:N
        while io.ahora() < t_ini + j*Ts, end                      % espera activa hasta el final de la ventana j (reloj absoluto: no se acumula deriva)
        t0 = io.ahora();  c = io.leerCuentas();  dtj = t0 - t_prev;
        uj = uabs;  cuej = cue;                                   % voltaje y estado del freno que actuaron en esta ventana
        [uabs, cue] = perfil(j*Ts);  io.escribir(uabs);           % siguiente ventana: se escribe YA (no depende del filtro)
        y = (c - c_prev)*kppr/dtj - A.w0;                         % velocidad promedio de la ventana (variacion respecto a w0)
        [xf, Pf, xp, Pp, nu, S, K] = kf_paso(xp, Pp, y, uj - A.u0, A);
        LOG.t(j) = t0 - t_ini;  LOG.cnt(j) = c;  LOG.dt(j) = dtj;  LOG.u(j) = uj;  LOG.cue(j) = cuej;  LOG.y(j) = y + A.w0;
        LOG.w(j) = A.Ca*xf + A.Da*(uj - A.u0) + A.w0;  LOG.d(j) = xf(end);  LOG.dstd(j) = sqrt(Pf(end,end));
        LOG.nu(j) = nu;  LOG.S(j) = S;  LOG.nis(j) = nu^2/S;  LOG.K(:,j) = K;
        c_prev = c;  t_prev = t0;
        if avisar && cue ~= cue_prev
            if cue == 1, fprintf('>>> %5.1f s: APLICA el FRENO SUAVE (gradual)\n', j*Ts); beep;
            elseif cue == 2, fprintf('>>> %5.1f s: APLICA el FRENO FUERTE (gradual)\n', j*Ts); beep;
            else, fprintf('>>> %5.1f s: SUELTA el freno\n', j*Ts); end
        end
        cue_prev = cue;
        LOG.tlazo(j) = io.ahora() - t0;                           % tiempo de calculo del lazo (R5)
    end
    LOG.c0 = 0;  LOG.Ts = Ts;
end
