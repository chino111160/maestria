function [xh, yh, Kk, nisv] = kalman_ss(G, H, C, D, Q, R, u, y)
% filtro de Kalman discreto (listing 5.3 del manual, con el termino directo D)
    N = numel(u);  n = size(G,1);
    xk = zeros(n,1);  Pk = eye(n);
    xh = zeros(n,N);  yh = zeros(N,1);  Kk = zeros(n,N);  nisv = zeros(N,1);
    % k = 1: solo correccion con la primera medicion
    S = C*Pk*C' + R;  Kk(:,1) = Pk*C'/S;  inn = y(1) - C*xk - D*u(1);  nisv(1) = inn^2/S;
    xk = xk + Kk(:,1)*inn;  Pk = (eye(n) - Kk(:,1)*C)*Pk;  xh(:,1) = xk;  yh(1) = C*xk + D*u(1);
    for k = 2:N
        xk = G*xk + H*u(k-1);  Pk = G*Pk*G' + Q;                % prediccion
        S = C*Pk*C' + R;  Kk(:,k) = Pk*C'/S;                    % actualizacion con la medicion y(k)
        inn = y(k) - C*xk - D*u(k);  nisv(k) = inn^2/S;
        xk = xk + Kk(:,k)*inn;  Pk = (eye(n) - Kk(:,k)*C)*Pk;
        xh(:,k) = xk;  yh(k) = C*xk + D*u(k);
    end
end
