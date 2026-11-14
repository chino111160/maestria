function [Phi, yv, k0] = arx_regresores(y, u, na, nb, nk)
% Arma la matriz de regresores del modelo ARX  y(k) + a1 y(k-1) + ... + a_na y(k-na) = b1 u(k-nk) + ... + b_nb u(k-nk-nb+1)
%   Phi(k,:) = [ -y(k-1) ... -y(k-na)   u(k-nk) ... u(k-nk-nb+1) ]     yv(k) = y(k)
% Con theta = [a1 ... a_na  b1 ... b_nb]' se cumple  yv = Phi*theta + error.
% nk = retardo (en muestras) entre la entrada y su efecto: nk = 1 es el valor del manual ([1 1 1]);
% nk = 0 permite que u(k) afecte a y(k) (pasa si y(k) es un promedio sobre la misma ventana de u(k)).
    y = y(:);  u = u(:);  N = numel(y);
    k0 = max(na, nk + nb - 1) + 1;          % primera muestra que tiene todo su pasado disponible
    n  = N - k0 + 1;
    Phi = zeros(n, na + nb);
    for j = 1:na, Phi(:, j) = -y(k0-j : N-j); end
    for j = 1:nb, Phi(:, na+j) = u(k0-nk-j+1 : N-nk-j+1); end
    yv = y(k0:N);
end
