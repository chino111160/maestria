function [u, cue] = pf_perfil(t)
% Escenario de 60 s del proyecto final (guia A4): escalones de voltaje en la region lineal (0.6-3.25 V) y dos aplicaciones
% del freno de friccion a distinto nivel. El voltaje NO depende del filtro (lazo abierto), asi que el escenario se puede
% repetir exactamente fuera de linea sobre los datos registrados.
%   u   : voltaje en ao0 [V]
%   cue : 0 = sin freno ; 1 = FRENO SUAVE (16-20 s, con 3 V) ; 2 = FRENO FUERTE (46-50 s, con 3 V)
    if t < 10,        u = 2;
    elseif t < 30,    u = 3;
    elseif t < 40,    u = 2;
    else,             u = 3;
    end
    cue = 0;
    if t >= 16 && t < 20, cue = 1; end
    if t >= 46 && t < 50, cue = 2; end
end
