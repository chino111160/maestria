% PROYECTO FINAL - KALMAN: ANALISIS FUERA DE LINEA de lo registrado por pf_kalman_en_linea (no usa la myDAQ).
% 1) Temporizacion del lazo (Ts media y dispersion, tiempo de calculo).   2) R medida frente a la cuantizacion teorica.
% 3) Referencia fuera de linea: pendiente por minimos cuadrados del angulo acumulado en ventanas centradas (no causal).
% 4) Comparacion: medicion cruda, media movil con el mismo retardo efectivo, observador de Ackermann y Kalman: RMSE y error maximo.
% 5) Consistencia del Kalman: innovacion de media cero, NIS dentro del intervalo y blancura (autocorrelacion).
% 6) Barrido de Q (factores sobre qx y qd) re-filtrando los mismos datos: NIS, blancura y RMSE.   7) Estimacion de la carga d.
clear; clc; close all;
L = load('pf_kalman_datos.mat');  Ts = L.Ts;  kppr = L.kppr;  y0 = L.y0;  R = L.R;  Q = L.Q;
a = L.a;  b0 = L.b0;  b1 = L.b1;  u0 = L.u0;  u = L.u(:);  reg = L.reg;  freno = L.freno;
t = reg(:, 1);  y = reg(:, 3);  N = numel(t);
B = a*b0 + b1;  Ga = [a B; 0 1];  Ha = [B; 0];  Ca = [1 b0];

%% 1) Temporizacion (R5)
dt = diff([0; t]);
fprintf('Periodo de lazo: media %.4f s, desviacion %.4f s, maximo %.4f s (nominal %.3f s)\n', mean(dt), std(dt), max(dt), Ts);
fprintf('Calculo del filtro por muestra: media %.2f ms, maximo %.2f ms (%.1f %% del periodo)\n', 1e3*mean(reg(:, 9)), 1e3*max(reg(:, 9)), 100*max(reg(:, 9))/Ts);

%% 2) Ruido de medicion (R4)
fprintf('\nR medida = %.3f (rad/s)^2 ; cuantizacion teorica (kppr/Ts)^2/12 = %.3f ; cociente %.1f\n', R, L.Rcuant, R/L.Rcuant);

%% 3) Referencia fuera de linea (R7): pendiente LS del angulo en ventanas de 2m+1 muestras, centrada
theta = (reg(:, 10) - reg(1, 10))*kppr;
m = 4;  ref = nan(N, 1);
for k = m+1:N-m
    j = k-m:k+m;  tj = t(j) - mean(t(j));
    ref(k) = sum(tj .* (theta(j) - mean(theta(j)))) / sum(tj.^2);
end
refm = nan(N, 1);  refm(2:end) = (ref(1:end-1) + ref(2:end))/2;      % velocidad media del periodo k (punto medio)
ok = ~isnan(refm);  ok(1:m+2) = false;  ok(end-m:end) = false;

%% 4) Estimadores comparados
[yh, dh, nu, S] = kf_replay(y - y0, u - u0, Q, R, Ga, Ha, Ca, b0);   % Kalman (re-ejecutado con el Q del registro)
yh = yh + y0;
fprintf('Coherencia con lo registrado en linea: max|yhat - yhat_linea| = %.2e rad/s\n', max(abs(yh - reg(:, 4))));
% observador de Ackermann del sistema aumentado (predictor), polos reales mas rapidos que la planta
polos = [0.55 0.65];
O = [Ca; Ca*Ga];  Lack = polyvalm(poly(polos), Ga) * (O \ [0; 1]);
xo = [0; 0];  yo = zeros(N, 1);
for k = 1:N
    ud = u(k) - u0;  yo(k) = Ca*xo + b0*ud;
    xo = Ga*xo + Ha*ud + Lack*((y(k) - y0) - yo(k));
end
yo = yo + y0;
lagKF = retardo(yh, refm, ok);
M = max(1, round(2*lagKF + 1));                 % media movil con el mismo retardo efectivo: retardo = (M-1)/2
ym = movmean(y, [M-1 0]);  ym(1:M-1) = y(1:M-1);
est = {'medicion cruda', sprintf('media movil (M=%d)', M), 'observador Ackermann', 'Kalman'};
Y = [y ym yo yh];
fprintf('\nObservador de Ackermann: polos [%.2f %.2f], L = [%.3f %.3f]\n', polos, Lack);
fprintf('Retardo efectivo (muestras): KF %.2f, media movil %.2f\n', lagKF, retardo(ym, refm, ok));
cf = false(N, 1);  for i = 1:size(freno, 1), cf(t > freno(i, 1)-1 & t < freno(i, 2)+2) = true; end
fprintf('\nComparacion frente a la referencia fuera de linea (rad/s):\n  %-24s %9s %9s %9s %9s\n', 'estimador', 'RMSE', 'max|e|', 'RMSE s/fr', 'RMSE c/fr');
for i = 1:4
    e = Y(:, i) - refm;
    fprintf('  %-24s %9.2f %9.2f %9.2f %9.2f\n', est{i}, rms(e(ok)), max(abs(e(ok))), rms(e(ok & ~cf)), rms(e(ok & cf)));
end

