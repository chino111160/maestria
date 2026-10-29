%% Intercambiador de calor: tres piezas del control explicadas con experimentos
%   A) el OBSERVADOR    B) el INTEGRADOR    C) el REPARTO entre las dos valvulas
% Mismo diseno que intercambiador_simulink.m, pero simulado en codigo (exacto con expm, Ts = 1 s). Solo MATLAB base.

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));  cd(carpeta);  if ~exist('figs','dir'), mkdir('figs'); end

%% Modelo y diseno (igual que en la actividad)
a1 = 0.004299;  a0 = 2e-5;  bs = 2e-5;  bw = 13e-5;
P0.A = [0 1; -a0 -a1];  P0.B = [0 0; bs bw];  P0.C = [1 0];  P0.bs = bs;  P0.bw = bw;
c = real(poly([-0.008+0.006i, -0.008-0.006i, -0.012]));
P0.Kx = [c(3) - a0, c(2) - a1];  P0.ki = c(4);
P0.Nff = a0 + P0.Kx(1);                                   % ganancia de referencia para el caso SIN integrador
P0.L = observador([-0.03+0.02i, -0.03-0.02i], a0, a1);
P0.lambda = 0.5;  P0.lim = 50;  P0.integ = true;  P0.g = 1;  P0.sigma = 0;
P0.Ts = 1;  P0.T = 5000;  P0.xh0 = [0; 0];  P0.seed = 1;
P0.r = @(t) 10*(t >= 100);  P0.d = @(t) 0;

%% A) EL OBSERVADOR: estimar lo que no se mide (la velocidad de cambio de la temperatura)
% El observador arranca MAL a proposito: cree que la temperatura es 3 C y que sube 0.01 C/s.
velocidades = {'lento', [-0.01+0.01i, -0.01-0.01i]; 'el del diseno', [-0.03+0.02i, -0.03-0.02i]; 'rapido', [-0.12+0.08i, -0.12-0.08i]};
fprintf('A) OBSERVADOR (arranca con temperatura estimada = 3 C y velocidad = 0.01 C/s; en realidad 0 y 0)\n');
fprintf('   %-14s %-26s %-26s\n', 'observador', 'tiempo para acercarse (error < 5 %)', 'error de x2 con ruido (desv. est.)');
figure('Position', [100 100 1000 700]);
col = {'b', 'r', [0.1 0.6 0.1]};
for i = 1:3
    Pa = P0;  Pa.L = observador(velocidades{i,2}, a0, a1);  Pa.xh0 = [3; 0.01];
    Ra = sim_lazo(Pa);
    e0 = norm([3 0.01]);  err = vecnorm((Ra.xh - Ra.x).').';  err_n = err ./ [err(1)];
    t_conv = Ra.t(find(err_n > 0.05, 1, 'last') + 1);
    Pb = Pa;  Pb.sigma = 0.05;  Pb.xh0 = [0; 0];  Rb = sim_lazo(Pb);
    sel = Rb.t > 500;  ruido_x2 = std(Rb.xh(sel,2) - Rb.x(sel,2));
    fprintf('   %-14s %-36.0f %.5f C/s\n', velocidades{i,1}, t_conv, ruido_x2);
    subplot(2,2,1); hold on; plot(Ra.t, Ra.xh(:,1), 'Color', col{i}, 'LineWidth', 1.4);
    subplot(2,2,2); hold on; plot(Ra.t, Ra.xh(:,2), 'Color', col{i}, 'LineWidth', 1.4);
    subplot(2,2,3); hold on; plot(Rb.t, Rb.xh(:,2), 'Color', col{i}, 'LineWidth', 0.9);
    if i == 2, Rtrue = Ra; Rtrue_n = Rb; end
end
subplot(2,2,1); plot(Rtrue.t, Rtrue.x(:,1), 'k--', 'LineWidth', 1.6); grid on; xlim([0 800]); ylabel('C'); title('Temperatura: estimada (colores) y real (negro)');
legend('lento', 'del diseno', 'rapido', 'real'); xlabel('t [s]');
subplot(2,2,2); plot(Rtrue.t, Rtrue.x(:,2), 'k--', 'LineWidth', 1.6); grid on; xlim([0 800]); ylabel('C/s'); title('Velocidad de cambio: estimada y real');
xlabel('t [s]');
subplot(2,2,3); plot(Rtrue_n.t, Rtrue_n.x(:,2), 'k--', 'LineWidth', 1.4); grid on; xlim([0 2500]); ylabel('C/s');
title('Con ruido en el termometro (0.05 C): velocidad estimada'); xlabel('t [s]');
subplot(2,2,4); plot(Rtrue_n.t, Rtrue_n.y_meas, 'Color', [0.7 0.7 0.7]); hold on; plot(Rtrue_n.t, Rtrue_n.y, 'k', 'LineWidth', 1.4); grid on; xlim([0 2500]);
legend('lo que lee el termometro (con ruido)', 'temperatura real'); title('El termometro es ruidoso; la temperatura real no'); xlabel('t [s]'); ylabel('C');
exportgraphics(gcf, fullfile('figs', 'concepto_observador.png'), 'Resolution', 130);
fprintf('\n');

%% B) EL INTEGRADOR: ¿que pasa si el modelo no es perfecto o aparece una perdida de calor?
% A los 2000 s aparece una perdida de calor no medida (equivale a perder 10 %% de apertura de vapor) y la ganancia
% real de las valvulas es solo el 80 %% de la que cree el modelo.
Pi = P0;  Pi.T = 4500;  Pi.g = 0.8;  Pi.d = @(t) -2e-4*(t >= 2000);
Pi.integ = true;   Rcon = sim_lazo(Pi);
Pi.integ = false;  Rsin = sim_lazo(Pi);
i_f = Rcon.t > 4300;
fprintf('B) INTEGRADOR (referencia 10 C; valvulas al 80 %% de lo esperado; perdida de calor desde t = 2000 s)\n');
fprintf('   temperatura final CON integrador = %.3f C   SIN integrador = %.3f C  (error %.2f C)\n', mean(Rcon.y(i_f)), mean(Rsin.y(i_f)), 10 - mean(Rsin.y(i_f)));
ant = Rcon.t > 1900 & Rcon.t < 2000;
fprintf('   antes de la perdida (t ~ 1950 s):  CON = %.3f C   SIN = %.3f C\n', mean(Rcon.y(ant)), mean(Rsin.y(ant)));
fprintf('   esfuerzo en regimen (en %% de vapor equivalente): CON = %.2f %%, SIN = %.2f %%  (el integrador "descubrio" cuanto empuje extra hacia falta)\n\n', ...
        mean(Rcon.ueq(i_f))/bs, mean(Rsin.ueq(i_f))/bs);
