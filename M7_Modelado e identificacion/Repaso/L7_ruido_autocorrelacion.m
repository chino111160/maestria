%% Leccion 7 - Procesos estocasticos, ruido blanco y autocorrelacion
% Parte 1: un proceso y sus "realizaciones" (la misma maquina, cada vez una senal distinta)
% Parte 2: ruido blanco: su autocorrelacion y la banda de confianza (¿por que 1 de cada 20 rezagos "se sale"?)
% Parte 3: ruido con memoria: AR(1) y MA(1), con su autocorrelacion teorica
% Parte 4: la prueba de Ljung-Box como resumen
% Parte 5: ergodicidad: una sola senal larga basta
% Solo MATLAB base.

clear; clc; close all
rng(1);

%% PARTE 1: un proceso estocastico genera senales distintas cada vez
N = 200;
fprintf('PARTE 1: 5 realizaciones del MISMO proceso (ruido blanco, media 0, varianza 1), N = %d\n', N);
for i = 1:5
    e = randn(N,1);
    fprintf('   realizacion %d: media = %7.4f   varianza = %6.4f\n', i, mean(e), var(e,1));
end
fprintf('   -> cada senal es distinta, pero todas comparten la misma "personalidad" estadistica (media 0, varianza 1)\n\n');

%% PARTE 2: ruido blanco y su autocorrelacion
N = 100;  L = 20;  banda = 1.96/sqrt(N);
e = randn(N,1);
r = acf(e, L);
fprintf('PARTE 2: autocorrelacion de un ruido blanco (N = %d), banda 95%% = +-%.3f\n', N, banda);
fprintf('   r(1..5) = %s\n', mat2str(r(2:6)', 2));
fprintf('   rezagos 1..%d fuera de la banda: %d  (esperado por azar: %.0f)\n', L, sum(abs(r(2:end)) > banda), 0.05*L);
% repetimos el experimento muchas veces
T = 2000;  fuera = zeros(T,1);
for t = 1:T
    rr = acf(randn(N,1), L);
    fuera(t) = sum(abs(rr(2:end)) > banda);
end
fprintf('   en %d experimentos: promedio de rezagos fuera = %.2f de %d (%.1f %%);\n', T, mean(fuera), L, 100*mean(fuera)/L);
fprintf('   y el %.0f %% de los experimentos tiene AL MENOS un rezago fuera, aunque sea ruido blanco puro\n\n', 100*mean(fuera >= 1));

%% PARTE 3: ruido con memoria
N = 2000;  a = randn(N+100,1);
% AR(1): z_t = 0.8 z_{t-1} + a_t        -> rho_k = 0.8^k   (la memoria se apaga poco a poco)
z1 = zeros(N+100,1);
for t = 2:N+100, z1(t) = 0.8*z1(t-1) + a(t); end
z1 = z1(101:end);
% MA(1): z_t = a_t + 0.8 a_{t-1}        -> rho_1 = 0.8/(1+0.64), rho_k = 0 para k >= 2   (memoria de un solo paso)
z2 = a(102:end) + 0.8*a(101:end-1);
r1 = acf(z1, 6);  r2 = acf(z2, 6);
fprintf('PARTE 3: ruido con memoria (N = %d)\n', N);
fprintf('   AR(1), phi = 0.8:   estimada r(1..4) = %s\n', mat2str(r1(2:5)', 3));
fprintf('                       teorica  0.8^k   = %s\n', mat2str((0.8.^(1:4)), 3));
fprintf('   MA(1), theta = 0.8: estimada r(1..4) = %s\n', mat2str(r2(2:5)', 3));
fprintf('                       teorica          = %s   (rho1 = 0.8/(1+0.64) y despues 0)\n\n', mat2str([0.8/1.64 0 0 0], 3));

%% PARTE 4: Ljung-Box (un solo numero que resume 20 rezagos)
crit = 31.4104;
Nb = 100;  eb = randn(Nb,1);
za = zeros(Nb+100,1);  aa = randn(Nb+100,1);  for t = 2:Nb+100, za(t) = 0.8*za(t-1) + aa(t); end;  za = za(101:end);
fprintf('PARTE 4: Ljung-Box con 20 rezagos (critico = %.2f; Q mayor que eso = NO es ruido blanco)\n', crit);
fprintf('   ruido blanco (N = %d): Q = %6.1f  -> %s\n', Nb, ljungbox(eb), ternario(ljungbox(eb) < crit, 'parece ruido blanco', 'NO es blanco'));
fprintf('   AR(1) phi = 0.8     : Q = %6.1f  -> %s\n\n', ljungbox(za), ternario(ljungbox(za) < crit, 'parece ruido blanco', 'NO es blanco'));

nrej = 0;
for t = 1:2000, nrej = nrej + (ljungbox(randn(100,1)) > crit); end
fprintf('   en 2000 ruidos blancos distintos, Q supera el critico el %.1f %% de las veces (por diseno, ~5 %%): es una "falsa alarma" esperada\n\n', 100*nrej/2000);

%% PARTE 5: ergodicidad: una sola senal larga da los mismos numeros que muchas senales cortas
M = 2000;  Nt = 300;
Z = zeros(M, Nt);
for m = 1:M
    zz = zeros(1, Nt);  aa = randn(1, Nt);
    for t = 2:Nt, zz(t) = 0.8*zz(t-1) + aa(t); end
    Z(m,:) = zz;
end
col = Z(:, 250);                                        % el instante 250 de cada una de las 2000 realizaciones
zl = zeros(1,40000);  al = randn(1,40000);  for t = 2:40000, zl(t) = 0.8*zl(t-1) + al(t); end
fprintf('PARTE 5: AR(1), varianza teorica = 1/(1-0.64) = %.3f\n', 1/(1-0.64));
fprintf('   varianza PROMEDIANDO %d realizaciones en un instante fijo = %.3f\n', M, var(col,1));
fprintf('   varianza de UNA sola realizacion larga (40000 datos)      = %.3f\n', var(zl,1));

%% Figura
figure('Position', [100 100 1000 700]);
subplot(2,2,1); plot(randn(60,5)); grid on; title('1: cinco realizaciones del mismo ruido blanco'); xlabel('t');
subplot(2,2,2); stem(0:L, r, 'filled'); hold on; yline(banda, 'r--'); yline(-banda, 'r--'); grid on; ylim([-1 1]);
title('2: ACF de un ruido blanco (N = 100)'); xlabel('rezago k');
subplot(2,2,3); stem(0:6, r1, 'filled'); hold on; plot(0:6, 0.8.^(0:6), 'rs'); grid on; ylim([-0.2 1.05]);
legend('estimada', 'teorica 0.8^k'); title('3: AR(1): la memoria se apaga poco a poco'); xlabel('rezago k');
subplot(2,2,4); stem(0:6, r2, 'filled'); hold on; plot(0:6, [1 0.8/1.64 0 0 0 0 0], 'rs'); grid on; ylim([-0.2 1.05]);
legend('estimada', 'teorica'); title('3: MA(1): memoria de un solo paso'); xlabel('rezago k');

%% ---------------------- funciones locales ------------------------------
function r = acf(x, L)
x = x(:) - mean(x);  c0 = sum(x.^2);  r = zeros(L+1,1);
for k = 0:L, r(k+1) = sum(x(1+k:end) .* x(1:end-k)) / c0; end
end

function s = ternario(cond, a, b)
if cond, s = a; else, s = b; end
end

function Q = ljungbox(x)
r = acf(x, 20);  r = r(2:end);  n = numel(x);
Q = n*(n+2) * sum(r.^2 ./ (n - (1:20)'));
end
