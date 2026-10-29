%% Circuito RLC serie en espacio de estados (segun los apuntes)
%  u(t) = R i + L di/dt + (1/C) Int i dt
%  Estados:  x1 = vc (voltaje del capacitor),  x2 = i (corriente)
%     dx1/dt =  (1/C) x2
%     dx2/dt = -(1/L) x1 - (R/L) x2 + (1/L) u
%  Forma matricial:  dx/dt = A x + B u,   y = C x   (y = vc)
%
%  Que hace este script (todo en MATLAB base, sin toolboxes):
%   1) Simula con ode45 (tu planteamiento original); en t = 0.1 s cambian R (20->5) y u (10->5 V)
%   2) Verifica con la solucion exacta  x(t) = e^(At) x0 + A^-1 (e^(At) - I) B u
%   3) Cambio de base x = P xp : cambia la "perspectiva", no la dinamica (mismos autovalores)
%   4) Version en tiempo discreto  x(k+1) = G x(k) + H u(k)   con G = e^(A Ts)
%   5) Laplace:  X(s) = (sI-A)^-1 x(0) + (sI-A)^-1 B U(s)  y funcion de transferencia Vc/U
%   6) Estabilidad: continuo Re(lambda)<0  <->  discreto |lambda(G)|<1

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

%% Parametros (los de tu borrador)
L = 0.1;  Cap = 220e-6;           % H, F
R1 = 20;  R2 = 5;                 % ohm: R antes y despues del cambio
u1 = 10;  u2 = 5;                 % V: entrada antes y despues de tc (en t = 0 hay un escalon de 0 a u1)
tc = 0.1;                         % s: instante del cambio (R: R1->R2, u: u1->u2)
tf = 0.3;                         % s: tiempo total de simulacion
x0 = [0; 0];                      % condicion inicial [vc; i]
Cm = [1 0];                       % y = vc

[A1,B] = matrices(R1,L,Cap);
[A2,~] = matrices(R2,L,Cap);

