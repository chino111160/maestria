function d = derivada(t, y)
%DERIVADA  Derivada numerica por diferencias centradas (equivale a gradient).

    t = t(:);  y = y(:);
    n = numel(y);
    d = zeros(n, 1);
    if n == 1
        return
    end
    d(1) = (y(2) - y(1)) / (t(2) - t(1));
    d(n) = (y(n) - y(n-1)) / (t(n) - t(n-1));
    for k = 2:n-1
        d(k) = (y(k+1) - y(k-1)) / (t(k+1) - t(k-1));
    end
end
