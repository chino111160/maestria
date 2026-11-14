function yhat = simular_arx(theta, u, y0, na, nb, nk)
% Simulacion LIBRE del modelo ARX: el modelo camina solo, usando sus propias salidas anteriores
% (nunca ve el y real, salvo las primeras muestras y0 que sirven de condicion inicial).
%   theta = [a1 ... a_na b1 ... b_nb]' ; u = entrada ; y0 = primeras k0-1 salidas reales (condicion inicial)
    u = u(:);  N = numel(u);
    k0 = max(na, nk + nb - 1) + 1;
    yhat = zeros(N, 1);
    yhat(1:k0-1) = y0(1:k0-1);
    a = theta(1:na);  b = theta(na+1:na+nb);
    for k = k0:N
        s = 0;
        for j = 1:na, s = s - a(j)*yhat(k-j); end
        for j = 1:nb, s = s + b(j)*u(k-nk-j+1); end
        yhat(k) = s;
    end
end
