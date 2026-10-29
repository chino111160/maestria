%% Leccion 6 (RLC) - Falla de resistencia, residuo y deteccion (hoja 4 de tus apuntes)
%   dx/dt = A x + B u + Psi f(t)        Psi f(t) = [0; -(dR/L) x2]   (la falla multiplica a la corriente)
% Deteccion basada en modelo:  residuo  r(k) = y_medida(k) - y_modelo_sano(k)  (el modelo recibe la MISMA u que la planta).
% Se estudia: (1) por que una falla en R es invisible sin corriente, (2) ruido y umbrales, (3) falsas alarmas,
% (4) cuanta falla se detecta, (5) estimar R con minimos cuadrados (puente con el resto de M7).
% Solo MATLAB base.

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

R = 20;  L = 0.1;  Cap = 220e-6;
A = [0 1/Cap; -1/L -R/L];  B = [0; 1/L];  C = [1 0];
T = 1e-4;  ts = 0.3;  N = round(ts/T);  t = (0:N)*T;
u = 10*(t(1:N) < 0.15);                                 % escalon de 10 V hasta 0.15 s, luego 0 V
[G, H] = zoh(A, B, T);
sigma = 0.05;                                            % ruido de medicion de vc: 0.05 V (desviacion estandar)
W = 20;  thA = 3*sigma;  thB = 4*sigma/sqrt(W);          % detector A: |r| > 3 sigma;  detector B: media movil de 20 muestras > 4 sigma/sqrt(20)

%% 1) Dos escenarios de falla (sin ruido): en reposo y en pleno transitorio
esc = {'S1: dR = +15 ohm en t = 0.10 s (circuito en reposo)', 15, 0.10;
       'S2: dR = -15 ohm en t = 0.01 s (en pleno transitorio)', -15, 0.01};
fprintf('--- 1) Dos escenarios (sin ruido, umbral 0.05 V) ---\n');
RES = cell(1,2);  YF = cell(1,2);
for q = 1:2
    [~, yf, ym, ~] = simular(G, H, A, B, C, T, u, esc{q,2}, esc{q,3}, 0, 1);
    r = yf - ym;  RES{q} = r;  YF{q} = yf;
    kf = round(esc{q,3}/T);
    kd = find(abs(r) > 0.05 & (1:N+1) > kf, 1);
    fprintf('%s\n   residuo maximo antes de t = 0.15 s: %.2e V; deteccion en t = %.4f s (%.4f s despues)\n', esc{q,1}, max(abs(r(kf+1:1500))), t(kd), t(kd)-esc{q,3});
end
fprintf('   En S1 la falla no se ve hasta que la entrada vuelve a mover el circuito (0.15 s): con i = 0 no hay corriente por R.\n\n');

%% 2) Con ruido de medicion: umbrales y falsas alarmas (Monte Carlo, circuito SANO)
rng(5);  Nmc = 300;
alarmA = 0;  alarmB = 0;
for m = 1:Nmc
    [~, ~, ~, r] = simular(G, H, A, B, C, T, u, 0, 1, sigma, m);             % sin falla (dR = 0)
    alarmA = alarmA + any(abs(r) > thA);
    ma = filter(ones(1,W)/W, 1, r);  alarmB = alarmB + any(abs(ma(W:end)) > thB);
end
fprintf('--- 2) Falsas alarmas con ruido sigma = %.2f V (%d simulaciones de %.1f s, SIN falla) ---\n', sigma, Nmc, ts);
fprintf('detector A (|r| > 3 sigma = %.2f V, por muestra):               %.0f %% de las simulaciones dan al menos una falsa alarma\n', thA, 100*alarmA/Nmc);
fprintf('detector B (media movil de %d muestras > %.4f V):                %.0f %%\n\n', W, thB, 100*alarmB/Nmc);

