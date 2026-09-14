function [k_ini, k_fin] = segmento_escalon(u, k_esc)
%SEGMENTO_ESCALON  Rango de muestras del escalon que empieza en k_esc.
%
%   [k_ini, k_fin] = valveid.segmento_escalon(u, k_esc)
%   El segmento va desde k_esc hasta justo antes del siguiente cambio de
%   entrada (o hasta el final del registro).

    idx        = valveid.indices_escalon(u);
    siguientes = idx(idx > k_esc);
    k_ini      = k_esc;
    if isempty(siguientes)
        k_fin = numel(u);
    else
        k_fin = siguientes(1) - 1;
    end
end
