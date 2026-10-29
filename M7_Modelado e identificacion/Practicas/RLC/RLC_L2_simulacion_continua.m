%% Leccion 2 (RLC) - Simulacion continua con ode45, polos, amortiguamiento y plano de fase
% Modelo:  dx/dt = A x + B u,  x = [vc; i],  A = [0 1/C; -1/L -R/L],  B = [0; 1/L],  escalon u = 10 V.
% Se estudia como la resistencia R cambia el caracter de la respuesta (oscila o no) y como se lee en el plano de fase.
% Solo MATLAB base.

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

L = 0.1;  Cap = 220e-6;  u = 10;
Rcrit = 2*sqrt(L/Cap);                                % resistencia que da amortiguamiento critico (zeta = 1)
Rs = [5 20 Rcrit 80];                                 % subamortiguado fuerte, subamortiguado, critico, sobreamortiguado
nombres = {'R = 5 (oscila mucho)', 'R = 20 (oscila)', sprintf('R = %.1f (critico)', Rcrit), 'R = 80 (no oscila)'};
colores = lines(4);

%% 1) Como funciona ode45: la funcion f(t,x) y los pasos adaptativos
R = 20;
A = [0 1/Cap; -1/L -R/L];  B = [0; 1/L];
f = @(t,x) A*x + B*u;                                  % "dx/dt = f(t,x)": ode45 solo necesita esta regla
sg = R/(2*L);  wd = sqrt(1/(L*Cap) - sg^2);            % decaimiento y frecuencia amortiguada
vc_exacta = @(t) u*(1 - exp(-sg*t).*(cos(wd*t) + (sg/wd)*sin(wd*t)));   % solucion analitica (subamortiguado)

[t1, x1] = ode45(f, [0 0.1], [0;0]);                   % tolerancias por defecto (RelTol = 1e-3)
[t2, x2] = ode45(f, [0 0.1], [0;0], odeset('RelTol',1e-9,'AbsTol',1e-12));
fprintf('--- 1) ode45 (R = 20, escalon de 10 V) ---\n');
fprintf('tolerancia por defecto : %3d pasos, error maximo contra la solucion analitica = %.1e V\n', numel(t1)-1, max(abs(x1(:,1) - vc_exacta(t1))));
fprintf('tolerancia fina        : %3d pasos, error maximo contra la solucion analitica = %.1e V\n', numel(t2)-1, max(abs(x2(:,1) - vc_exacta(t2))));
fprintf('(ode45 elige solo el tamano de cada paso: pasos mas cortos donde la curva cambia rapido)\n\n');

%% 2) Efecto de R: indices de la respuesta (sobreimpulso, instante del pico, tiempo de asentamiento) - simulados vs formulas
tt = linspace(0, 0.3, 6001)';
fprintf('--- 2) Efecto de R ---\n');
fprintf('%-18s %-6s %-22s %-12s %-12s %-12s\n', 'caso', 'zeta', 'polos', 'sobreimp.', 't_pico [ms]', 't_asent [ms]');
X = cell(1,4);  P = zeros(2,4);
for q = 1:4
    R = Rs(q);
    A = [0 1/Cap; -1/L -R/L];
    [~, xs] = ode45(@(t,x) A*x + B*u, tt, [0;0], odeset('RelTol',1e-9,'AbsTol',1e-12));
    X{q} = xs;  vc = xs(:,1);
    lam = eig(A);  P(:,q) = lam;
    zeta = (R/2)*sqrt(Cap/L);
    Mp = max(vc)/u - 1;                                % sobreimpulso simulado (fraccion)
    [~, ip] = max(vc);  tp = tt(ip);
    ta = tt(find(abs(vc - u) > 0.02*u, 1, 'last') + 1);  % ultimo instante fuera de +-2 %
    if zeta < 1, Mp_f = exp(-pi*zeta/sqrt(1-zeta^2));  tp_f = pi/imag(lam(1));  ts_f = 4/abs(real(lam(1)));
        fprintf('%-18s %-6.3f %-22s %5.1f%% (f: %4.1f%%)  %5.1f (f: %4.1f)  %5.1f (f: %4.1f)\n', nombres{q}, zeta, sprintf('%.0f%+.0fj', real(lam(1)), imag(lam(1))), 100*Mp, 100*Mp_f, 1e3*tp, 1e3*tp_f, 1e3*ta, 1e3*ts_f);
    else
        fprintf('%-18s %-6.3f %-22s %5.1f%%             -            %5.1f\n', nombres{q}, zeta, sprintf('%.0f y %.0f', real(lam(1)), real(lam(2))), 100*Mp, 1e3*ta);
    end
end
fprintf('(f) = formula:  Mp = exp(-pi*zeta/sqrt(1-zeta^2)),  t_pico = pi/wd,  t_asent(2%%) ~ 4/|parte real|\n\n');