%% 3) Deteccion con ruido: retardo y probabilidad en S2 y S1
fprintf('--- 3) Deteccion con ruido (detector B, %d simulaciones) ---\n', Nmc);
for q = 1:2
    kf = round(esc{q,3}/T);  dets = nan(1,Nmc);
    for m = 1:Nmc
        [~, ~, ~, r] = simular(G, H, A, B, C, T, u, esc{q,2}, esc{q,3}, sigma, m);
        ma = filter(ones(1,W)/W, 1, r);  k = find(abs(ma) > thB & (1:N+1) > kf, 1);
        if ~isempty(k), dets(m) = t(k) - esc{q,3}; end
    end
    fprintf('%s\n   detectada en %.0f %% de las simulaciones; retardo mediano = %.4f s\n', esc{q,1}, 100*mean(~isnan(dets)), median(dets, 'omitnan'));
end
fprintf('\n');

%% 4) Cuanta falla se detecta (falla en t = 0.01 s, detector B, ruido)
dRs = [-15 -5 -2 -1 -0.5 -0.2 0.2 0.5 1 2 5 15];  Pd = zeros(size(dRs));  Td = nan(size(dRs));
for q = 1:numel(dRs)
    kf = round(0.01/T);  dets = nan(1,100);
    for m = 1:100
        [~, ~, ~, r] = simular(G, H, A, B, C, T, u, dRs(q), 0.01, sigma, 1000+m);
        ma = filter(ones(1,W)/W, 1, r);  k = find(abs(ma) > thB & (1:N+1) > kf, 1);
        if ~isempty(k), dets(m) = t(k) - 0.01; end
    end
    Pd(q) = mean(~isnan(dets));  Td(q) = median(dets, 'omitnan');
end
fprintf('--- 4) Sensibilidad (falla en t = 0.01 s) ---\n%-8s %-22s %-14s\n', 'dR [ohm]', 'prob. de deteccion [%]', 'retardo [ms]');
for q = 1:numel(dRs), fprintf('%-8g %-22.0f %-14.1f\n', dRs(q), 100*Pd(q), 1e3*Td(q)); end
fprintf('\n');

%% 5) Estimar R por minimos cuadrados:  L di/dt = u - vc - R i   ->   R = sum(i (u - vc - L di/dt)) / sum(i^2)
[~, ~, ~, ~, xf_] = simular(G, H, A, B, C, T, u, 15, 0.10, 0, 1);              % S1 sin ruido; xf_ = [vc; i] de la planta con falla
mdif = 10;                                                                       % la derivada se calcula sobre 1 ms (10 muestras)
fprintf('--- 5) Estimacion de R por minimos cuadrados (S1: R real 20 -> 35 ohm en t = 0.10 s) ---\n');
rng(11);
for ruido = [0 1]
    vcm = xf_(1,:);  im = xf_(2,:);
    if ruido, vcm = vcm + sigma*randn(size(vcm));  im = im + 1e-3*randn(size(im)); end
    Nd = numel(im) - mdif;
    didt = (im(1+mdif:end) - im(1:Nd)) / (mdif*T);                 % derivada de i sobre 1 ms (se centra en la mitad del intervalo)
    ii   = (im(1:Nd) + im(1+mdif:end)) / 2;                        % i en el punto medio
    vmid = (vcm(1:Nd) + vcm(1+mdif:end)) / 2;                      % vc en el punto medio
    umid = u(min((1:Nd) + mdif/2, N));                             % u en el punto medio
    z = umid - vmid - L*didt;
    for ventana = {[0.002 0.06], [0.16 0.29]}
        k1 = round(ventana{1}(1)/T) + 1;  k2 = round(ventana{1}(2)/T);
        Rest = sum(ii(k1:k2).*z(k1:k2)) / sum(ii(k1:k2).^2);
        fprintf('   %s, ventana %.3f-%.2f s: R estimada = %.2f ohm\n', ternario(ruido, 'con ruido (0.05 V en vc, 1 mA en i)', 'sin ruido'), ventana{1}(1), ventana{1}(2), Rest);
    end
end

