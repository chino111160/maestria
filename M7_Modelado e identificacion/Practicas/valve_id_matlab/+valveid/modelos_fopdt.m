function mods = modelos_fopdt(info, senal)
%MODELOS_FOPDT  Construye los tres modelos FOPDT del analisis grafico.
%
%   mods = valveid.modelos_fopdt(info)
%   mods = valveid.modelos_fopdt(info, 'flujo')
%
%   Devuelve una estructura con los campos .Miller, .Analitico y .ZN, cada uno
%   un modelo FOPDT:
%
%              K * exp(-theta*s)
%      G(s) = -------------------
%                 tau*s + 1
%
%   Definiciones usadas (cambialas aqui si tu docente usa otras):
%
%     Ziegler-Nichols (tangente)
%         theta = corte de la tangente con la linea base
%         tau   = distancia entre los dos cortes de la tangente
%     Miller
%         theta = igual que ZN
%         tau   = t(63.2 %) - theta
%     Analitico (dos puntos, Smith)
%         tau   = 1.5 * ( t(63.2 %) - t(28.3 %) )
%         theta = t(63.2 %) - tau

    if nargin < 2, senal = ''; end

    K = info.K;

    % --- Ziegler-Nichols (tangente) --------------------------------------
    theta_zn = max(info.t_corte_y0 - info.t_esc, 0);
    tau_zn   = max(info.t_corte_yinf - info.t_corte_y0, eps);

    % --- Miller ----------------------------------------------------------
    theta_mi = theta_zn;
    tau_mi   = max(info.t632 - theta_mi, eps);

    % --- Analitico (dos puntos) ------------------------------------------
    tau_an   = max(1.5 * (info.t632 - info.t283), eps);
    theta_an = max(info.t632 - tau_an, 0);

    mods.Miller    = crear(K, tau_mi, theta_mi, info, 'Miller',          senal);
    mods.Analitico = crear(K, tau_an, theta_an, info, 'Analitico',       senal);
    mods.ZN        = crear(K, tau_zn, theta_zn, info, 'Ziegler-Nichols', senal);
end

% -------------------------------------------------------------------------
function m = crear(K, tau, theta, info, metodo, senal)
    m = struct('K', K, 'tau', tau, 'theta', theta, ...
               'u0', info.u0, 'y0', info.y0, 'metodo', metodo, 'senal', senal);
end
