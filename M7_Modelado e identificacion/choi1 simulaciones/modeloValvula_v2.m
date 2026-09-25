clc; clear;
A = load('valveProp.txt');
vc = A(:,1);                    % Voltaje de control
fs = A(:,3);                    % Flujo se salida
pos = A(:,4);                   % Posición del servomecanismo

T = 1;                          % Tiempo de muestreo
N = length(vc);                 % # muestras 
t = 0 : T : (N-1)*T;            % Vector de tiempo

% Segmentación de porción para identificación
tseg = [110  170];
ind = find(t > tseg(1) & t < tseg(2));
tind = t(ind);
fsind = fs(ind);

% Indentificación Analítico
L0 = mean(fsind(1:10));          % Avg value of the system init-state
L100 = mean(fsind(end-10:end));  % Avg value of the system steady-state

U0 = vc(1);
U100 = vc(ind(end));
it0 = find(vc > U0, 1);
t0 = tind(it0);

K = (L100 - L0) / (U100 - U0);
i63 = find(fsind > (L100 - L0) * .63 + L0, 1);
i28 = find(fsind > (L100 - L0) * .28 + L0, 1);

syms th tau
res = solve(th + tau == tind(i63) - t0, th + tau/3 == tind(i28) - t0);

%Gp = tf(K, [eval(res.tau) 1], 'InputDelay', eval(res.th))
Gp = tf(K, [eval(res.tau) 1], 'InputDelay', 5)
fs_est = lsim(Gp, vc, t) + L0*.75;

subplot(2,2,1)
plot(t, vc, 'LineWidth', 2); grid on;
xlabel('Tiempo (s)'); ylabel('Voltaje (V)')

subplot(2,2,2)
plot(t, fs, t, fs_est, 'LineWidth', 2); grid on
xlabel('Tiempo (s)'); ylabel('Flujo (l/min)')

subplot(2,1,2)
plotyy(tind, fsind, tind, vc(ind)); grid on
xlabel('Tiempo (s)'); ylabel('Flujo (l/min)')
hold on
plot([tind(1) tind(end)], [L0 L0], '--', 'LineWidth', 2);
plot([tind(1) tind(end)], [L100 L100], '--', 'LineWidth', 2);
load modelos_valvulaProporcional.mat