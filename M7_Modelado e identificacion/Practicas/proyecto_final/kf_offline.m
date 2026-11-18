function F = kf_offline(y, u, A)
% Corre el MISMO paso de Kalman que el lazo en linea (kf_paso) sobre datos ya registrados.
%   y, u : velocidad medida y voltaje aplicado en cada ventana, en variaciones (y - w0, u - u0)
% F.xf (n+1 x N) estado corregido ; F.w velocidad estimada ; F.d perturbacion estimada (V) ; F.dstd su desv. estandar ;
% F.nu innovacion ; F.S su varianza ; F.nis innovacion normalizada ; F.K ganancias
    N = numel(y);  na = size(A.Ga, 1);                % n+1 si el modelo esta aumentado, n si no
    xp = zeros(na,1);  Pp = A.P0;
    F.xf = zeros(na,N);  F.w = zeros(N,1);  F.d = zeros(N,1);  F.dstd = zeros(N,1);
    F.nu = zeros(N,1);  F.S = zeros(N,1);  F.K = zeros(na,N);
    for j = 1:N
        [xf, Pf, xp, Pp, nu, S, K] = kf_paso(xp, Pp, y(j), u(j), A);
        F.xf(:,j) = xf;  F.w(j) = A.Ca*xf + A.Da*u(j);  F.d(j) = xf(end);  F.dstd(j) = sqrt(Pf(end,end));
        F.nu(j) = nu;  F.S(j) = S;  F.K(:,j) = K;
    end
    F.nis = F.nu.^2./F.S;
end