%% 3) El plano de fase: i contra vc, sin el tiempo. Desde varias condiciones iniciales (R = 20) todas van al mismo punto
R = 20;  A = [0 1/Cap; -1/L -R/L];
inicios = [0 0; 14 0; 0 0.3; 4 -0.2; 16 0.25];         % [vc0 i0]
fprintf('--- 3) Plano de fase (R = 20): punto de reposo = (%.1f V, %.1f A) ---\n', u, 0);
for q = 1:size(inicios,1)
    [~, xs] = ode45(@(t,x) A*x + B*u, tt, inicios(q,:)', odeset('RelTol',1e-9,'AbsTol',1e-12));
    fprintf('   inicio (%4.1f V, %5.2f A)  ->  fin (%.4f V, %.2e A)\n', inicios(q,1), inicios(q,2), xs(end,1), xs(end,2));
    PF{q} = xs;
end

%% 4) Cambio de R en pleno funcionamiento: ode45 NO debe integrar "a traves" de una discontinuidad -> dos llamadas
A1 = [0 1/Cap; -1/L -20/L];  A2 = [0 1/Cap; -1/L -5/L];
[ta_, xa_] = ode45(@(t,x) A1*x + B*10, [0 0.1],   [0;0],       odeset('RelTol',1e-9,'AbsTol',1e-12));
[tb_, xb_] = ode45(@(t,x) A2*x + B*5,  [0.1 0.3], xa_(end,:)', odeset('RelTol',1e-9,'AbsTol',1e-12));   % u pasa a 5 V y R a 5 ohm
fprintf('\n--- 4) Cambio en t = 0.1 s (R: 20 -> 5, u: 10 -> 5 V): se integra en dos tramos; estado final vc = %.3f V (esperado 5)\n', xb_(end,1));

%% Figura
figure('Position', [40 30 1150 800]);
subplot(2,2,1); hold on; grid on
for q = 1:4, plot(tt*1e3, X{q}(:,1), 'LineWidth', 2, 'Color', colores(q,:)); end
yline(u, 'k:'); xlim([0 150]); legend(nombres, 'Location', 'southeast');
xlabel('t (ms)'); ylabel('v_c (V)'); title('Respuesta al escalon segun R')

subplot(2,2,2); hold on; grid on
for q = 1:4, plot(real(P(:,q)), imag(P(:,q)), 'x', 'MarkerSize', 12, 'LineWidth', 2, 'Color', colores(q,:)); end
xline(0, 'k'); yline(0, 'k'); xlabel('parte real'); ylabel('parte imaginaria');
legend(nombres, 'Location', 'west'); title('Polos: R grande los acerca al eje real (sin oscilacion)')

subplot(2,2,3); hold on; grid on
for q = 1:4, plot(X{q}(:,1), X{q}(:,2), 'LineWidth', 1.8, 'Color', colores(q,:)); end
plot(u, 0, 'ko', 'MarkerFaceColor', 'k'); text(u+0.2, 0.02, 'reposo (10, 0)');
xlabel('v_c (V)'); ylabel('i (A)'); title('Plano de fase desde (0, 0): espirales (oscila) o curva directa')

subplot(2,2,4); hold on; grid on
for q = 1:size(inicios,1), plot(PF{q}(:,1), PF{q}(:,2), 'LineWidth', 1.4); plot(inicios(q,1), inicios(q,2), 'go', 'MarkerFaceColor', 'g'); end
plot(u, 0, 'ko', 'MarkerFaceColor', 'k', 'MarkerSize', 8);
xlabel('v_c (V)'); ylabel('i (A)'); title('R = 20: cualquier inicio llega al mismo punto (equilibrio estable)')
print(gcf, fullfile(carpeta,'figs','RLC_L2_simulacion_continua.png'), '-dpng', '-r110');

%% Figura 2: la envolvente que fijan los polos (R = 20)
figure('Position', [100 100 800 420]); hold on; grid on
R = 20; sg = R/(2*L); wd = sqrt(1/(L*Cap) - sg^2);
plot(tt*1e3, X{2}(:,1), 'b', 'LineWidth', 2);
plot(tt*1e3, u + u*exp(-sg*tt), 'r--', 'LineWidth', 1.3); plot(tt*1e3, u - u*exp(-sg*tt), 'r--', 'LineWidth', 1.3);
[~, ip] = max(X{2}(:,1)); plot(tt(ip)*1e3, X{2}(ip,1), 'ko', 'MarkerFaceColor', 'y', 'MarkerSize', 9);
yline(u*1.02, 'k:'); yline(u*0.98, 'k:'); xlim([0 120]); ylim([-2 22]);
legend('v_c(t)', 'envolvente 10 \pm 10 e^{-100 t}', '', 'pico', 'banda \pm2 %', 'Location', 'northeast');
xlabel('t (ms)'); ylabel('v_c (V)'); title('La parte real (-100) fija la envolvente; la imaginaria (188) fija la oscilacion')
print(gcf, fullfile(carpeta,'figs','RLC_L2_envolvente.png'), '-dpng', '-r110');
