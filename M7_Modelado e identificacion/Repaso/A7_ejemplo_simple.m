%% Repaso M7 - Bloque A7: control por asignacion de polos con observador de estado
% Motor DC, Ts = 50 ms:   H*Gp(z) = (26.29 z^-1 + 31.58 z^-2) / (1 - 1.245 z^-1 + 0.3448 z^-2)
% Idea:
%   - El "estado" son las variables internas del sistema (aqui 2 numeros).
%   - Control por realimentacion de estado:  u = -K*x + Nbar*r   (se elige K para colocar los polos).
%   - Pero no se puede medir todo el estado: un OBSERVADOR lo estima a partir de u y y.
% No necesita ningun toolbox.

clear; clc; close all

Ts = 0.05;  a1 = -1.245;  a2 = 0.3448;  b1 = 26.29;  b2 = 31.58;
G = [0 1; -a2 -a1];  H = [0; 1];  C = [b2 b1];       % el sistema en forma de estado

%% 1) ¿Se puede controlar y observar?
fprintf('1) rango de controlabilidad = %d, rango de observabilidad = %d (ambos deben ser 2)\n', ...
        rank([H G*H]), rank([C; C*G]));
fprintf('   polos de la planta = %s   cero = %.3f\n\n', mat2str(sort(eig(G))', 4), -b2/b1);

%% 2) Elegir donde queremos los polos
% Controlador: amortiguamiento 0.7 y tiempo de establecimiento 0.40 s.
% Observador : mas rapido (0.15 s), para que el error de estimacion desaparezca antes.
pc = polo_deseado(0.7, 0.40, Ts);
po = polo_deseado(0.7, 0.15, Ts);
fprintf('2) polos del controlador = %.4f %+.4fj   polos del observador = %.4f %+.4fj\n\n', ...
        real(pc), imag(pc), real(po), imag(po));

%% 3) Calcular las ganancias con la formula de Ackermann
Wc = [H G*H];  Wo = [C; C*G];
cc = [1, -2*real(pc), abs(pc)^2];                    % polinomio z^2 + c1 z + c0 del controlador
co = [1, -2*real(po), abs(po)^2];                    % idem, observador
K    = [0 1] / Wc * (G^2 + cc(2)*G + cc(3)*eye(2));         % ganancia de realimentacion
Ke   = (G^2 + co(2)*G + co(3)*eye(2)) / Wo * [0; 1];        % ganancia del observador
Ke_d = G^2 / Wo * [0; 1];                                   % observador "deadbeat" (polos en 0)
Nbar = 1 / (C / (eye(2) - G + H*K) * H);                    % para que la salida llegue a la referencia
fprintf('3) K = %s\n   Ke = %s   (deadbeat: %s)\n   Nbar = %.6f\n', mat2str(K,5), mat2str(Ke',5), mat2str(Ke_d',5), Nbar);
% comprobacion: los polos del sistema completo son los del controlador Y los del observador
A_total = [G-H*K, H*K; zeros(2), G-Ke*C];
fprintf('   polos del sistema completo = %s\n\n', mat2str(sort(eig(A_total))', 4));

%% 4) Simular un escalon de referencia r = 1  (el observador arranca con un error)
n = 100;  xt0 = [0.01; -0.01];                       % estimacion inicial equivocada
[y_real, u_real, ~ ] = simular(G,H,C,K,Ke,Nbar,n,xt0,'estado real');
[y_obs,  u_obs,  e_obs] = simular(G,H,C,K,Ke,  Nbar,n,xt0,'observador');
[y_dead, u_dead, e_dead] = simular(G,H,C,K,Ke_d,Nbar,n,xt0,'observador');
fprintf('4) Escalon r = 1:\n');
fprintf('   estado real           : sobreimpulso %4.1f %%\n', 100*(max(y_real)-1));
fprintf('   observador (zeta 0.7) : sobreimpulso %4.1f %%\n', 100*(max(y_obs)-1));
fprintf('   observador deadbeat   : sobreimpulso %4.1f %%\n', 100*(max(y_dead)-1));
fprintf('   error de estimacion (k=1..6), zeta 0.7: %s\n', mat2str(e_obs(1:6)', 3));
fprintf('   error de estimacion (k=1..6), deadbeat: %s\n', mat2str(e_dead(1:6)', 3));

%% Figura
t = (0:n-1)' * Ts;
figure('Position', [100 100 950 650]);
subplot(3,1,1); plot(t, y_real, 'k', t, y_obs, 'r--', t, y_dead, 'b:', 'LineWidth', 1.6); grid on
legend('estado real', 'observador \zeta=0.7', 'deadbeat', 'Location', 'southeast'); ylabel('salida y'); title('Escalon de referencia r = 1');
subplot(3,1,2); plot(t, u_real, 'k', t, u_obs, 'r--', t, u_dead, 'b:', 'LineWidth', 1.6); grid on; ylabel('control u');
subplot(3,1,3); semilogy(t, e_obs + 1e-16, 'r', t, e_dead + 1e-16, 'b', 'LineWidth', 1.6); grid on
ylabel('error de estimacion'); xlabel('t [s]'); ylim([1e-12 1]);

%% ---------------------- funciones locales ------------------------------
function p = polo_deseado(zeta, ts, Ts)
sigma = 4/ts;  wd = sigma/zeta*sqrt(1 - zeta^2);
p = exp((-sigma + 1i*wd) * Ts);                      % del plano s al plano z
end

function [y, u, ee] = simular(G, H, C, K, Ke, Nbar, n, xt0, modo)
x = [0; 0];  xt = xt0;  y = zeros(n,1);  u = zeros(n,1);  ee = zeros(n,1);
for k = 1:n
    y(k) = C*x;
    if strcmp(modo, 'estado real'), u(k) = -K*x + Nbar; else, u(k) = -K*xt + Nbar; end
    ee(k) = norm(x - xt);
    xt = G*xt + H*u(k) + Ke*(y(k) - C*xt);           % observador: copia del modelo + correccion
    x  = G*x + H*u(k);                               % la planta real
end
end
