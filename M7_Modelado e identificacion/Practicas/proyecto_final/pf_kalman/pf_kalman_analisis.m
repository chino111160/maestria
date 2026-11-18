% PROYECTO FINAL - KALMAN: ANALISIS FUERA DE LINEA de lo registrado por pf_kalman_en_linea (no usa la myDAQ).
% 1) Temporizacion del lazo (Ts media y dispersion, tiempo de calculo).   2) Ruido de medicion frente a la cuantizacion teorica.
% 3) Referencia fuera de linea: pendiente por minimos cuadrados del angulo acumulado en ventanas centradas (no causal).
% 4) Comparacion: medicion cruda, media movil (igual ruido residual que el Kalman), observador de Ackermann y Kalman: RMSE, error maximo.
% 5) Consistencia del Kalman: innovacion de media cero, NIS dentro del intervalo y blancura (autocorrelacion).
% 6) Barrido de Q (factores sobre qx y qd) re-filtrando los mismos datos: NIS, blancura y RMSE.   7) Estimacion de la carga d y nivel de los frenos.
clear; clc; close all;
L = load('pf_kalman_datos.mat');  Ts = L.Ts;  kppr = L.kppr;  y0 = L.y0;  Q = L.Q;
a = L.a;  b0 = L.b0;  b1 = L.b1;  u0 = L.u0;  u = L.u(:);  reg = L.reg;  freno = L.freno;
t = reg(:, 1);  y = reg(:, 3);  N = numel(t);
par_log = struct('Ts', Ts, 'y0', y0, 'a', a, 'b0', b0, 'b1', b1, 'u0', u0, 'Rq', L.Rq, 'sigt2', L.sigt2, 'Rth', L.Rth, 'Rv', L.Rv);   % valores usados en linea
% R del angulo recalculada con segundas diferencias del registro estacionario (robusta a variaciones lentas de velocidad)
dth = L.yr(:) .* diff(L.tr(:));  d2 = diff(dth(round(3/Ts)+1:end));
Rth = var(d2)/6;  sigt2 = max(Rth - L.Rq, 0)/y0^2;
par = par_log;  par.Rth = Rth;  par.sigt2 = sigt2;
z = (reg(:, 10) - L.cnt0)*kppr;                % angulo acumulado medido

%% 1) Temporizacion (R5)
dt = diff([0; t]);
fprintf('Periodo de lazo: media %.4f s, desviacion %.4f s, maximo %.4f s (nominal %.3f s)\n', mean(dt), std(dt), max(dt), Ts);
fprintf('Calculo del filtro por muestra: media %.2f ms, maximo %.2f ms (%.1f %% del periodo)\n', 1e3*mean(reg(:, 9)), 1e3*max(reg(:, 9)), 100*max(reg(:, 9))/Ts);

%% 2) Ruido de medicion (R4)
fprintf('\nRuido sobre el angulo (segundas diferencias): R = %.5f rad^2 ; cuantizacion teorica kppr^2/12 = %.5f ; cociente %.1f ; jitter de lectura sigma = %.2f ms\n', ...
    Rth, L.Rq, Rth/L.Rq, 1e3*sqrt(sigt2));
if abs(L.Rth - Rth) > 0.01*Rth, fprintf('(en linea se uso R = %.4f rad^2, calculada con otro metodo; aqui se re-filtra con el valor de arriba)\n', L.Rth); end
fprintf('(ruido de la velocidad por diferencias de cuentas, a modo de comparacion: %.3f (rad/s)^2)\n', L.Rv);

%% 3) Referencia fuera de linea (R7): pendiente LS del angulo en ventanas de 2m+1 muestras, centrada
m = 4;  ref = nan(N, 1);
for k = m+1:N-m
    j = k-m:k+m;  tj = t(j) - mean(t(j));
    ref(k) = sum(tj .* (z(j) - mean(z(j)))) / sum(tj.^2);