%% 5) Consistencia del Kalman (NIS, innovacion, blancura)
nis = nu.^2 ./ S;  lim = 1 + [-1 1]*1.96*sqrt(2/N);
fprintf('\nInnovacion: media %.3f rad/s (desv. %.3f)\n', mean(nu), std(nu));
fprintf('NIS medio = %.2f ; intervalo 95 %% [%.2f, %.2f] -> %s ; %.1f %% de muestras sobre 3.84\n', mean(nis), lim, ...
    ternario(mean(nis) >= lim(1) && mean(nis) <= lim(2), 'DENTRO', 'FUERA'), 100*mean(nis > 3.84));
[r, fuera] = blancura(nu, 25);
fprintf('Blancura: r(1) = %.2f ; %d de 25 retardos fuera de +-%.3f\n', r(1), fuera, 1.96/sqrt(N));

%% 6) Barrido de Q
fprintf('\nBarrido de Q (factores sobre qx y qd; R fija):\n  fqx   fqd   NIS medio   lags fuera   RMSE [rad/s]\n');
for fx = [0.1 1 10]
    for fd = [0.1 1 10]
        [yb, ~, nub, Sb] = kf_replay(y - y0, u - u0, diag([Q(1,1)*fx Q(2,2)*fd]), R, Ga, Ha, Ca, b0);
        [~, fb] = blancura(nub, 25);
        fprintf('  %4.1f  %4.1f   %8.2f   %9d   %9.2f\n', fx, fd, mean(nub.^2./Sb), fb, rms(yb(ok) + y0 - refm(ok)));
    end
end

%% 7) Carga estimada y figuras
fprintf('\nCarga estimada d (ciclo de trabajo equivalente): reposo %.3f, freno suave min %.3f, freno fuerte min %.3f\n', ...
    mean(dh(t > 2 & t < 8)), min(dh(t > freno(1, 1) & t < freno(1, 2)+1)), min(dh(t > freno(2, 1) & t < freno(2, 2)+1)));
figure;
plot(t, y, '.', 'Color', [0.7 0.7 0.7]);  hold on;  plot(t, refm, 'k', t, ym, t, yo, t, yh, 'LineWidth', 1.2);  grid on;
xlabel('t [s]');  ylabel('velocidad [rad/s]');  title('Estimadores frente a la referencia fuera de linea');
legend('cruda', 'referencia', est{2}, est{3}, est{4});
figure;
subplot(2, 1, 1);  stairs(t, u, 'LineWidth', 1.2);  grid on;  ylabel('u');  title('Entrada y carga estimada');
subplot(2, 1, 2);  plot(t, dh, 'LineWidth', 1.2);  grid on;  ylabel('d estimada');  xlabel('t [s]');
for i = 1:size(freno, 1), xregion(freno(i, 1), freno(i, 2), 'FaceColor', 'r', 'FaceAlpha', 0.12); end
figure;
subplot(2, 1, 1);  plot(t, nis);  hold on;  yline(3.84, '--r');  yline(1, 'k');  grid on;  ylabel('NIS');  title('Consistencia');
subplot(2, 1, 2);  stem(1:25, r);  hold on;  yline([-1 1]*1.96/sqrt(N), '--r');  grid on;  ylabel('autocorrelacion de la innovacion');  xlabel('retardo');

function [yh, dh, nu, S] = kf_replay(yd, ud, Q, R, Ga, Ha, Ca, b0)
    % Mismo filtro que pf_kalman_en_linea, aplicado a los datos registrados.
    N = numel(yd);  yh = zeros(N, 1);  dh = yh;  nu = yh;  S = yh;
    xh = [0; 0];  P = diag([R, 0.01]);
    for k = 1:N
        nu(k) = yd(k) - (Ca*xh + b0*ud(k));
        S(k) = Ca*P*Ca' + R;  K = P*Ca'/S(k);
        xh = xh + K*nu(k);
        P = (eye(2) - K*Ca)*P*(eye(2) - K*Ca)' + K*R*K';
        yh(k) = Ca*xh + b0*ud(k);  dh(k) = xh(2);
        xh = Ga*xh + Ha*ud(k);  P = Ga*P*Ga' + Q;
    end
end

function lag = retardo(est, ref, ok)
    % Retardo efectivo (muestras) del estimador respecto a la referencia: lag que minimiza el error, con refinamiento parabolico.
    rr = zeros(1, 9);
    for l = 0:8
        k = find(ok); k = k(k > 9);
        rr(l+1) = rms(est(k) - ref(k-l));
    end
    [~, i] = min(rr);
    if i > 1 && i < 9, lag = (i-1) + 0.5*(rr(i-1) - rr(i+1)) / (rr(i-1) - 2*rr(i) + rr(i+1)); else, lag = i-1; end
end

function [r, fuera] = blancura(nu, nl)
    % Autocorrelacion normalizada de la innovacion hasta el retardo nl y numero de retardos fuera de +-1.96/sqrt(N).
    N = numel(nu);  nu = nu - mean(nu);  r = zeros(1, nl);
    for l = 1:nl, r(l) = sum(nu(1:N-l) .* nu(1+l:N)) / sum(nu.^2); end
    fuera = sum(abs(r) > 1.96/sqrt(N));
end

function s = ternario(c, a, b)
    if c, s = a; else, s = b; end
end
