%% Leccion 3 (RLC) - La solucion exacta  x(t) = e^(At) x(0) + integral(...)  y el cambio de base  x = P x'
% Hojas 2 y 3 de tus apuntes. Solo MATLAB base.
%   dx/dt = A x + B u   ->   x(t) = Phi(t) x(0) + Int_0^t Phi(t-tau) B u(tau) dtau,     Phi(t) = e^(At)

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

R = 20;  L = 0.1;  Cap = 220e-6;
A = [0 1/Cap; -1/L -R/L];  B = [0; 1/L];  C = [1 0];
opt = odeset('RelTol',1e-10,'AbsTol',1e-13);

%% 1) Que es e^(At): la serie  I + At + (At)^2/2! + ...   (igual que e^(at) = 1 + at + (at)^2/2! + ... con numeros)
t0 = 0.005;
Phi = expm(A*t0);                                      % MATLAB la calcula con un metodo mas estable que la serie
fprintf('--- 1) e^(At) como serie, t = %g s  (norma de A*t = %.1f) ---\n', t0, norm(A*t0));
terminos = [3 6 10 20 40 60];  err_serie = zeros(size(terminos));
for q = 1:numel(terminos)
    S = eye(2);  term = eye(2);
    for k = 1:terminos(q)
        term = term * (A*t0) / k;   S = S + term;
    end
    err_serie(q) = norm(S - Phi);
    fprintf('   %2d terminos: error contra expm = %.2e\n', terminos(q), err_serie(q));
end
fprintf('   Phi(%g) = [%.4f %.4f; %.4f %.4f]\n\n', t0, Phi');

%% 2) Propiedades de la matriz de transicion de estado Phi(t)
t1 = 0.003;  t2 = 0.007;
fprintf('--- 2) Propiedades de Phi(t) = e^(At) ---\n');
fprintf('Phi(0) = I:                 error = %.1e\n', norm(expm(A*0) - eye(2)));
fprintf('Phi(t1+t2) = Phi(t1)Phi(t2): error = %.1e\n', norm(expm(A*(t1+t2)) - expm(A*t1)*expm(A*t2)));
fprintf('inv(Phi(t)) = Phi(-t):       error = %.1e\n', norm(inv(expm(A*t1)) - expm(-A*t1)));
dt = 1e-8;
fprintf('dPhi/dt = A Phi:             error = %.1e  (derivada numerica)\n\n', norm((expm(A*(t1+dt)) - expm(A*(t1-dt)))/(2*dt) - A*expm(A*t1)));

%% 3) La solucion completa: respuesta libre + respuesta forzada
x0 = [4; 0.1];  u = 10;                                % estado inicial distinto de cero, escalon de 10 V
tt = linspace(0, 0.15, 1501);
xlib = zeros(2, numel(tt));  xfor = zeros(2, numel(tt));
for k = 1:numel(tt)
    Ph = expm(A*tt(k));
    xlib(:,k) = Ph * x0;                               % lo que hace el circuito "solo" desde el estado inicial
    xfor(:,k) = A \ ((Ph - eye(2)) * B * u);           % lo que agrega la entrada constante (A invertible)
