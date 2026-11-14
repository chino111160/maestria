% PRACTICA 4 APE - Parte A: del modelo entrada-salida al espacio de estados y observador de Ackermann
% Corre SIN el equipo: usa los datos de la Practica 3 (../practica3_ape). Genera figs/p4_figA_observador.png
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');
if ~exist(figs, 'dir'), mkdir(figs); end
M = p4_modelo_motor();   G = M.G;  H = M.H;  C = M.C;  D = M.D;  n = size(G,1);  Ts = M.Ts;

%% 1. Modelo en espacio de estados y propiedades estructurales
fprintf('Punto de trabajo: u0 = %.3f V, w0 = %.1f rad/s (alineacion: %d muestras = %.1f ms)\n', M.u0, M.w0, M.delta, 1000*M.delta/20000);
fprintf('ssest orden 2 con D libre: FIT de validacion (PRBS independiente) = %.2f %%\n', M.fitValid);
fprintf('Funcion de transferencia: (%.3f z^2 %+.3f z %+.3f)/(z^2 %+.4f z %+.4f)\n', M.b, M.a);
disp(G), disp(H), disp(C), disp(D)
fprintf('Polos de G: %s  (tau = %s s)\n', mat2str(M.polos.', 4), mat2str(-Ts./log(M.polos.'), 3));
fprintf('Ganancia DC del modelo = %.2f rad/s por V (estatica del motor: 138.5)\n', M.C*((eye(n)-G)\H) + D);
Mc = ctrb(G, H);  No = obsv(G, C);
fprintf('rank(ctrb) = %d / %d   rank(obsv) = %d / %d\n', rank(Mc), n, rank(No), n);
fprintf('valores singulares  ctrb: %s   obsv: %s\n', mat2str(svd(Mc).', 3), mat2str(svd(No).', 3));
% con el modelo original de ssest (otras coordenadas) el resultado es el mismo
[G2, H2, C2] = ssdata(M.sysID);
fprintf('Con las coordenadas de ssest: rank(ctrb) = %d, rank(obsv) = %d\n', rank(ctrb(G2,H2)), rank(obsv(G2,C2)));

%% 2. Observador de orden completo (Ackermann)
polos_obs = [0.5 0.5];
Ke = acker(G', C', polos_obs)';
fprintf('\nKe (Ackermann, polos %s) = [%.4f; %.4f] ; eig(G - Ke*C) = %s\n', mat2str(polos_obs), Ke, mat2str(eig(G - Ke*C).', 4));

% observador sobre la PRBS de validacion (xe empieza en cero)
u = M.uv;  y = M.wv;  Nk = numel(u);
xe = zeros(n,1);  yh = zeros(Nk, 1);  yfree = zeros(Nk,1);  xf = zeros(n,1);
for k = 1:Nk
    yh(k) = C*xe + D*u(k);
    yfree(k) = C*xf + D*u(k);                           % modelo solo (lazo abierto, sin corregir)
    xe = G*xe + H*u(k) + Ke*(y(k) - yh(k));
    xf = G*xf + H*u(k);
end
fprintf('Sobre la PRBS de validacion: desv. de la medicion cruda = %.2f ; error medicion - observador = %.2f ; medicion - modelo solo = %.2f rad/s\n', ...
    std(y), std(y - yh), std(y - yfree));

%% 3. P2: polos del observador rapidos, intermedios y lentos (simulacion con verdad conocida)
rng(7);  sigma = 2.5;                                 % ruido de medicion [rad/s] (cuantizacion de 1 pulso/ventana: 8.73/sqrt(12))
N = 400;  uu = [zeros(100,1); ones(N-100,1)];         % escalon de 1 V a los 2 s
xt = zeros(n,N);  yt = zeros(N,1);  x = [0; 0];
for k = 1:N, xt(:,k) = x;  yt(k) = C*x + D*uu(k);  x = G*x + H*uu(k); end
ym = yt + sigma*randn(N,1);
casos = {[0.05 0.05], [0.5 0.5], [0.8 0.8], [0.86 0.86]};  nombres = {'0.05 (muy rapidos)', '0.5 (manual)', '0.8', '0.86 (cerca de la planta)'};
x0 = [40; -30];                                       % error inicial de estado conocido
fprintf('\nP2: polos del observador, error inicial x0 = [40; -30] rad/s, ruido sigma = %.1f rad/s\n', sigma);
fprintf('  polos                        Ke              muestras hasta error<5%%      desv. error x1 (regimen)   amplificacion\n');
est = cell(1, numel(casos));
for c = 1:numel(casos)
    K = acker(G', C', casos{c})';
    xe = x0;  e1 = zeros(N,1);  yest = zeros(N,1);
    for k = 1:N
        yest(k) = C*xe + D*uu(k);  e1(k) = xt(1,k) - xe(1);
        xe = G*xe + H*uu(k) + K*(ym(k) - yest(k));
    end
    kc = find(abs(e1) < 0.05*abs(e1(1)), 1);
    reg = std(e1(200:end));
    est{c} = yest;
    fprintf('  %-26s [%7.3f %7.3f]   %3d (%.2f s)      %6.3f rad/s      %.2f\n', nombres{c}, K, kc, kc*Ts, reg, reg/sigma);
end

%% 4. P3: que pasa con un par (G,C) NO observable
Gn = diag([0.9 0.8]);  Cn = [1 0];                    % el segundo estado no se ve en la salida
fprintf('\nP3: par no observable G = diag(0.9,0.8), C = [1 0]: rank(obsv) = %d de 2\n', rank(obsv(Gn, Cn)));
try
    Kn = acker(Gn', Cn', [0.5 0.5])';
    fprintf('  acker NO dio error; Ke = %s ; eig(G - Ke*C) = %s\n', mat2str(Kn.', 4), mat2str(eig(Gn - Kn*Cn).', 4));
catch ME
    fprintf('  acker devolvio un error: %s\n', strrep(ME.message, newline, ' '));
end

%% Figuras
t = (0:Nk-1)'*Ts;
figure('Position', [100 100 900 600]);
subplot(2,1,1); plot(t, y + M.w0, '.', 'Color', [0.6 0.6 0.6]); hold on;
plot(t, yh + M.w0, 'r', 'LineWidth', 1.3); plot(t, yfree + M.w0, 'b--', 'LineWidth', 1);
grid on; xlim([0 8]); ylabel('w (rad/s)'); legend('medicion cruda', 'observador (Ackermann)', 'modelo solo (sin correccion)', 'Location', 'best');
title('Observador de Ackermann sobre la PRBS de validacion (Practica 3)');
subplot(2,1,2); tt = (0:N-1)'*Ts; plot(tt, ym, '.', 'Color', [0.6 0.6 0.6]); hold on; plot(tt, yt, 'k', 'LineWidth', 1.5);
col = {'r', [0 0.6 0], 'b', [0.8 0.5 0]};
for c = [1 2 4], plot(tt, est{c}, 'Color', col{c}, 'LineWidth', 1.1); end
grid on; xlim([0 3]); xlabel('t (s)'); ylabel('w (rad/s)');
legend('medicion con ruido', 'verdad (simulada)', 'polos 0.05', 'polos 0.5', 'polos 0.86', 'Location', 'southeast');
title('P2: polos del observador y ruido (simulacion con verdad conocida)');
exportgraphics(gcf, fullfile(figs, 'p4_figA_observador.png'), 'Resolution', 150);