end
refm = nan(N, 1);  refm(2:end) = (ref(1:end-1) + ref(2:end))/2;      % velocidad media del periodo k (punto medio)
ok = ~isnan(refm);  ok(1:m+2) = false;  ok(end-m:end) = false;
cf = false(N, 1);  for i = 1:size(freno, 1), cf(t > freno(i, 1)-1 & t < freno(i, 2)+2) = true; end

%% 4) Estimadores comparados
[xl, ~, ~] = kf_replay(z, u, par_log, Q);       % coherencia: con los parametros usados en linea debe reproducir el registro
fprintf('Coherencia con lo registrado en linea: max|yhat - yhat_linea| = %.2e rad/s\n', max(abs(y0 + xl(:, 2) + b0*((u - u0) + xl(:, 3)) - reg(:, 4))));
[xs, nu, S] = kf_replay(z, u, par, Q);          % filtro con la R corregida
yh = y0 + xs(:, 2) + b0*((u - u0) + xs(:, 3));  dh = xs(:, 3);
% observador de Ackermann (Practica 4) sobre la velocidad medida, sistema aumentado [x; d], polos reales mas rapidos que la planta
B = a*b0 + b1;  Ga = [a B; 0 1];  Ha = [B; 0];  Ca = [1 b0];
polos = [0.55 0.65];
Lack = polyvalm(poly(polos), Ga) * ([Ca; Ca*Ga] \ [0; 1]);
xo = [0; 0];  yo = zeros(N, 1);
for k = 1:N
    ud = u(k) - u0;  yo(k) = Ca*xo + b0*ud;
    xo = Ga*xo + Ha*ud + Lack*((y(k) - y0) - yo(k));
end
yo = yo + y0;
% media movil: se elige M para que su error sin freno iguale al del Kalman (mismo ruido residual) y se compara su retardo
rKF = rms(yh(ok & ~cf) - refm(ok & ~cf));
Ms = 1:20;  rM = zeros(size(Ms));
for i = Ms
    ymi = movmean(y, [i-1 0]);  rM(i) = rms(ymi(ok & ~cf) - refm(ok & ~cf));
end
[~, M] = min(abs(rM - rKF));
ym = movmean(y, [M-1 0]);
est = {'medicion cruda', sprintf('media movil (M=%d)', M), 'observador Ackermann', 'Kalman'};
Y = [y ym yo yh];
fprintf('\nObservador de Ackermann: polos [%.2f %.2f], L = [%.3f %.3f]\n', polos, Lack);
fprintf('Retardo efectivo (muestras): KF %.2f, media movil %.2f, Ackermann %.2f, cruda %.2f\n', retardo(yh, refm, ok), retardo(ym, refm, ok), ...
    retardo(yo, refm, ok), retardo(y, refm, ok));
fprintf('\nComparacion frente a la referencia fuera de linea (rad/s):\n  %-24s %9s %9s %9s %9s\n', 'estimador', 'RMSE', 'max|e|', 'RMSE s/fr', 'RMSE c/fr');
for i = 1:4
    e = Y(:, i) - refm;
    fprintf('  %-24s %9.2f %9.2f %9.2f %9.2f\n', est{i}, rms(e(ok)), max(abs(e(ok))), rms(e(ok & ~cf)), rms(e(ok & cf)));
end

%% 5) Consistencia del Kalman (NIS, innovacion, blancura)
nis = nu.^2 ./ S;  lim = 1 + [-1 1]*1.96*sqrt(2/N);
fprintf('\nInnovacion del angulo: media %.4f rad (desv. %.4f)\n', mean(nu), std(nu));
fprintf('NIS medio = %.2f ; intervalo 95 %% [%.2f, %.2f] -> %s ; %.1f %% de muestras sobre 3.84\n', mean(nis), lim, ...
    ternario(mean(nis) >= lim(1) && mean(nis) <= lim(2), 'DENTRO', 'FUERA'), 100*mean(nis > 3.84));
[r, fuera] = blancura(nu, 25);
fprintf('Blancura: r(1) = %.2f ; %d de 25 retardos fuera de +-%.3f\n', r(1), fuera, 1.96/sqrt(N));

