%% Llevar el RLC de (0, 0) a (vc, i) = (8 V, 0.1 A) CONTROLANDO u(k)
%  Idea: el sistema es controlable, asi que existe una secuencia u(0), ..., u(N-1) que lleva el estado
%  desde x(0) = [0; 0] hasta x_f = [8; 0.1] en N pasos:
%        x(N) = G^N x(0) + [G^(N-1)H  ...  GH  H] * [u(0); ...; u(N-1)]  =  x_f
%  Con N > 2 hay infinitas soluciones; se escoge la de MINIMA ENERGIA (sum u^2 minima):
%        u = Cn' * (Cn*Cn')^-1 * x_f        con  Cn = [G^(N-1)H ... GH H]  (matriz de controlabilidad de N pasos)
%  Compromiso: llegar mas rapido (N pequeno) exige una u mucho mayor.
%  OJO: (8, 0.1) NO es un punto de reposo (en reposo i = 0), asi que el estado solo "pasa" por ahi en t_f.

clc; clear; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
R=20; L=0.1; Cap=220e-6;
A=[0 1/Cap; -1/L -R/L];   B=[0; 1/L];   C=[1 0];   D=0;
T=1e-4;
sys_d = c2d(ss(A,B,C,D),T);   G = sys_d.A;   H = sys_d.B;
xdes = [8; 0.1];          %estado deseado final
x0   = [0; 0];

%% Compromiso tiempo final - esfuerzo de control
tfs = [0.002 0.005 0.010 0.020 0.050];
fprintf('Compromiso (minima energia):   t_f [ms]   |u| max [V]\n');
for tf_ = tfs
    N_ = round(tf_/T);  Cn_ = zeros(2,N_);
    for j=0:N_-1, Cn_(:,j+1) = G^(N_-1-j)*H; end
    u_ = Cn_'*((Cn_*Cn_')\(xdes - G^N_*x0));
    fprintf('                               %7.0f     %8.1f\n', tf_*1e3, max(abs(u_)));
end
fprintf('\n');

%% Caso elegido
tf = 0.020;               %s: tiempo para llegar a (8, 0.1)   (pruebe 0.005, 0.01, 0.05)
N  = round(tf/T);
Cn = zeros(2,N);
for j=0:N-1, Cn(:,j+1) = G^(N-1-j)*H; end
u  = (Cn'*((Cn*Cn')\(xdes - G^N*x0))).';      %senal de control (fila)

%% Simulacion con el lazo de la hoja: x(:,k+1) = G x(:,k) + H u(k)
x = zeros(2,N+1);  x(:,1) = x0;
for k=1:N
    x(:,k+1) = G*x(:,k) + H*u(k);
end
t = (0:N)*T;   y = C*x;

fprintf('Caso t_f = %.0f ms (N = %d muestras)\n', tf*1e3, N);
fprintf('   estado final = (%.4f V, %.4f A)   error = %.1e\n', x(1,end), x(2,end), norm(x(:,end)-xdes));
fprintf('   u: inicial %.2f V, maxima %.2f V, minima %.2f V, final %.2f V\n', u(1), max(u), min(u), u(end));
fprintf('   energia sum(u^2)*T = %.3f V^2*s\n', sum(u.^2)*T);

%% Referencia: la "solucion facil" de antes (escalon de 7.597 V, termina en t* = 0.01174 s)
uesc = 7.5967;  tst = 0.011742;  ke = floor(tst/T);
xe = zeros(2,ke+1);
for k=1:ke, xe(:,k+1) = G*xe(:,k) + H*uesc; end

%% Graficas
figure('Position',[60 40 1050 780]);
subplot(2,2,1)
stairs(t(1:N), u, 'b', 'LineWidth', 2); hold on; yline(uesc,'k--'); grid on
legend('u(k) de minima energia','escalon constante (caso anterior)','Location','best');
xlabel('Tiempo (s)'); ylabel('u (V)'); title('Senal de control u')
subplot(2,2,2)
plot(t, y, 'LineWidth', 2); grid on; hold on; plot(t(end), 8, 'ro', 'MarkerFaceColor', 'r');
xlabel('Tiempo (s)'); ylabel('Voltaje (V)'); title('v_c(t) = x_1(t)')
subplot(2,2,3)
plot(t, x(2,:), 'r', 'LineWidth', 2); grid on; hold on; plot(t(end), 0.1, 'ro', 'MarkerFaceColor', 'r');
xlabel('Tiempo (s)'); ylabel('Corriente (A)'); title('i(t) = x_2(t)')
subplot(2,2,4)
plot(xe(1,:), xe(2,:), 'k--', 'LineWidth', 1.4); hold on
plot(x(1,:), x(2,:), '->', 'LineWidth', 2, 'MarkerIndices', 1:20:N+1); grid on
plot(x(1,end), x(2,end), 'ro', 'MarkerFaceColor', 'r', 'MarkerSize', 8)
text(x(1,end)+0.15, x(2,end), '(8, 0.1)', 'Color', 'r', 'FontWeight', 'bold')
legend('escalon constante','u de minima energia','Location','south');
xlabel('x_1(kT)=v_c(t)'); ylabel('x_2(kT)=i(t)'); title('Plano de fase')
print(gcf, fullfile(carpeta,'figs',sprintf('rlc_control_8_01_tf%g.png',tf*1e3)), '-dpng', '-r110');
