function [theta, hist, K1] = rls_recursivo(Phi, y, lambda, P0, theta0)
% Minimos cuadrados recursivos con factor de olvido lambda (mismo algoritmo del manual, Listing 4.1).
%   Phi    : matriz de regresores (una fila por muestra, ver arx_regresores)
%   lambda : factor de olvido (1 = sin olvido, 0.99 = olvida despacio, 0.9 = olvida rapido)
%   P0     : valor inicial de P (matriz); P0 grande = "no se nada de theta" -> aprende rapido
%   theta0 : valor inicial del estimado (por defecto ceros)
% Cada muestra:  K = P*phi/(lambda + phi'*P*phi);  theta = theta + K*(y - phi'*theta);  P = (P - K*phi'*P)/lambda
% Devuelve theta final, la historia de theta (una fila por muestra) y la ganancia K de la primera muestra.
    y = y(:);  n = size(Phi, 1);  m = size(Phi, 2);
    if nargin < 5 || isempty(theta0), theta0 = zeros(m, 1); end
    theta = theta0(:);  P = P0;
    hist = zeros(n, m);
    K1 = [];
    for k = 1:n
        phi = Phi(k, :)';
        K = P*phi / (lambda + phi'*P*phi);
        if k == 1, K1 = K; end
        theta = theta + K*(y(k) - phi'*theta);
        P = (P - K*phi'*P) / lambda;
        hist(k, :) = theta';
    end
end
