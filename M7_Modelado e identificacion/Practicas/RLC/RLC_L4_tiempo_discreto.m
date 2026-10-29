%% Leccion 4 (RLC) - Tiempo discreto:  x(k+1) = G x(k) + H u(k)
% Un computador o un microcontrolador ve el circuito solo cada T segundos y mantiene u constante entre muestras
% (retenedor de orden cero, ZOH).  Entonces el modelo exacto es   G = e^(A T),   H = A^-1 (G - I) B.
% Se compara con el metodo de Euler (G = I + A T) y se estudia como T afecta la estabilidad y la informacion.
% Solo MATLAB base (si esta el Control System Toolbox, tambien se compara con c2d).

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

R = 20;  L = 0.1;  Cap = 220e-6;  u = 10;
A = [0 1/Cap; -1/L -R/L];  B = [0; 1/L];  C = [1 0];
lam = eig(A);  opt = odeset('RelTol',1e-10,'AbsTol',1e-13);

%% 1) Tres formas de obtener G y H (T = 0.1 ms)
T = 1e-4;
G1 = expm(A*T);               H1 = A \ ((G1 - eye(2))*B);                    % formula
M  = expm([A B; 0 0 0]*T);    G2 = M(1:2,1:2);  H2 = M(1:2,3);                % truco: una sola exponencial de una matriz ampliada
fprintf('--- 1) G y H para T = %g s ---\n', T);
fprintf('G = [%.6f  %.6f ; %.6f  %.6f],   H = [%.4e ; %.4e]\n', G1', H1);
fprintf('formula contra matriz ampliada: error G %.1e, H %.1e\n', norm(G1-G2), norm(H1-H2));
if exist('c2d','file') && exist('ss','file')
    sd = c2d(ss(A,B,C,0), T);
    fprintf('contra c2d (ZOH):               error G %.1e, H %.1e\n', norm(G1-sd.A), norm(H1-sd.B));
end
fprintf('Euler:  G_Euler = I + A T = [%.6f  %.6f ; %.6f  %.6f]   (error de G = %.1e)\n\n', (eye(2)+A*T)', norm(eye(2)+A*T - G1));

%% 2) Simular x(k+1) = G x(k) + H u(k)  y compararlo con ode45 en los instantes de muestreo
N = round(0.1/T);  x = zeros(2, N+1);
for k = 1:N, x(:,k+1) = G1*x(:,k) + H1*u; end
[to, xo] = ode45(@(t,x) A*x + B*u, (0:N)*T, [0;0], opt);
fprintf('--- 2) Lazo discreto contra ode45 (en los instantes kT) ---\n');
fprintf('max |vc_discreto - vc_ode45| = %.1e V,  max |i_discreto - i_ode45| = %.1e A   (el ZOH es EXACTO si u es constante)\n', max(abs(x(1,:)' - xo(:,1))), max(abs(x(2,:)' - xo(:,2))));
dc = C * ((eye(2) - G1) \ H1);
fprintf('Ganancia en continua C (I-G)^-1 H = %.4f  (vc final = u en reposo)\n\n', dc);

%% 3) Los polos discretos: z = e^(lambda T). Estabilidad: |z| < 1
fprintf('--- 3) Polos discretos ---\n');
fprintf('lambda = %.0f %+.1fj  ->  |z| = e^(-100 T) , angulo = 188.3 T rad\n', real(lam(1)), imag(lam(1)));
Ts = [1e-4 1e-3 5e-3 1e-2 2e-2];
fprintf('%-9s %-18s %-18s %-14s %-14s\n', 'T [ms]', '|z| exacto', '|z| Euler', 'estable exacto', 'estable Euler');
zex = zeros(1,numel(Ts)); zeu = zeros(1,numel(Ts));
for q = 1:numel(Ts)
    Tq = Ts(q);
    zex(q) = max(abs(eig(expm(A*Tq))));
    zeu(q) = max(abs(eig(eye(2) + A*Tq)));
    fprintf('%-9.2f %-18.4f %-18.4f %-14s %-14s\n', Tq*1e3, zex(q), zeu(q), ternario(zex(q)<1,'SI','NO'), ternario(zeu(q)<1,'SI','NO'));
end
Tcrit = 200/(100^2 + imag(lam(1))^2);
fprintf('Euler deja de ser estable para T > 200/(100^2+188.3^2) = %.1f ms; el ZOH exacto es estable con CUALQUIER T.\n\n', Tcrit*1e3);

