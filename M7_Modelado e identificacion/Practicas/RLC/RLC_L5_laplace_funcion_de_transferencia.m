%% Leccion 5 (RLC) - Laplace y funcion de transferencia (hoja 3 de tus apuntes)
%   X(s) = (sI-A)^-1 x(0) + (sI-A)^-1 B U(s)        y        G(s) = Y(s)/U(s) = C (sI-A)^-1 B
% Para el RLC (salida vc):   G(s) = (1/LC) / ( s^2 + (R/L) s + 1/LC )
% Solo MATLAB base (poly, roots, residue, expm, trapz).

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

L = 0.1;  Cap = 220e-6;  R = 20;  u = 10;
A = [0 1/Cap; -1/L -R/L];  B = [0; 1/L];  C = [1 0];
wn = 1/sqrt(L*Cap);  zeta = (R/2)*sqrt(Cap/L);

%% 1) G(s) como C (sI-A)^-1 B: la "cuenta a mano" y su comprobacion numerica
%  sI - A = [ s  -1/C ; 1/L  s+R/L ]   ->  det = s^2 + (R/L) s + 1/(LC)
%  (sI-A)^-1 = 1/det * [ s+R/L  1/C ; -1/L  s ]   ->   (sI-A)^-1 B = 1/det * [ 1/(LC) ; s/L ]
%  vc: primera componente  ->  Gv(s) = (1/LC)/det        i: segunda  ->  Gi(s) = (s/L)/det = C s /(L C s^2 + R C s + 1)
Gv = @(s) (1/(L*Cap)) ./ (s.^2 + (R/L)*s + 1/(L*Cap));
Gi = @(s) (s/L)       ./ (s.^2 + (R/L)*s + 1/(L*Cap));
fprintf('--- 1) G(s) = C (sI-A)^-1 B ---\n');
for s0 = [0, 50, 1j*150, -30+80j]
    X = (s0*eye(2) - A) \ B;                                     % (sI-A)^-1 B, evaluado con numeros
    fprintf('s = %-10s  vc: matriz %.5f%+.5fj | formula %.5f%+.5fj    i: matriz %.5f%+.5fj | formula %.5f%+.5fj\n', ...
        num2str(s0), real(X(1)), imag(X(1)), real(Gv(s0)), imag(Gv(s0)), real(X(2)), imag(X(2)), real(Gi(s0)), imag(Gi(s0)));
end
den = poly(A);                                   % coeficientes de det(sI-A)
num = poly(A - B*C) - poly(A);                   % numerador de C(sI-A)^-1 B  (D = 0)
fprintf('den = %s   (esperado [1 %g %.1f])\n', mat2str(den, 7), R/L, 1/(L*Cap));
fprintf('num = %s   (esperado 1/(LC) = %.1f)\n', mat2str(num, 7), 1/(L*Cap));
fprintf('polos = raices del denominador = %s ;  eig(A) = %s\n', mat2str(roots(den).', 5), mat2str(eig(A).', 5));
fprintf('G(0) = %.4f (ganancia en continua), la corriente Gi(0) = %.4f (el capacitor bloquea la continua)\n\n', Gv(0), Gi(0));

%% 2) La conexion con e^(At): (sI-A)^-1 es la transformada de Laplace de e^(At)
%  (sI-A)^-1 = Int_0^inf e^(-s t) e^(At) dt   (converge si Re(s) > mayor parte real de los polos)
s0 = 50;  tt = linspace(0, 0.4, 8001);
integrando = zeros(2, 2, numel(tt));
for k = 1:numel(tt), integrando(:,:,k) = exp(-s0*tt(k)) * expm(A*tt(k)); end
Lap = trapz(tt, integrando, 3);
fprintf('--- 2) (sI-A)^-1 = Laplace de e^(At) ---\n');
fprintf('max | Int e^(-st) e^(At) dt  -  inv(sI-A) | (s = 50) = %.1e\n\n', max(max(abs(Lap - inv(s0*eye(2) - A)))));

%% 3) Respuesta al escalon por fracciones parciales:  Y(s) = G(s) * 10/s
num_y = u*num;  den_y = conv([1 0], den);
[r, p, ~] = residue(num_y, den_y);               % Y(s) = sum r_i / (s - p_i)
tq = linspace(0, 0.15, 1501);
y_res = zeros(size(tq));
for k = 1:numel(p), y_res = y_res + r(k)*exp(p(k)*tq); end
y_res = real(y_res);
[~, xo] = ode45(@(t,x) A*x + B*u, tq, [0;0], odeset('RelTol',1e-10,'AbsTol',1e-13));
fprintf('--- 3) Escalon por residuos ---\n');
for k = 1:numel(p), fprintf('   polo %.1f%+.1fj  residuo %.2f%+.2fj\n', real(p(k)), imag(p(k)), real(r(k)), imag(r(k))); end
fprintf('max |vc (residuos) - vc (ode45)| = %.1e V\n', max(abs(y_res(:) - xo(:,1))));
Y = @(s) Gv(s)*u./s;
fprintf('Teorema del valor final:   lim s Y(s) (s->0) = %.4f V\n', 1e-9*Y(1e-9));
fprintf('Teorema del valor inicial: lim s Y(s) (s->inf) = %.2e V (vc(0) = 0)\n\n', real(1e9*Y(1e9)));

