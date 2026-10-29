%% Repaso de la Tarea 1 de ENOVA (Assignment no. 1) - Problemas 1 y 2: series temporales
% P1: temperaturas de un reactor -> ¿la temperatura de ahora se parece a la de hace 1 minuto?
% P2: simular un AR(2) y ver como la autocorrelacion estimada depende del numero de datos N.
% Misma logica que Practicas/Assignment no. 1/matlab/assignment1.m. Solo MATLAB base.

clear; clc; close all

%% ---------------------------- PROBLEMA 1 ----------------------------
z = [200 202 208 204 204 207 207 204 202 199 201 198 200 ...
     202 203 205 207 211 204 206 203 203 201 198 200 206 ...
     207 206 200 203 203 200 200 195 202 204 207 206 200];       % 39 temperaturas, una por minuto
N = numel(z);
mu = mean(z);

% c_k: "covarianza" entre la serie y ella misma desplazada k pasos  (se divide entre N)
c = zeros(1, 4);
for k = 0:3
    c(k+1) = sum((z(1:N-k) - mu) .* (z(1+k:N) - mu)) / N;
end
r = c(2:4) / c(1);                          % r_k = c_k / c_0  (vale entre -1 y 1)
banda = 2 / sqrt(N);

fprintf('P1: N = %d datos, media = %.2f\n', N, mu);
fprintf('    c0..c3 = %s\n', mat2str(c, 5));
fprintf('    r1, r2, r3 = %s\n', mat2str(r, 4));
fprintf('    banda +-2/sqrt(N) = +-%.3f  ->  r1 %s\n\n', banda, ...
        ternario(abs(r(1)) > banda, 'SALE de la banda: hay autocorrelacion', 'esta dentro de la banda'));

%% ---------------------------- PROBLEMA 2 ----------------------------
% z_t + 0.35 z_{t-1} - 0.20 z_{t-2} = a_t   ->   z_t = -0.35 z_{t-1} + 0.20 z_{t-2} + a_t
phi1 = -0.35;  phi2 = 0.20;
rho1_teo = phi1 / (1 - phi2);               % valor TEORICO de la autocorrelacion en el rezago 1
rho2_teo = phi1*rho1_teo + phi2;            % ... y en el rezago 2
fprintf('P2: valores teoricos del AR(2): rho1 = %.4f, rho2 = %.4f\n', rho1_teo, rho2_teo);

rng(2);                                     % semilla fija: resultados repetibles
Ns = [300 200 70];
for i = 1:3
    zs = simular_ar2(phi1, phi2, Ns(i), 100);
    rr = acf_est(zs, 15);
    fprintf('    N = %3d: r1 = %7.3f  r2 = %7.3f   (banda 95%% = +-%.3f)\n', Ns(i), rr(2), rr(3), 1.96/sqrt(Ns(i)));
    R{i} = rr;
end

%% Figura
figure('Position', [100 100 1000 650]);
subplot(2,2,[1 2]); plot(1:N, z, 'o-', 'LineWidth', 1.3); grid on
xlabel('t [min]'); ylabel('temperatura'); title('P1: temperaturas del reactor');
subplot(2,2,3); scatter(z(1:end-1), z(2:end), 40, 'filled'); grid on
xlabel('z_t'); ylabel('z_{t+1}'); title(sprintf('P1: z_{t+1} contra z_t   (r_1 = %.2f)', r(1)));
subplot(2,2,4); hold on; grid on
for i = 1:3
    stem((0:15) + (i-2)*0.25, R{i}, 'filled', 'MarkerSize', 3);
end
plot(0:15, [1 rho1_teo rho2_teo zeros(1,13)], 'k.', 'MarkerSize', 1);   % para ajustar la leyenda
yline(0, 'k'); legend('N=300', 'N=200', 'N=70'); xlabel('rezago k'); title('P2: autocorrelacion del AR(2) simulado');

%% ---------------------- funciones locales ------------------------------
function zs = simular_ar2(phi1, phi2, N, burn)
Nt = N + burn;  a = randn(1, Nt);  z = zeros(1, Nt);
for k = 3:Nt, z(k) = phi1*z(k-1) + phi2*z(k-2) + a(k); end
zs = z(burn+1:end);                          % se descartan los primeros 'burn' datos (arranque)
end

function r = acf_est(x, pmax)
N = numel(x);  mu = mean(x);  c = zeros(1, pmax+1);
for k = 0:pmax, c(k+1) = sum((x(1:N-k) - mu) .* (x(1+k:N) - mu)) / N; end
r = c / c(1);
end

function s = ternario(cond, a, b)
if cond, s = a; else, s = b; end
end