%% Figura
[~, yfS2, ymS2, rS2] = simular(G, H, A, B, C, T, u, -15, 0.01, sigma, 3);       % una corrida con ruido para dibujar
ma = filter(ones(1,W)/W, 1, rS2);
figure('Position', [20 20 1300 800]);
subplot(2,3,1); hold on; grid on
plot(t, ymS2, 'b', 'LineWidth', 2); plot(t, yfS2, 'r.', 'MarkerSize', 3); xline(0.01, ':k');
legend('modelo sano', 'planta con falla (medida con ruido)', 'Location', 'east'); xlabel('t (s)'); ylabel('v_c (V)'); title('S2: dR = -15 ohm en t = 0.01 s')

subplot(2,3,2); hold on; grid on
plot(t, RES{1}, 'm', 'LineWidth', 2); plot(t, RES{2}, 'Color', [0 0.6 0.3], 'LineWidth', 2); xline(0.10, ':m'); xline(0.01, ':', 'Color', [0 0.6 0.3]); xline(0.15, ':k');
legend('S1 (en reposo, +15)', 'S2 (transitorio, -15)'); xlabel('t (s)'); ylabel('residuo (V)'); title('Residuo sin ruido')

subplot(2,3,3); hold on; grid on
plot(t, rS2, '.', 'Color', [0.7 0.7 0.7], 'MarkerSize', 3); plot(t, ma, 'm', 'LineWidth', 1.8);
yline(thA, 'k--'); yline(-thA, 'k--'); yline(thB, 'b--'); yline(-thB, 'b--'); xline(0.01, ':k'); ylim([-1.2 1.2]);
legend('residuo con ruido', sprintf('media movil %d', W), 'umbral A (3\sigma)', '', 'umbral B', 'Location', 'northeast'); xlabel('t (s)'); ylabel('V'); title('Residuo con ruido y filtrado')

subplot(2,3,4); bar(categorical({'A: por muestra', 'B: media movil'}), [100*alarmA/Nmc, 100*alarmB/Nmc]); grid on
ylabel('% de simulaciones con falsa alarma'); title('Falsas alarmas (SIN falla)')

subplot(2,3,5); yyaxis left; bar(1:numel(dRs), 100*Pd); ylabel('% detectado'); ylim([0 105]);
yyaxis right; plot(1:numel(dRs), 1e3*Td, 'o-', 'LineWidth', 1.8); ylabel('retardo mediano (ms)');
set(gca, 'XTick', 1:numel(dRs), 'XTickLabel', arrayfun(@num2str, dRs, 'UniformOutput', false)); xlabel('dR (ohm)'); grid on; title('Sensibilidad segun dR (falla en 0.01 s)')

subplot(2,3,6); hold on; grid on
plot(t, xf_(2,:), 'r', 'LineWidth', 1.8); xline(0.10, ':m'); xline(0.15, ':k');
xlabel('t (s)'); ylabel('i (A)'); title('S1: i = 0 entre 0.10 y 0.15 s')
print(gcf, fullfile(carpeta,'figs','RLC_L6_falla_y_residuo.png'), '-dpng', '-r110');

%% ---------------- funciones locales ----------------
function [G, H] = zoh(A, B, T)
n = size(A,1);  M = expm([A B; zeros(1,n+1)]*T);  G = M(1:n,1:n);  H = M(1:n,n+1);
end

function [ym, yf, ym2, r, xf] = simular(G, H, A, B, C, T, u, dR, tfal, sigma, semilla)
% planta (con falla dR desde tfal) y modelo sano, ambos con la misma u. Devuelve la salida medida con ruido y el residuo.
N = numel(u);  kf = round(tfal/T);
[Gf, Hf] = zoh(A + [0 0; 0 dR*A(2,1)], B, T);                % -dR/L = dR*A(2,1)  (A(2,1) = -1/L)
xf = zeros(2, N+1);  xm = zeros(2, N+1);
for k = 1:N
    if k <= kf, xf(:,k+1) = G*xf(:,k) + H*u(k); else, xf(:,k+1) = Gf*xf(:,k) + Hf*u(k); end
    xm(:,k+1) = G*xm(:,k) + H*u(k);
end
rng(semilla);
yf = C*xf + sigma*randn(1, N+1);                         % salida medida (con ruido)
ym = C*xm;  ym2 = ym;
r = yf - ym;
end

function s = ternario(c, a, b)
if c, s = a; else, s = b; end
end