%% 4) Respuesta en frecuencia  G(j w)  y su relacion con los polos
w = logspace(0, 3.5, 2000);
Rs = [5 20 2*sqrt(L/Cap) 80];  nombres = {'R = 5', 'R = 20', 'R = 42.6 (critico)', 'R = 80'};
fprintf('--- 4) Respuesta en frecuencia (s = j w) ---\n');
fprintf('%-20s %-8s %-18s %-18s %-14s\n', 'caso', 'zeta', 'pico de |G|', 'w del pico [rad/s]', 'ancho -3 dB');
Gdb = zeros(4, numel(w));  Gph = zeros(4, numel(w));
for q = 1:4
    Rq = Rs(q);  Gq = @(s) (1/(L*Cap)) ./ (s.^2 + (Rq/L)*s + 1/(L*Cap));
    mag = abs(Gq(1j*w));  Gdb(q,:) = 20*log10(mag);  Gph(q,:) = unwrap(angle(Gq(1j*w)))*180/pi;
    zq = (Rq/2)*sqrt(Cap/L);
    [mp, ip] = max(mag);
    ib = find(mag < 1/sqrt(2), 1);                    % primer punto bajo -3 dB
    if zq < 1/sqrt(2)
        fprintf('%-20s %-8.3f %-6.3f (f: %.3f)   %-7.1f (f: %.1f)   %.1f rad/s\n', nombres{q}, zq, mp, 1/(2*zq*sqrt(1-zq^2)), w(ip), wn*sqrt(1-2*zq^2), w(ib));
    else
        fprintf('%-20s %-8.3f %-18s %-18s %.1f rad/s\n', nombres{q}, zq, 'sin pico (<=1)', '-', w(ib));
    end
end
fprintf('(f) = formulas del pico de resonancia: |G|max = 1/(2 zeta sqrt(1-zeta^2)),  w_r = wn sqrt(1-2 zeta^2)  (solo si zeta < 0.707)\n');

%% Figura
figure('Position', [30 30 1250 800]);
col = lines(4);
subplot(2,2,1); hold on; grid on
for q = 1:4, semilogx(w, Gdb(q,:), 'LineWidth', 2, 'Color', col(q,:)); end
set(gca, 'XScale', 'log'); yline(-3, 'k:'); ylim([-50 10]); legend(nombres, 'Location', 'southwest');
xlabel('\omega (rad/s)'); ylabel('|G(j\omega)| (dB)'); title('Magnitud: R chica = pico de resonancia')

subplot(2,2,2); hold on; grid on
for q = 1:4, semilogx(w, Gph(q,:), 'LineWidth', 2, 'Color', col(q,:)); end
set(gca, 'XScale', 'log'); yline(-90, 'k:'); xlabel('\omega (rad/s)'); ylabel('fase (grados)'); title('Fase: de 0 a -180 grados')

subplot(2,2,3); hold on; grid on
plot(tq*1e3, xo(:,1), 'k', 'LineWidth', 3); plot(tq*1e3, y_res, 'r--', 'LineWidth', 1.8);
legend('ode45', 'suma de residuos  \Sigma r_i e^{p_i t}', 'Location', 'southeast'); xlabel('t (ms)'); ylabel('v_c (V)'); title('Escalon: invertir Laplace con fracciones parciales')

subplot(2,2,4); hold on; grid on
pp = eig(A);  wr = wn*sqrt(1-2*zeta^2);
plot(real(pp), imag(pp), 'bx', 'MarkerSize', 12, 'LineWidth', 2.5);
plot([0 0], [-300 300], 'k', 'LineWidth', 1.2); plot(0, wr, 'ro', 'MarkerFaceColor', 'r');
plot([0 real(pp(1))], [wr imag(pp(1))], 'm-', 'LineWidth', 1.5); plot([0 real(pp(2))], [wr imag(pp(2))], 'm-', 'LineWidth', 1.5);
text(10, wr, sprintf('  j\\omega_r = j%.0f', wr)); xlim([-150 50]); ylim([-250 280]);
xlabel('parte real'); ylabel('parte imaginaria'); title('|G(j\omega)| = (1/LC) / (d_1 d_2): d_i = distancia a cada polo')
print(gcf, fullfile(carpeta,'figs','RLC_L5_laplace_funcion_de_transferencia.png'), '-dpng', '-r110');
