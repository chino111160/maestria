function [xh, yh] = observador_ss(G, H, C, D, Ke, u, y)
% observador de Ackermann (ganancia fija); xh(:,k) es el estado estimado y yh(k) la velocidad estimada
    N = numel(u);  n = size(G,1);  xe = zeros(n,1);  xh = zeros(n,N);  yh = zeros(N,1);
    for k = 1:N
        yh(k) = C*xe + D*u(k);  xh(:,k) = xe;
        xe = G*xe + H*u(k) + Ke*(y(k) - yh(k));
    end
end
