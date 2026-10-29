%% Repaso M7 - Bloque A3: modelo AR y ecuaciones de Yule-Walker (Activity no. 1)
% Idea: una serie con "memoria" (el valor de hoy se parece al de ayer) se puede
% describir con una receta:  z[t] = phi1*z[t-1] + phi2*z[t-2] + ruido.
% Yule-Walker encuentra phi1 y phi2 a partir de cuanto se parece la serie a si misma.
% No necesita ningun toolbox.

clear; clc; close all

%% 1) Cargar la serie (100 datos en una fila) y quitarle el promedio
ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Actividad 1 Yule Walker', 'matlab', 'ar.txt');
z = readmatrix(ruta);
z = z(1, :);  z = z(~isnan(z));
z = z - mean(z);
N = numel(z);
fprintf('Datos: N = %d\n\n', N);

%% 2) Autocorrelacion: cuanto se parece la serie a si misma, k pasos despues
K = 10;
r = zeros(1, K+1);
for k = 0:K
    % convencion del curso: todos los rezagos usan los mismos datos (1 .. N-K)
    r(k+1) = sum(z(1:N-K) .* z(1+k:N-K+k));
end
r = r / r(1);                                             % r(1) es el rezago 0 (vale 1)
fprintf('2) Autocorrelacion r(1..4) = %s\n\n', mat2str(r(2:5), 3));

%% 3) Autocorrelacion parcial: ¿cuantos pasos atras "aportan" algo nuevo?
pacf = zeros(1, 6);
for p = 1:6
    phi_p = toeplitz(r(1:p)) \ r(2:p+1)';     % Yule-Walker de orden p
    pacf(p) = phi_p(end);                      % el ultimo coeficiente es la PACF
end
banda = 1.96 / sqrt(N);
fprintf('3) PACF(1..6) = %s   banda 95%% = +-%.3f\n', mat2str(pacf, 3), banda);
fprintf('   -> solo los rezagos 1 y 2 salen de la banda: orden p = 2\n\n');

%% 4) Yule-Walker con p = 2: se resuelve UN sistema de 2 ecuaciones
p = 2;
P   = toeplitz(r(1:p));            % [1 r1; r1 1]
phi = P \ r(2:p+1)';               % phi = P^-1 * rho
v_z = var(z, 1);                                % varianza de la serie
v_a = v_z * (1 - r(2:p+1) * phi);               % varianza del ruido que "empuja" la serie
fprintf('4) phi1 = %.6f   phi2 = %.6f\n', phi(1), phi(2));
fprintf('   varianza de la serie = %.6f   varianza del ruido = %.6f\n', v_z, v_a);
raices = roots([-phi(2) -phi(1) 1]);
fprintf('   raices del polinomio: |raiz| = %.4f  (> 1: el modelo es estable)\n\n', abs(raices(1)));

%% 5) Sintesis: generar una serie nueva con la receta y ruido nuevo
rng(1);
ze = zeros(1, N);  ze(1:2) = z(1:2);
a  = sqrt(v_a) * randn(1, N);
for t = 3:N
    ze(t) = phi(1)*ze(t-1) + phi(2)*ze(t-2) + a(t);
end
e = z - ze;                                      % error entre la serie real y la sintetizada
e0 = e - mean(e);
re = zeros(1, 4);
for k = 0:3, re(k+1) = sum(e0(1+k:end) .* e0(1:end-k)) / sum(e0.^2); end
fprintf('5) Error de sintesis: autocorrelacion r(1..3) = %s   (banda +-%.3f)\n', mat2str(re(2:4), 3), banda);
fprintf('   Si fuera ruido blanco, estaria casi todo dentro de la banda. No lo esta.\n');

%% Figura
figure('Position', [100 100 950 650]);
subplot(2,2,1); stem(0:K, r, 'filled'); grid on; yline(banda, 'r--'); yline(-banda, 'r--');
title('Autocorrelacion de la serie'); xlabel('rezago k');
subplot(2,2,2); stem(1:6, pacf, 'filled'); grid on; yline(banda, 'r--'); yline(-banda, 'r--');
title('PACF: corta despues del rezago 2'); xlabel('rezago k');
subplot(2,2,3); plot(1:N, z, 'b', 1:N, ze, 'r'); grid on; legend('real', 'sintetizada');
title('Serie real vs. sintetizada'); xlabel('t');
subplot(2,2,4); stem(0:3, re, 'filled'); grid on; yline(banda, 'r--'); yline(-banda, 'r--');
title('Autocorrelacion del error (no es ruido blanco)'); xlabel('rezago k');
