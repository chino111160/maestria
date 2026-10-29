%% Cuarto de vehiculo (suspension) con una fuerza de actuador f_a entre las dos masas
% Masa de carroceria MA (posicion XA), masa de rueda MB (posicion XB), resorte K1 y amortiguador b entre
% ambas, resorte K2 (neumatico) entre la rueda y el camino r.
% Estados: x1 = XA, x2 = dXA/dt, x3 = XB, x4 = dXB/dt.   Entradas: r (camino) y fa (actuador).
% Convencion: fa > 0 EMPUJA a MA hacia arriba y a MB hacia abajo (accion y reaccion).
% Los parametros son de EJEMPLO (los apuntes solo traen simbolos). Solo MATLAB base.

clear; clc; close all
MA = 250;  MB = 40;  K1 = 16000;  K2 = 160000;  b = 1000;       % kg, kg, N/m, N/m, N*s/m

%% Ecuaciones (segunda ley de Newton, suma de fuerzas = masa x aceleracion)
%  MA * d2XA = -K1 (XA - XB) - b (dXA - dXB) + fa
%  MB * d2XB = +K1 (XA - XB) + b (dXA - dXB) - K2 (XB - r) - fa

A  = [ 0        1       0               0;
      -K1/MA   -b/MA    K1/MA           b/MA;
       0        0       0               1;
       K1/MB    b/MB   -(K1+K2)/MB     -b/MB];
Br = [0; 0; 0; K2/MB];                     % columna de la entrada r (camino)
Bf = [0; 1/MA; 0; -1/MB];                  % columna NUEVA: la fuerza del actuador fa
B  = [Br Bf];                              % B ahora tiene 2 columnas (dos entradas)
C  = [1 0 0 0; 0 0 1 0];                   % salidas: XA y XB
D  = zeros(2,2);

fprintf('A =\n'); disp(A)
fprintf('B = [Br  Bf] =\n'); disp(B)

%% 1) Estabilidad: depende solo de A (el actuador en lazo abierto no la cambia)
lam = eig(A);
fprintf('Autovalores de A:\n'); disp(lam)
fprintf('   parte real maxima = %.2f  -> %s\n', max(real(lam)), ternario(max(real(lam)) < 0, 'ESTABLE', 'INESTABLE'));
w_osc = sort(unique(round(abs(imag(lam)), 6)));  w_osc = w_osc(w_osc > 0);      % frecuencias de oscilacion (rad/s)
fprintf('   frecuencia de la carroceria ~ %.2f Hz, de la rueda ~ %.1f Hz\n\n', w_osc(1)/(2*pi), w_osc(end)/(2*pi));

%% 2) Comprobacion de signos: si la fila 4 tuviera los signos contrarios, el sistema seria inestable
A_mal = A;  A_mal(4,:) = -A(4,:);
lm = eig(A_mal);
fprintf('Con la fila 4 de A con signos contrarios: parte real maxima = %.1f -> %s\n', max(real(lm)), ternario(max(real(lm)) < 0, 'estable', 'INESTABLE'));
fprintf('   (una suspension pasiva, hecha solo de resortes y amortiguadores, debe ser estable)\n\n');

%% 3) Ganancia en continua G(0) = -C A^-1 B  (efecto de cada entrada constante sobre [XA; XB])
G0 = -C * (A \ B);
fprintf('Ganancia estatica  G(0) = -C*inv(A)*B:\n'); disp(G0)
fprintf('   columna r : [XA; XB] = [%.3f; %.3f]  -> con el camino elevado r, todo sube r (la suspension se asienta)\n', G0(1,1), G0(2,1));
fprintf('   columna fa: [XA; XB] = [%.3e; %.3e]  -> fa constante comprime K1: XA = fa/K1 = %.3e, XB = 0\n\n', G0(1,2), G0(2,2), 1/K1);

%% 4) Simulacion exacta (discretizacion con expm): escalon de fa = 100 N y escalon de camino r = 5 cm
Ts = 0.001;  t = (0:Ts:8)';
Ad = expm(A*Ts);  Bd = A \ (Ad - eye(4)) * B;
x = zeros(4,1);  Yf = zeros(numel(t),2);  Yr = zeros(numel(t),2);
for k = 1:numel(t), Yf(k,:) = (C*x)';  x = Ad*x + Bd*[0; 100]; end
x = zeros(4,1);
for k = 1:numel(t), Yr(k,:) = (C*x)';  x = Ad*x + Bd*[0.05; 0]; end
fprintf('Escalon fa = 100 N:  XA final = %.5f m (teoria fa/K1 = %.5f),  XB final = %.2e m\n', Yf(end,1), 100/K1, Yf(end,2));
fprintf('                     pico de XA = %.5f m  (sobreimpulso %.0f %%)\n', max(Yf(:,1)), 100*(max(Yf(:,1))/Yf(end,1) - 1));
fprintf('Escalon camino r = 0.05 m:  XA final = %.4f, XB final = %.4f;  pico de XA = %.4f m (sobreimpulso %.0f %%)\n', ...
        Yr(end,1), Yr(end,2), max(Yr(:,1)), 100*(max(Yr(:,1))/Yr(end,1) - 1));

%% Figura
figure('Position', [100 100 950 420]);
subplot(1,2,1); plot(t, Yf(:,1), t, Yf(:,2), 'LineWidth', 1.4); grid on; legend('X_A (carroceria)', 'X_B (rueda)');
xlabel('t [s]'); ylabel('desplazamiento [m]'); title('Escalon de fuerza del actuador f_a = 100 N');
subplot(1,2,2); plot(t, Yr(:,1), t, Yr(:,2), 'LineWidth', 1.4); grid on; legend('X_A (carroceria)', 'X_B (rueda)');
xlabel('t [s]'); title('Escalon del camino r = 5 cm');

function s = ternario(cond, a, b)
if cond, s = a; else, s = b; end
end