figure('Position', [100 100 950 720]);
subplot(3,1,1); plot(Rcon.t, Rcon.r, 'k--', Rcon.t, Rcon.y, 'b', Rsin.t, Rsin.y, 'r', 'LineWidth', 1.5); grid on; ylabel('temperatura [C]');
legend('referencia', 'CON integrador', 'SIN integrador', 'Location', 'southeast'); title('Referencia de 10 C, con una perdida de calor desde t = 2000 s');
subplot(3,1,2); plot(Rcon.t, Rcon.r - Rcon.y, 'b', Rsin.t, Rsin.r - Rsin.y, 'r', 'LineWidth', 1.5); grid on; ylabel('error [C]'); title('Error = referencia - temperatura');
subplot(3,1,3); plot(Rcon.t, Rcon.ueq/bs, 'b', Rsin.t, Rsin.ueq/bs, 'r', 'LineWidth', 1.5); grid on; xlabel('t [s]'); ylabel('esfuerzo [% de vapor]'); title('Empuje total que pide el controlador');
exportgraphics(gcf, fullfile('figs', 'concepto_integrador.png'), 'Resolution', 130);

%% C) EL REPARTO: lambda = fraccion del esfuerzo que aporta la valvula de agua
fprintf('C) REPARTO (referencia 10 C). Aperturas en regimen:\n');
fprintf('   %-24s %-12s %-12s\n', 'reparto', 'vapor [%]', 'agua [%]');
lams = [0 0.5 1];  etiq = {'solo vapor (lambda=0)', 'mitad y mitad (0.5)', 'solo agua (lambda=1)'};
figure('Position', [100 100 1000 700]);
for i = 1:3
    Pr = P0;  Pr.lambda = lams(i);  Pr.T = 3000;  Rr = sim_lazo(Pr);
    s = Rr.t > 2800;
    fprintf('   %-24s %-12.2f %-12.2f  (temperatura final %.3f C)\n', etiq{i}, mean(Rr.us(s)), mean(Rr.uw(s)), mean(Rr.y(s)));
    subplot(2,2,1); hold on; plot(Rr.t, Rr.y, 'Color', col{i}, 'LineWidth', 1.4);
    subplot(2,2,2); hold on; plot(Rr.t, Rr.us, 'Color', col{i}, 'LineWidth', 1.4);
    subplot(2,2,3); hold on; plot(Rr.t, Rr.uw, 'Color', col{i}, 'LineWidth', 1.4);