%% 1) Simulacion con ode45 (dos tramos: en tc cambian R y u)
opt = odeset('RelTol',1e-9,'AbsTol',1e-12);                  % tolerancias finas (por defecto 1e-3)
[ta,xa] = ode45(@(t,x) A1*x + B*u1, [0 tc],  x0, opt);
[tb,xb] = ode45(@(t,x) A2*x + B*u2, [tc tf], xa(end,:)', opt);
t = [ta; tb(2:end)];  x = [xa; xb(2:end,:)];
y = x * Cm';                                  % y = C x = vc

fprintf('--- Autovalores (polos) del circuito ---\n');
fprintf('R = %2g ohm : ', R1); fprintf('%.1f%+.1fj  ', [real(eig(A1)) imag(eig(A1))]'); fprintf('\n');
fprintf('R = %2g ohm : ', R2); fprintf('%.1f%+.1fj  ', [real(eig(A2)) imag(eig(A2))]'); fprintf('\n');
wn = 1/sqrt(L*Cap);
fprintf('wn = %.1f rad/s,  zeta(R=%g) = %.3f,  zeta(R=%g) = %.3f\n', wn, R1, R1/2*sqrt(Cap/L), R2, R2/2*sqrt(Cap/L));
fprintf('Valor final de vc = %.2f V (= u2), i final = %.2e A\n\n', y(end), x(end,2));

%% 2) Solucion exacta con la exponencial matricial (primer tramo, R = R1)
phi = @(tt) expm(A1*tt);                                  % matriz de transicion de estado
xex = zeros(numel(ta),2);
for k = 1:numel(ta)
    xex(k,:) = ( phi(ta(k))*x0 + A1\(phi(ta(k)) - eye(2))*B*u1 )';
end
fprintf('--- 2) ode45 vs solucion exacta e^(At) (tramo 1) ---\n');
fprintf('max |ode45 - exacta| = %.2e (vc),  %.2e (i)\n\n', max(abs(xa(:,1)-xex(:,1))), max(abs(xa(:,2)-xex(:,2))));

%% 3) Cambio de base  x = P xp   (P invertible, |P| ~= 0)
%  xp = P^-1 x:  d(xp)/dt = (P^-1 A P) xp + (P^-1 B) u,   y = (C P) xp
[P,~] = eig(A1);                                          % base de autovectores -> A' diagonal
Ap = P\A1*P;  Bp = P\B;  Cp = Cm*P;
xp = zeros(numel(ta),2);
for k = 1:numel(ta)
    xp(k,:) = ( expm(Ap*ta(k))*(P\x0) + Ap\(expm(Ap*ta(k)) - eye(2))*Bp*u1 ).';
end
yp = real(xp * Cp.');                                     % la salida es la misma
fprintf('--- 3) Cambio de base ---\n');
fprintf('eig(A)  = %s\n', mat2str(eig(A1),5));
fprintf('eig(Ap) = %s   (iguales: cambia la perspectiva, no la dinamica)\n', mat2str(diag(Ap),5));
fprintf('max |y(base nueva) - y(base original)| = %.2e\n\n', max(abs(yp - xex(:,1))));

%% 4) Tiempo discreto:  G = e^(A Ts),  H = A^-1 (G - I) B
Ts = 1e-3;  kc = round(tc/Ts);  N = round(tf/Ts);
G1 = expm(A1*Ts);  H1 = A1\(G1 - eye(2))*B;
G2 = expm(A2*Ts);  H2 = A2\(G2 - eye(2))*B;
xd = zeros(2,N+1);  xd(:,1) = x0;
for k = 1:N
    if k <= kc, xd(:,k+1) = G1*xd(:,k) + H1*u1;
    else,       xd(:,k+1) = G2*xd(:,k) + H2*u2; end
end
td = (0:N)*Ts;  yd = Cm*xd;
yref = interp1(t, y, td);
fprintf('--- 4) Discretizacion con Ts = %g s ---\n', Ts);
fprintf('G (R=%g) =\n', R1); disp(G1)
fprintf('|autovalores de G| = %s  (<1 -> estable)\n', mat2str(abs(eig(G1)).',4));
fprintf('|e^(lambda Ts)|    = %s  (los autovalores de G son e^(lambda*Ts))\n', mat2str(abs(exp(eig(A1)*Ts)).',4));
fprintf('max |discreto - ode45| = %.2e V\n\n', max(abs(yd - yref)));

%% 5) Laplace:  X(s) = (sI-A)^-1 x(0) + (sI-A)^-1 B U(s)  ->  G(s) = C (sI-A)^-1 B
den = poly(A1);                                           % s^2 + (R/L) s + 1/(LC)
num = poly(A1 - B*Cm) - poly(A1);                         % numerador de C(sI-A)^-1 B  (D = 0)
s0 = 1j*150;
Gs_mat  = Cm*((s0*eye(2) - A1)\B);
Gs_form = (1/(L*Cap)) / (s0^2 + R1/L*s0 + 1/(L*Cap));
fprintf('--- 5) Laplace ---\n');
fprintf('den = %s   (esperado: [1 %.1f %.1f])\n', mat2str(den,6), R1/L, 1/(L*Cap));
fprintf('num = %s\n', mat2str(num,6));
fprintf('G(j150) por C(sI-A)^-1 B = %.4f%+.4fj ;  por la formula = %.4f%+.4fj\n\n', ...
        real(Gs_mat), imag(Gs_mat), real(Gs_form), imag(Gs_form));

%% Figura 1: lo que dibujaste (vc, i y plano de fase)
figure('Position',[80 60 950 720]);
subplot(2,2,1)
plot(t, y, 'LineWidth', 2); grid on; xline(tc, ':'); yline(u2, '--');
xlabel('Tiempo (s)'); ylabel('Voltaje (V)'); title('v_c(t) = x_1(t)');
subplot(2,2,2)
plot(t, x(:,2), 'r', 'LineWidth', 2); grid on; xline(tc, ':');
xlabel('Tiempo (s)'); ylabel('Corriente (A)'); title('i(t) = x_2(t)');
subplot(2,1,2)
plot(x(:,1), x(:,2), 'm', 'LineWidth', 1.4); hold on; grid on;
plot(x(1,1), x(1,2), 'go', 'MarkerFaceColor', 'g'); plot(x(end,1), x(end,2), 'ks', 'MarkerFaceColor', 'k');
[~,kk] = min(abs(t - tc)); plot(x(kk,1), x(kk,2), 'bd', 'MarkerFaceColor', 'b');
legend('trayectoria', 'inicio', 'final (reposo)', 'cambio de R', 'Location', 'best');
xlabel('x_1(t) = v_c(t)  [V]'); ylabel('x_2(t) = i(t)  [A]'); title('Plano de fase');
print(gcf, fullfile(carpeta,'figs','rlc_simulacion.png'), '-dpng', '-r130');

%% Figura 2: verificaciones (metodos, polos)
figure('Position',[100 80 950 420]);
subplot(1,2,1)
plot(ta, xex(:,1), 'k', 'LineWidth', 3); hold on;
plot(ta, xa(:,1), 'c--', 'LineWidth', 1.8);
plot(td(td<=tc), yd(td<=tc), 'r.', 'MarkerSize', 6);
plot(ta, yp, 'g:', 'LineWidth', 2);
grid on; legend('exacta e^{At}', 'ode45', 'discreto G,H', 'otra base (P)', 'Location', 'southeast');
xlabel('Tiempo (s)'); ylabel('v_c (V)'); title('Cuatro formas de obtener lo mismo (R = 20)');
subplot(1,2,2)
pl = [eig(A1); eig(A2)];
plot(real(pl(1:2)), imag(pl(1:2)), 'bx', 'MarkerSize', 10, 'LineWidth', 2); hold on;
plot(real(pl(3:4)), imag(pl(3:4)), 'rx', 'MarkerSize', 10, 'LineWidth', 2);
xline(0, 'k'); yline(0, 'k'); grid on;
legend('R = 20', 'R = 5', 'Location', 'west');
xlabel('Parte real'); ylabel('Parte imaginaria'); title('Polos en el plano s (todos Re < 0: estable)');
print(gcf, fullfile(carpeta,'figs','rlc_verificaciones.png'), '-dpng', '-r130');

function [A,B] = matrices(R,L,Cap)
% Matrices del RLC serie con x = [vc; i]
A = [0 1/Cap; -1/L -R/L];
B = [0; 1/L];
end
