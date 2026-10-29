function idx = indices_escalon(u)
%INDICES_ESCALON  Indices donde la entrada u cambia de valor (inicio de cada escalon).
%
%   idx = valveid.indices_escalon(u)   devuelve un vector columna con los
%   indices k (base 1) tales que u(k) ~= u(k-1).

    u   = u(:);
    idx = find(diff(u) ~= 0) + 1;
end
