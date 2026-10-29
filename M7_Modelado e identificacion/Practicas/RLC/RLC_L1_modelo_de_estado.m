%% Leccion 1 (RLC) - Del circuito al modelo de estado
% Circuito serie: fuente u(t) -> resistencia R -> bobina L -> capacitor C.
% Leyes de cada elemento:   vR = R i      vL = L di/dt      i = C dvc/dt
% Ley de voltajes de Kirchhoff:  u = vR + vL + vc
% Estados:  x1 = vc (voltaje del capacitor),  x2 = i (corriente)  ->  dx/dt = A x + B u,   y = C x
% Solo MATLAB base.

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

R = 20;  L = 0.1;  Cap = 220e-6;  u = 10;       % ohm, H, F, V (escalon de 10 V desde t = 0)

%% 1) Las dos ecuaciones de primer orden (lo que se obtiene de las leyes de cada elemento)
%   dvc/dt = (1/C) i
%   di/dt  = (1/L) ( u - R i - vc )
A = [ 0      1/Cap ;
     -1/L   -R/L   ];
B = [ 0 ; 1/L ];
C = [ 1  0 ];
fprintf('A = [ %8.1f %8.1f ;  %8.1f %8.1f ]\n', A');
fprintf('B = [ %g ; %g ],  C = [ %g %g ]\n\n', B, C);

%% 2) Punto de reposo: dx/dt = 0  ->  A x + B u = 0
xr = -A \ (B*u);
fprintf('Reposo con u = %g V:  vc = %.3f V,  i = %.3g A   (el capacitor bloquea la corriente continua)\n', u, xr(1), xr(2));

%% 3) Autovalores (polos) y significado fisico
lam = eig(A);
wn   = 1/sqrt(L*Cap);                 % frecuencia natural sin amortiguar
zeta = (R/2)*sqrt(Cap/L);             % amortiguamiento
fprintf('Autovalores: %.1f %+.1fj  y  %.1f %+.1fj\n', real(lam(1)), imag(lam(1)), real(lam(2)), imag(lam(2)));
fprintf('   decaimiento: parte real = %.0f -> constante de tiempo 1/100 = %.0f ms\n', real(lam(1)), 1000/abs(real(lam(1))));
fprintf('   oscilacion:  parte imaginaria = %.1f rad/s = %.1f Hz (periodo %.0f ms)\n', abs(imag(lam(1))), abs(imag(lam(1)))/(2*pi), 1000*2*pi/abs(imag(lam(1))));
fprintf('   wn = %.1f rad/s,  zeta = %.3f  (zeta < 1: subamortiguado, oscila)\n\n', wn, zeta);

%% 4) Simular "a mano" (Euler): cada paso "x_nuevo = x + h*(A x + B u)"  -  asi se ve que el modelo es una regla de actualizacion
h = 2e-6;  tf = 0.1;  N = round(tf/h);
x = zeros(2, N+1);                                   % vc, i  (parte del reposo con todo en cero)
for k = 1:N
    x(:,k+1) = x(:,k) + h*(A*x(:,k) + B*u);
end
t = (0:N)*h;
vc = x(1,:);  i = x(2,:);

%% 5) Comprobacion 1: ode45 da lo mismo
[to, xo] = ode45(@(t,x) A*x + B*u, [0 tf], [0;0], odeset('RelTol',1e-9,'AbsTol',1e-12));
vc_o = interp1(to, xo(:,1), t, 'spline');
fprintf('Euler a mano contra ode45:  max |vc_Euler - vc_ode45| = %.2e V\n', max(abs(vc - vc_o)));

%% 6) Comprobacion 2: la ley de voltajes de Kirchhoff se cumple en todo instante
%  vR = R i,  vL = L di/dt (derivada numerica de la corriente simulada),  vc:  su suma debe ser u
vR = R*i;
vL = L*gradient(i, h);
suma = vR + vL + vc;
fprintf('Kirchhoff: max |vR + vL + vc - u| = %.2e V (ruido numerico de la derivada)\n', max(abs(suma(2:end-1) - u)));

%% 7) Comprobacion 3: energia.  E = 1/2 C vc^2 + 1/2 L i^2  (lo que "guardan" los dos elementos)
EC = 0.5*Cap*vc.^2;   EL = 0.5*L*i.^2;
fprintf('Energia final: capacitor = %.4f J (1/2 C u^2 = %.4f J), bobina = %.2e J\n', EC(end), 0.5*Cap*u^2, EL(end));
fprintf('Dos elementos que almacenan energia  ->  dos estados  ->  matriz A de 2x2.\n');

%% Figura
figure('Position', [60 60 1100 780]);
subplot(2,2,1)
yyaxis left;  plot(t*1e3, vc, 'b', 'LineWidth', 2); ylabel('v_c (V)');
yyaxis right; plot(t*1e3, i, 'r', 'LineWidth', 2);  ylabel('i (A)'); grid on
xlabel('t (ms)'); title('Los dos estados: v_c(t) y i(t)')

subplot(2,2,2)
plot(t*1e3, vR, 'LineWidth', 1.6); hold on; plot(t*1e3, vL, 'LineWidth', 1.6); plot(t*1e3, vc, 'LineWidth', 1.6);
plot(t*1e3, suma, 'k--', 'LineWidth', 1.6); grid on; ylim([-12 25])
legend('v_R = R i', 'v_L = L di/dt', 'v_c', 'suma = u', 'Location', 'northeast');
xlabel('t (ms)'); ylabel('V'); title('Kirchhoff: los tres voltajes suman siempre u = 10 V')

subplot(2,2,3)
plot(t*1e3, EC*1e3, 'b', 'LineWidth', 2); hold on; plot(t*1e3, EL*1e3, 'r', 'LineWidth', 2); grid on
legend('capacitor (1/2 C v_c^2)', 'bobina (1/2 L i^2)'); xlabel('t (ms)'); ylabel('energia (mJ)'); title('Energia almacenada: dos elementos, dos estados')

subplot(2,2,4)
plot(real(lam), imag(lam), 'x', 'MarkerSize', 12, 'LineWidth', 2); grid on; hold on; xline(0,'k'); yline(0,'k');
xlim([-150 20]); ylim([-250 250]); xlabel('parte real  (decaimiento)'); ylabel('parte imaginaria  (oscilacion)');
title('Autovalores de A (polos del circuito)')
print(gcf, fullfile(carpeta,'figs','RLC_L1_modelo_de_estado.png'), '-dpng', '-r110');