%% 6) Barrido de Q
fprintf('\nBarrido de Q (factores sobre el qx y qd registrados; R fija):\n  fqx   fqd   NIS medio   lags fuera   RMSE [rad/s]\n');
for fx = [0.1 1 10]
    for fd = [0.1 1 10]
        [xb, nub, Sb] = kf_replay(z, u, par, diag([Q(1,1)*fx Q(2,2)*fd]));
        yb = y0 + xb(:, 2) + b0*((u - u0) + xb(:, 3));
        [~, fb] = blancura(nub, 25);
        fprintf('  %4.1f  %4.1f   %8.2f   %9d   %9.2f\n', fx, fd, mean(nub.^2./Sb), fb, rms(yb(ok) - refm(ok)));
    end
end

%% 7) Carga estimada y nivel de los frenos
yss = y0 + L.Kdc*(u - u0);                     % velocidad esperada sin freno segun el modelo
fprintf('\nCarga estimada d (ciclo de trabajo equivalente): reposo %.3f', mean(dh(t > 2 & t < 8)));
nom = {'suave', 'fuerte'};
for i = 1:size(freno, 1)
    w = t > freno(i, 1) & t < freno(i, 2)+2;
    fprintf(' ; freno %s: d minima %.3f, velocidad minima %.0f %% de la esperada (objetivo %d %%)', nom{i}, min(dh(w)), min(100*yh(w)./yss(w)), L.objetivo(i));