end
xtot = xlib + xfor;
[~, xo] = ode45(@(t,x) A*x + B*u, tt, x0, opt);
fprintf('--- 3) Solucion exacta = libre + forzada ---\n');
fprintf('max |e^(At) x0 + A^-1 (e^(At)-I) B u  -  ode45| = %.1e V\n', max(abs(xtot(1,:)' - xo(:,1))));
fprintf('en t = 0.15 s:  libre = %.4f V (casi 0, se extingue),  forzada = %.4f V (= u)\n\n', xlib(1,end), xfor(1,end));

% integral de convolucion para una entrada que NO es constante (u = 10 sin(2 pi 30 t))
uf = @(t) 10*sin(2*pi*30*t);
tau = linspace(0, 0.1, 4001);  tf = 0.1;
integrando = zeros(2, numel(tau));
for k = 1:numel(tau), integrando(:,k) = expm(A*(tf - tau(k))) * B * uf(tau(k)); end
xconv = expm(A*tf)*x0 + trapz(tau, integrando, 2);
[~, xo2] = ode45(@(t,x) A*x + B*uf(t), [0 tf], x0, opt);
fprintf('Entrada senoidal: x(0.1) por la integral = [%.5f; %.5f],  por ode45 = [%.5f; %.5f]\n\n', xconv, xo2(end,:));

%% 4) Descomposicion en modos: e^(At) = P e^(Lambda t) P^-1   (cada modo evoluciona por separado)
[P, Lam] = eig(A);   lam = diag(Lam);
Phi_eig = P * diag(exp(lam*t0)) / P;
fprintf('--- 4) Autovalores y modos ---\n');
fprintf('lambda = %.1f %+.1fj y %.1f %+.1fj\n', real(lam(1)), imag(lam(1)), real(lam(2)), imag(lam(2)));
fprintf('P (autovectores, columnas) = [%.4f%+.4fj %.4f%+.4fj; %.4f%+.4fj %.4f%+.4fj]  (columnas conjugadas)\n', [real(P(1,1)) imag(P(1,1)) real(P(1,2)) imag(P(1,2)) real(P(2,1)) imag(P(2,1)) real(P(2,2)) imag(P(2,2))]);
fprintf('P e^(Lambda t) P^-1 contra expm: error = %.1e\n', norm(Phi_eig - Phi));

%% 5) Cambio de base  x = P x'  ->  A' = P^-1 A P,  B' = P^-1 B,  C' = C P   (cambia la "perspectiva", no la dinamica)
%   Base (i): la modal (autovectores)         -> A' diagonal (complejo)
%   Base (ii): "canonica fisica"  x'1 = vc, x'2 = dvc/dt = i/C   -> P2 = diag(1, C)  (x2 = i = C x'2)
Pm = P;                     Am = Pm\A*Pm;    Bm = Pm\B;    Cm = C*Pm;
P2 = [1 0; 0 Cap];          A2 = P2\A*P2;    B2 = P2\B;    C2 = C*P2;
fprintf('\n--- 5) Cambio de base ---\n');
fprintf('Base modal:   A'' = diag(%.1f%+.1fj, %.1f%+.1fj),  fuera de la diagonal %.1e\n', real(Am(1,1)), imag(Am(1,1)), real(Am(2,2)), imag(Am(2,2)), abs(Am(1,2)));
fprintf('Base (vc, dvc/dt):  A'' = [%.0f %.0f; %.1f %.0f]   (= la ecuacion de 2o orden:  d2v/dt2 = -(1/LC) v - (R/L) dv/dt + (1/LC) u)\n', A2');
fprintf('                    B'' = [%g; %.1f],  C'' = [%g %g]\n', B2, C2);
fprintf('autovalores en cada base: original %s | modal %s | (vc,dvc/dt) %s\n', mat2str(eig(A).',5), mat2str(diag(Am).',5), mat2str(eig(A2).',5));
fprintf('traza y determinante (invariantes): %.1f y %.1f | %.1f y %.1f\n', trace(A), det(A), trace(A2), det(A2));

% simulo las tres versiones y comparo la salida y = vc
tsim = linspace(0, 0.1, 1001);  u = 10;
[~, xa] = ode45(@(t,x) A*x + B*u,  tsim, [0;0], opt);             ya = xa(:,1);
[~, xm] = ode45(@(t,x) Am*x + Bm*u, tsim, [0;0], opt);            ym = real(xm*Cm.');
[~, x2] = ode45(@(t,x) A2*x + B2*u, tsim, [0;0], opt);            y2 = x2*C2.';
fprintf('misma salida en las tres bases: max |y_modal - y| = %.1e,  max |y_(vc,dvc/dt) - y| = %.1e\n', max(abs(ym - ya)), max(abs(y2 - ya)));
fprintf('...pero los estados SI cambian: x2(final) original = %.2e, nuevo (dvc/dt) = %.2e\n', xa(end,2), x2(end,2));

%% Figura
figure('Position', [30 30 1250 780]);
subplot(2,3,1); hold on; grid on
plot(tt*1e3, xlib(1,:), 'r', 'LineWidth', 1.8); plot(tt*1e3, xfor(1,:), 'g', 'LineWidth', 1.8); plot(tt*1e3, xtot(1,:), 'b', 'LineWidth', 2.2);
legend('libre  e^{At}x_0', 'forzada', 'total = libre + forzada', 'Location', 'east'); xlabel('t (ms)'); ylabel('v_c (V)');
title('Libre + forzada  (x(0) = 4 V, 0.1 A; u = 10 V)')

subplot(2,3,2); semilogy(terminos, err_serie, 'o-', 'LineWidth', 1.8); grid on
xlabel('numero de terminos de la serie'); ylabel('error vs expm'); title('e^{At} como serie: error vs terminos')

subplot(2,3,3); hold on; grid on
zz = zeros(1, numel(tsim));
for k = 1:numel(tsim), zz(k) = exp(lam(1)*tsim(k)); end
plot(real(zz), imag(zz), 'm', 'LineWidth', 1.8); plot(1, 0, 'go', 'MarkerFaceColor', 'g'); plot(0, 0, 'ko', 'MarkerFaceColor', 'k');
axis equal; xlabel('parte real'); ylabel('parte imaginaria'); title('Un modo e^{\lambda t}: espiral que se apaga')

subplot(2,3,4); hold on; grid on
plot(tsim*1e3, ya, 'k', 'LineWidth', 3.5); plot(tsim*1e3, ym, 'c--', 'LineWidth', 2); plot(tsim*1e3, y2, 'r:', 'LineWidth', 2.5);
legend('base original (v_c, i)', 'base modal', 'base (v_c, dv_c/dt)', 'Location', 'southeast'); xlabel('t (ms)'); ylabel('y = v_c (V)');
title('Tres bases, la MISMA salida')

subplot(2,3,5); hold on; grid on
plot(xa(:,1), xa(:,2), 'b', 'LineWidth', 2); xlabel('x_1 = v_c (V)'); ylabel('x_2 = i (A)'); title('Plano de fase en la base original')

subplot(2,3,6); hold on; grid on
plot(x2(:,1), x2(:,2), 'r', 'LineWidth', 2); xlabel('x''_1 = v_c (V)'); ylabel('x''_2 = dv_c/dt (V/s)'); title('Misma trayectoria en la base (v_c, dv_c/dt)')
print(gcf, fullfile(carpeta,'figs','RLC_L3_exponencial_y_cambio_de_base.png'), '-dpng', '-r110');
