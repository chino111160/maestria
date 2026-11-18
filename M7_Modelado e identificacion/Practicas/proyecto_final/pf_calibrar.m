function cal = pf_calibrar(io)
% Registro a velocidad constante (2 V, 14 s) para obtener, del propio equipo y con el mismo lazo que se usara en linea:
%   w0 : velocidad a 2 V (punto de trabajo del filtro)       R : varianza del ruido de medicion (rad/s)^2 (guia A3)
% Se descartan los primeros 4 s (arranque del motor). R se calcula con la varianza de las diferencias (inmune a deriva lenta).
    A0 = pf_modelo_aumentado(15.2, 3.16, 1e-3, 1);  A0.w0 = 0;
    LOG = pf_kf_lazo(io, A0, @(t) deal(2, 0), 14, false);
    io.escribir(0);
    k = LOG.t > 4;  w = LOG.y(k);
    cal.w0 = mean(w);  cal.R = var(diff(w))/2;  cal.Rvar = var(w);  cal.N = numel(w);
    cal.qcuant = 2*pi/36/A0.Ts;                          % un pulso por ventana [rad/s]
    cal.Rteorica = cal.qcuant^2/12;                      % varianza teorica de cuantizacion q^2/12
    cal.t = LOG.t;  cal.y = LOG.y;  cal.dt = LOG.dt;
    fprintf('Calibracion a 2 V: w0 = %.1f rad/s ; desv = %.2f rad/s (por diferencias: R = %.2f (rad/s)^2) ; cuantizacion teorica q^2/12 = %.2f (rad/s)^2 ; periodo medio = %.2f ms\n', ...
        cal.w0, sqrt(cal.Rvar), cal.R, cal.Rteorica, 1000*mean(LOG.dt));
end