end
subplot(2,2,1); grid on; ylabel('C'); title('Temperatura: igual con cualquier reparto'); legend('solo vapor', 'mitad y mitad', 'solo agua', 'Location', 'southeast'); xlabel('t [s]');
subplot(2,2,2); grid on; title('Apertura de la valvula de VAPOR [%]'); xlabel('t [s]');
subplot(2,2,3); grid on; title('Apertura de la valvula de AGUA [%]'); xlabel('t [s]');
% con valvulas de recorrido limitado (+-3 %)
fprintf('\n   Con las valvulas limitadas a +-3 %% (recorrido corto):\n');
subplot(2,2,4); hold on;
for i = 1:3
    Pr = P0;  Pr.lambda = lams(i);  Pr.T = 6000;  Pr.lim = 3;  Rl = sim_lazo(Pr);
    s = Rl.t > 5800;
    fprintf('   %-24s temperatura final %.3f C  (vapor %.2f %%, agua %.2f %%)\n', etiq{i}, mean(Rl.y(s)), mean(Rl.us(s)), mean(Rl.uw(s)));
    plot(Rl.t, Rl.y, 'Color', col{i}, 'LineWidth', 1.4);
end
yline(10, 'k--'); grid on; title('Con valvulas limitadas a +-3 %'); xlabel('t [s]'); ylabel('C');
exportgraphics(gcf, fullfile('figs', 'concepto_reparto.png'), 'Resolution', 130);

%% ---------------------- funciones locales ------------------------------
function L = observador(polos, a0, a1)
co = real(poly(polos));  l1 = co(2) - a1;  l2 = co(3) - a0 - a1*l1;  L = [l1; l2];
end

function R = sim_lazo(P)
rng(P.seed);
A = P.A;  B = P.B;  C = P.C;  Ts = P.Ts;  N = round(P.T/Ts) + 1;
Bd_in = [P.g*B, [0; 1]];                                          % entradas reales: [vapor, agua, perturbacion]
Ad = expm(A*Ts);  Bd = A \ (Ad - eye(2)) * Bd_in;
Ao = A - P.L*C;  Ado = expm(Ao*Ts);  Bdo = Ao \ (Ado - eye(2)) * [[0; 1], P.L];
x = [0; 0];  xh = P.xh0(:);  xi = 0;
R.t = (0:N-1)' * Ts;  R.x = zeros(N,2);  R.xh = zeros(N,2);  R.y = zeros(N,1);  R.y_meas = zeros(N,1);
R.us = zeros(N,1);  R.uw = zeros(N,1);  R.ueq = zeros(N,1);  R.r = zeros(N,1);
for k = 1:N
    t = R.t(k);  r = P.r(t);  d = P.d(t);
    y = C*x;  ym = y + P.sigma*randn;
    if P.integ, ueq = P.ki*xi - P.Kx*xh; else, ueq = -P.Kx*xh + P.Nff*r; end
    us = max(min((1 - P.lambda)*ueq/P.bs, P.lim), -P.lim);
    uw = max(min(P.lambda*ueq/P.bw, P.lim), -P.lim);
    uap = P.bs*us + P.bw*uw;                                      % esfuerzo realmente aplicado
    R.x(k,:) = x';  R.xh(k,:) = xh';  R.y(k) = y;  R.y_meas(k) = ym;  R.us(k) = us;  R.uw(k) = uw;  R.ueq(k) = uap;  R.r(k) = r;
    x  = Ad*x + Bd*[us; uw; d];
    xh = Ado*xh + Bdo*[uap; ym];
    xi = xi + Ts*(r - ym);
end
end