end
fprintf('\n');
%% 8) Observabilidad y ganancia estacionaria K_inf (R3, R4)
[Fm, ~, ~, Gam, Hm] = modelo_aug(par);  Qxi = Gam*Q*Gam';
fprintf('\nModelo aumentado [angulo; velocidad; carga d]: rank(obsv(F,H)) = %d de %d\n', rank(obsv(Fm, Hm)), size(Fm, 1));
Rinf = par.Rq + par.sigt2*y0^2;                % R del angulo a la velocidad de operacion y0
Pp = dare(Fm', Hm', Qxi, Rinf);                % covarianza a priori en regimen permanente (ecuacion de Riccati)
Sinf = Hm*Pp*Hm' + Rinf;  Kinf = Pp*Hm'/Sinf;
Ppost = (eye(3) - Kinf*Hm)*Pp;
zk = eig(Fm*(eye(3) - Kinf*Hm));               % polos de la dinamica del error de estimacion
[~, ~, ~, Ks] = kf_replay(z, u, par, Q);  rep = t > 2 & t < 8;
fprintf('R(y0) = %.5f rad^2 ; S_inf = %.5f rad^2 (desv. de la innovacion %.4f rad)\n', Rinf, Sinf, sqrt(Sinf));
fprintf('K_inf = [%.4f  %.4f  %.4f]^T   (angulo, velocidad, carga)\n', Kinf);
fprintf('K medio en reposo (2-8 s) del filtro en linea = [%.4f  %.4f  %.4f]^T\n', mean(Ks(rep, :), 1));
fprintf('Polos del error de estimacion F(I-K_inf H): %s ; modulos %s ; constantes de tiempo %s s\n', ...
    mat2str(round(zk.', 4)), mat2str(round(abs(zk).', 4)), mat2str(round(-Ts./log(abs(zk)).', 3)));
fprintf('Desviaciones tipicas en regimen permanente (posteriori): angulo %.4f rad, velocidad %.3f rad/s, carga %.4f (ciclo de trabajo)\n', sqrt(diag(Ppost)));
fprintf('Una sorpresa de un pulso (%.4f rad) cambia la velocidad estimada %.3f rad/s y la carga estimada %.4f\n', kppr, Kinf(2)*kppr, Kinf(3)*kppr);
figure;
tt = {'K(1): angulo', 'K(2): velocidad', 'K(3): carga d'};
for i = 1:3
    subplot(3, 1, i);  plot(t, Ks(:, i), 'LineWidth', 1);  hold on;  yline(Kinf(i), '--r');  grid on;  ylabel(tt{i});
    if i == 1, title('Ganancia de Kalman en linea y K_{inf} (linea roja, a la velocidad de operacion)'); end
end
xlabel('t [s]');
if ~exist('figs_kalman', 'dir'), mkdir('figs_kalman'); end
exportgraphics(gcf, fullfile('figs_kalman', 'fig_kinf.png'), 'Resolution', 150);
fig_est = figure;
plot(t, y, '.', 'Color', [0.7 0.7 0.7]);  hold on;  plot(t, refm, 'k', t, ym, t, yo, t, yh, 'LineWidth', 1.2);  grid on;
xlabel('t [s]');  ylabel('velocidad [rad/s]');  title('Estimadores frente a la referencia fuera de linea');
legend('cruda', 'referencia', est{2}, est{3}, est{4});
fig_carga = figure;
subplot(2, 1, 1);  stairs(t, u, 'LineWidth', 1.2);  grid on;  ylabel('u');  title('Entrada y carga estimada');
subplot(2, 1, 2);  plot(t, dh, 'LineWidth', 1.2);  grid on;  ylabel('d estimada');  xlabel('t [s]');
for i = 1:size(freno, 1), xregion(freno(i, 1), freno(i, 2), 'FaceColor', 'r', 'FaceAlpha', 0.12); end
fig_cons = figure;
subplot(2, 1, 1);  plot(t, nis);  hold on;  yline(3.84, '--r');  yline(1, 'k');  grid on;  ylabel('NIS');  title('Consistencia');
subplot(2, 1, 2);  stem(1:25, r);  hold on;  yline([-1 1]*1.96/sqrt(N), '--r');  grid on;  ylabel('autocorrelacion de la innovacion');  xlabel('retardo');

%% Figuras del informe (se guardan en figs_kalman/)
exportgraphics(fig_est, fullfile('figs_kalman', 'fig_estimadores.png'), 'Resolution', 200);
exportgraphics(fig_carga, fullfile('figs_kalman', 'fig_carga.png'), 'Resolution', 200);
exportgraphics(fig_cons, fullfile('figs_kalman', 'fig_consistencia.png'), 'Resolution', 200);

function [F, G1, G2, Gam, H] = modelo_aug(par)
    % Matrices del modelo aumentado xi = [angulo; x; d] (mismas que usa pf_kalman_en_linea).
    Ts = par.Ts;  a = par.a;  b0 = par.b0;  b1 = par.b1;  B = a*b0 + b1;
    F = [1 Ts*a Ts*(B+b0); 0 a B; 0 0 1];  G1 = [Ts*B; B; 0];  G2 = [Ts*b0; 0; 0];  Gam = [Ts Ts*b0; 1 0; 0 1];  H = [1 0 0];
end

function [xs, nu, S, Ks] = kf_replay(z, u, par, Q)
    % Mismo filtro que pf_kalman_en_linea (medicion del angulo acumulado), aplicado a los datos registrados.
    Ts = par.Ts;  b0 = par.b0;  y0 = par.y0;
    [F, G1, G2, Gam, H] = modelo_aug(par);
    Qxi = Gam*Q*Gam';
    N = numel(z);  xs = zeros(N, 3);  nu = zeros(N, 1);  S = nu;  Ks = zeros(N, 3);
    xh = [0; 0; 0];  P = diag([par.Rth, par.Rv, 0.01]);  ud_prev = 0;
    for k = 1:N
        ud = u(k) - par.u0;
        xp = F*xh + G1*ud_prev + G2*ud + [Ts*y0; 0; 0];  Pp = F*P*F' + Qxi;
        vk = y0 + xp(2) + b0*(ud + xp(3));  Rk = par.Rq + par.sigt2*vk^2;
        nu(k) = z(k) - xp(1);  S(k) = Pp(1, 1) + Rk;  K = Pp(:, 1)/S(k);
        xh = xp + K*nu(k);
        P = (eye(3) - K*H)*Pp*(eye(3) - K*H)' + K*Rk*K';
        xs(k, :) = xh';  ud_prev = ud;  Ks(k, :) = K';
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