%% 4) Cuanto cuesta muestrear despacio: respuesta al escalon con T = 1, 5, 20, 50 ms
Tm = [1e-3 5e-3 2e-2 5e-2];
tf = 0.3;  tc = linspace(0, tf, 3001)';
[~, xc] = ode45(@(t,x) A*x + B*u, tc, [0;0], opt);
fprintf('--- 4) Efecto de T (escalon de 10 V) ---\n');
fprintf('periodo de la oscilacion = 2 pi / 188.3 = %.1f ms\n', 2*pi/imag(lam(1))*1e3);
for q = 1:numel(Tm)
    Gq = expm(A*Tm(q));  Hq = A \ ((Gq - eye(2))*B);
    Nq = round(tf/Tm(q));  xq = zeros(2, Nq+1);
    for k = 1:Nq, xq(:,k+1) = Gq*xq(:,k) + Hq*u; end
    tq = (0:Nq)*Tm(q);
    err_muestras = max(abs(xq(1,:)' - interp1(tc, xc(:,1), tq')));
    err_lineal   = max(abs(interp1(tq, xq(1,:), tc) - xc(:,1)));
    pico = max(xq(1,:));
    fprintf('T = %4.0f ms (%4.1f muestras por periodo): error en las muestras %.1e V, pico visto = %.2f V (real 11.89), error uniendo con rectas %.2f V\n', ...
            Tm(q)*1e3, 2*pi/imag(lam(1))/Tm(q), err_muestras, pico, err_lineal);
    XQ{q} = xq;  TQ{q} = tq;
end

%% 5) Euler con T = 10 ms: el error crece en vez de apagarse
Te = 1e-2;  Ne = 15;
Ge = expm(A*Te);  He = A \ ((Ge - eye(2))*B);
xe = zeros(2,Ne+1);  xg = zeros(2,Ne+1);
for k = 1:Ne
    xe(:,k+1) = (eye(2)+A*Te)*xe(:,k) + (B*Te)*u;                 % Euler
    xg(:,k+1) = Ge*xg(:,k) + He*u;                                % exacto (ZOH)
end
fprintf('\n--- 5) Euler con T = 10 ms ---\n');
fprintf('|vc - 10| en la muestra 15: exacto = %.2e V,  Euler = %.2e V\n', abs(xg(1,end)-u), abs(xe(1,end)-u));

%% Figura
figure('Position', [30 30 1250 800]);
subplot(2,2,1); hold on; grid on
plot(tc*1e3, xc(:,1), 'k', 'LineWidth', 2.5);
col = lines(4);
for q = 1:numel(Tm), stairs(TQ{q}*1e3, XQ{q}(1,:), '.-', 'Color', col(q,:), 'LineWidth', 1.3, 'MarkerSize', 10); end
legend(['continuo', arrayfun(@(t) sprintf('T = %g ms', t*1e3), Tm, 'UniformOutput', false)], 'Location', 'southeast');
xlabel('t (ms)'); ylabel('v_c (V)'); title('Escalon muestreado: exacto en cada muestra'); xlim([0 300])

subplot(2,2,2); hold on; grid on
th = linspace(0, 2*pi, 400); plot(cos(th), sin(th), 'k', 'LineWidth', 1.2);
col = lines(numel(Ts));
for q = 1:numel(Ts)
    z = exp(lam*Ts(q));   ze = 1 + lam*Ts(q);
    plot(real(z), imag(z), 'o', 'Color', col(q,:), 'MarkerFaceColor', col(q,:), 'MarkerSize', 6);
    plot(real(ze), imag(ze), 'x', 'Color', col(q,:), 'LineWidth', 2, 'MarkerSize', 9);
end
axis equal; xlim([-1.7 1.4]); ylim([-1.6 1.6]);
xlabel('parte real'); ylabel('parte imaginaria'); title('Plano z: o = exacto  x = Euler  (colores = T de 0.1 a 20 ms)')

subplot(2,2,3)
Tg = logspace(-4, -1.5, 80);
zz1 = zeros(size(Tg)); zz2 = zz1;
for q = 1:numel(Tg), zz1(q) = max(abs(eig(expm(A*Tg(q))))); zz2(q) = max(abs(eig(eye(2)+A*Tg(q)))); end
semilogx(Tg*1e3, zz1, 'b', 'LineWidth', 2); hold on; semilogx(Tg*1e3, zz2, 'r', 'LineWidth', 2); yline(1, 'k--'); grid on
xline(Tcrit*1e3, 'r:'); ylim([0.5 3]); legend('exacto (ZOH)', 'Euler', 'limite |z| = 1', 'Location', 'northwest');
xlabel('T (ms)'); ylabel('max |z|'); title('Estabilidad segun T: Euler se rompe, el ZOH no')

subplot(2,2,4)
semilogy(0:Ne, abs(xg(1,:)-u) + 1e-12, 'b.-', 'LineWidth', 1.8, 'MarkerSize', 12); hold on
semilogy(0:Ne, abs(xe(1,:)-u) + 1e-12, 'r.-', 'LineWidth', 1.8, 'MarkerSize', 12); grid on
legend('exacto (ZOH)', 'Euler', 'Location', 'east'); xlabel('muestra k  (T = 10 ms)'); ylabel('|v_c - 10| (V)'); title('Error de v_c respecto al reposo: se apaga o explota')
print(gcf, fullfile(carpeta,'figs','RLC_L4_tiempo_discreto.png'), '-dpng', '-r110');

function s = ternario(c, a, b)
if c, s = a; else, s = b; end
end
