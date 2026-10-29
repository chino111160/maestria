%% Repaso M7 - Bloque A2: sistemas LTI (lineales e invariantes en el tiempo)
% Un sistema es una "caja": entra una senal x[n], sale otra y[n].
% Usamos la caja del Problema 5 del Assignment no. 1:
%       y[n] - 0.75 y[n-1] + 0.125 y[n-2] = 2 x[n-1]
% No necesita ningun toolbox.

clear; clc; close all

b = [0 2];                 % lo que multiplica a x[n], x[n-1]
a = [1 -0.75 0.125];       % lo que multiplica a y[n], y[n-1], y[n-2]
N = 30;  n = 0:N-1;

%% 1) La "huella" de la caja: respuesta a un golpe (impulso)
d = [1 zeros(1, N-1)];                 % x[0] = 1 y todo lo demas 0
h = filter(b, a, d);                   % respuesta al impulso h[n]
h_formula = 8*(0.5.^n - 0.25.^n);      % formula obtenida a mano
fprintf('1) h[n]: primeros valores = %s\n', mat2str(h(1:6), 4));
fprintf('   diferencia con la formula 8(0.5^n - 0.25^n): %.1e\n\n', max(abs(h - h_formula)));

%% 2) Convolucion: con h se puede calcular la salida para CUALQUIER entrada
x  = [1 2 0 -1 3 zeros(1, N-5)];       % una entrada cualquiera
y1 = filter(b, a, x);                  % salida resolviendo la ecuacion paso a paso
y2 = conv(x, h);  y2 = y2(1:N);        % salida con convolucion de x y h
fprintf('2) Ecuacion paso a paso vs. convolucion: diferencia max = %.1e\n\n', max(abs(y1 - y2)));

%% 3) Linealidad: la salida de una mezcla es la mezcla de las salidas
x1 = randn(1, N);  x2 = randn(1, N);
lin = filter(b, a, 2*x1 + 3*x2) - (2*filter(b, a, x1) + 3*filter(b, a, x2));
fprintf('3) Linealidad: diferencia max = %.1e\n', max(abs(lin)));

%% 4) Invariancia en el tiempo: si retraso la entrada, la salida se retrasa igual
M  = 60;  xl = [randn(1, 30) zeros(1, 30)];
yA = filter(b, a, xl);                          % salida original
yB = filter(b, a, [zeros(1, 5) xl(1:M-5)]);     % entrada retrasada 5 pasos
fprintf('4) Invariancia: diferencia max = %.1e\n\n', max(abs(yB(6:end) - yA(1:M-5))));

%% 5) Una sinusoide entra y sale... una sinusoide de la misma frecuencia
w0 = pi/4;  nn = 0:199;
xs = sin(w0*nn);
ys = filter(b, a, xs);
H  = polyval(fliplr(b), exp(-1i*w0)) / polyval(fliplr(a), exp(-1i*w0));   % respuesta en frecuencia
amp_medida = (max(ys(101:end)) - min(ys(101:end))) / 2;                   % ya en regimen permanente
fprintf('5) |H(w0)| = %.4f   fase = %.4f rad\n', abs(H), angle(H));
fprintf('   amplitud de la salida (medida) = %.4f\n', amp_medida);

%% Figura
figure('Position', [100 100 950 650]);
subplot(2,2,1); stem(n, h, 'filled'); grid on
title('h[n]: respuesta al impulso (la "huella")'); xlabel('n');
subplot(2,2,2); stem(n, x, 'b', 'filled'); hold on; stem(n, y1, 'r'); grid on
legend('entrada x[n]', 'salida y[n]'); title('Una entrada cualquiera y su salida'); xlabel('n');
subplot(2,2,3); plot(nn(1:60), xs(1:60), 'b', nn(1:60), ys(1:60), 'r', 'LineWidth', 1.5); grid on
legend('sin(w0 n)', 'salida'); title('Sinusoide: la salida es otra sinusoide'); xlabel('n');
subplot(2,2,4); plot(nn(101:160), xs(101:160), 'b', nn(101:160), ys(101:160), 'r', 'LineWidth', 1.5); grid on
legend('entrada', 'salida'); title(sprintf('En regimen permanente: amplitud x%.2f, desfase %.2f rad', abs(H), angle(H))); xlabel('n');
