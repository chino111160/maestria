%% Leccion 8 - Modelos AR, MA, ARMA y las ecuaciones de Yule-Walker
% Idea: una serie con memoria se modela como ruido blanco a_t pasado por un "filtro":
%   AR(p)  : z_t = phi1 z_{t-1} + ... + phi_p z_{t-p} + a_t        (la salida recuerda su propio pasado)
%   MA(q)  : z_t = a_t + theta1 a_{t-1} + ... + theta_q a_{t-q}    (la salida recuerda los empujones pasados)
%   ARMA   : las dos cosas a la vez
% Parte 1: la "firma" (ACF y PACF) de cada modelo     Parte 2: Yule-Walker recupera un AR conocido
% Parte 3: por que con MA no es tan directo            Parte 4: AR + ruido de medicion = ARMA
% Parte 5: los datos reales ar.txt de la Actividad 1
% Solo MATLAB base.

clear; clc; close all
rng(1);

%% PARTE 1: la firma de cada modelo
N = 5000;  burn = 200;
a  = randn(N+burn, 1);
phi = [0.6 -0.4];
zAR = filter(1, [1 -phi], a);          zAR = zAR(burn+1:end);          % AR(2):  z_t = 0.6 z_{t-1} - 0.4 z_{t-2} + a_t
th  = 0.8;
zMA = filter([1 th], 1, a);            zMA = zMA(burn+1:end);          % MA(1):  z_t = a_t + 0.8 a_{t-1}
L = 8;
rAR = acf(zAR, L);   pAR = pacf_yw(rAR, L);
rMA = acf(zMA, L);   pMA = pacf_yw(rMA, L);
banda = 1.96/sqrt(N);
fprintf('PARTE 1: firmas (N = %d, banda 95%% = +-%.3f)\n', N, banda);
fprintf('   AR(2)  ACF  (1..6): %s   <- decae poco a poco\n', mat2str(rAR(2:7)', 2));
fprintf('   AR(2)  PACF (1..6): %s   <- CORTA despues del rezago 2\n', mat2str(pAR(1:6)', 2));
fprintf('   MA(1)  ACF  (1..6): %s   <- CORTA despues del rezago 1\n', mat2str(rMA(2:7)', 2));
fprintf('   MA(1)  PACF (1..6): %s   <- decae poco a poco\n\n', mat2str(pMA(1:6)', 2));

%% PARTE 2: Yule-Walker recupera los coeficientes del AR(2)
p = 2;
P = toeplitz(rAR(1:p));                 % [1 r1; r1 1]
phi_hat = P \ rAR(2:p+1);               % phi = P^-1 * rho    (las ecuaciones de Yule-Walker)
v_z = var(zAR, 1);
v_a = v_z * (1 - rAR(2:p+1)' * phi_hat);
fprintf('PARTE 2: Yule-Walker (N = %d)\n', N);
fprintf('   P = [1 %.3f; %.3f 1],  rho = [%.3f; %.3f]\n', rAR(2), rAR(2), rAR(2), rAR(3));
fprintf('   phi estimado = %s   (real: %s)\n', mat2str(phi_hat', 3), mat2str(phi, 3));
fprintf('   varianza del ruido estimada = %.3f   (real: 1)\n', v_a);
pol = roots([1 -phi_hat']);
fprintf('   polos = %s, |p| = %.3f  -> %s\n', mat2str(pol.', 3), abs(pol(1)), ternario(max(abs(pol)) < 1, 'estable', 'INESTABLE'));
% con pocos datos la estimacion varia mucho de una muestra a otra
R = 500;  est = zeros(R,2);
for i = 1:R
    ai = randn(100+burn,1);  zi = filter(1, [1 -phi], ai);  zi = zi(burn+1:end);
    ri = acf(zi, 2);  est(i,:) = (toeplitz(ri(1:2)) \ ri(2:3))';
end
fprintf('   con N = 100, en %d repeticiones: phi1 = %.3f +- %.3f,  phi2 = %.3f +- %.3f   (real 0.6, -0.4)\n\n', ...
        R, mean(est(:,1)), std(est(:,1)), mean(est(:,2)), std(est(:,2)));

%% PARTE 3: con un MA(1) no hay un sistema lineal: hay que resolver una ecuacion de segundo grado
% rho1 = theta/(1 + theta^2)  ->  rho1 theta^2 - theta + rho1 = 0
r1 = rMA(2);
disc = 1 - 4*r1^2;
fprintf('PARTE 3: MA(1) con theta = 0.8 -> rho1 teorico = %.4f (el maximo posible es 0.5)\n', th/(1+th^2));
fprintf('   rho1 estimado de los datos = %.4f\n', r1);
if disc >= 0
    fprintf('   theta = (1 - sqrt(1 - 4 r1^2)) / (2 r1) = %.3f   (real 0.8)\n', (1 - sqrt(disc))/(2*r1));
else
    fprintf('   1 - 4 r1^2 = %.3f < 0: la ecuacion NO tiene solucion real (el estimado salio de la zona valida)\n', disc);
end
fprintf('   -> por eso no se usa Yule-Walker directo con MA: es no lineal y puede fallar.\n\n');

%% PARTE 4: un AR(1) medido con un sensor ruidoso se convierte en un ARMA(1,1)
Nb = 5000;  ab = randn(Nb+burn,1);
zz = filter(1, [1 -0.8], ab);  zz = zz(burn+1:end);                       % AR(1) puro
yy = zz + 1.0*randn(Nb,1);                                                % + ruido de medicion (desv. 1)
rz = acf(zz, 6);  ry = acf(yy, 6);  pz = pacf_yw(rz, 6);  py = pacf_yw(ry, 6);
c = var(zz,1)/(var(zz,1) + 1);
fprintf('PARTE 4: AR(1) con phi = 0.8, sin y con ruido de medicion\n');
fprintf('   PACF sin ruido (1..4): %s   <- AR(1): corta tras el 1\n', mat2str(pz(1:4)', 2));
fprintf('   PACF con ruido (1..4): %s   <- ya NO corta: parece ARMA\n', mat2str(py(1:4)', 2));
fprintf('   ACF con ruido r1 = %.3f  (teoria 0.8*%.3f = %.3f): la ACF decae como el AR pero mas abajo\n\n', ry(2), c, 0.8*c);

%% PARTE 5: los datos reales ar.txt de la Actividad 1
ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Actividad 1 Yule Walker', 'matlab', 'ar.txt');
zr = readmatrix(ruta);  zr = zr(1,:)';  zr = zr(~isnan(zr));  zr = zr - mean(zr);  Nr = numel(zr);
rr = acf(zr, 10);  pr = pacf_yw(rr, 10);
fprintf('PARTE 5: ar.txt (N = %d), banda 95%% = +-%.3f\n', Nr, 1.96/sqrt(Nr));
fprintf('   PACF (1..5) = %s  -> sale de la banda en 1 y 2: p = 2\n', mat2str(pr(1:5)', 3));
phr = toeplitz(rr(1:2)) \ rr(2:3);
fprintf('   Yule-Walker, convencion estandar: phi = %s\n', mat2str(phr', 4));
% convencion del curso (todos los rezagos usan los mismos datos 1..N-10)
rc = zeros(1,11);  for k = 0:10, rc(k+1) = sum(zr(1:Nr-10) .* zr(1+k:Nr-10+k)); end;  rc = rc/rc(1);
phc = toeplitz(rc(1:2)) \ rc(2:3)';
fprintf('   Yule-Walker, convencion del curso:   phi = %s   (el del informe de la Actividad 1)\n', mat2str(phc', 4));

%% Figura
figure('Position', [100 100 1000 700]);
bn = banda;
subplot(2,2,1); stem(0:L, rAR, 'filled'); hold on; yline(bn,'r--'); yline(-bn,'r--'); grid on; title('AR(2): ACF (decae)'); ylim([-1 1]);
subplot(2,2,2); stem(1:L, pAR, 'filled'); hold on; yline(bn,'r--'); yline(-bn,'r--'); grid on; title('AR(2): PACF (corta tras 2)'); ylim([-1 1]);
subplot(2,2,3); stem(0:L, rMA, 'filled'); hold on; yline(bn,'r--'); yline(-bn,'r--'); grid on; title('MA(1): ACF (corta tras 1)'); ylim([-1 1]); xlabel('rezago');
subplot(2,2,4); stem(1:L, pMA, 'filled'); hold on; yline(bn,'r--'); yline(-bn,'r--'); grid on; title('MA(1): PACF (decae)'); ylim([-1 1]); xlabel('rezago');

%% ---------------------- funciones locales ------------------------------
function r = acf(x, L)
x = x(:) - mean(x);  c0 = sum(x.^2);  r = zeros(L+1,1);
for k = 0:L, r(k+1) = sum(x(1+k:end) .* x(1:end-k)) / c0; end
end

function pa = pacf_yw(r, pm)
% PACF(p) = ultimo coeficiente del ajuste AR(p) por Yule-Walker
pa = zeros(pm,1);
for q = 1:pm
    f = toeplitz(r(1:q)) \ r(2:q+1);
    pa(q) = f(end);
end
end

function s = ternario(cond, a, b)
if cond, s = a; else, s = b; end
end
