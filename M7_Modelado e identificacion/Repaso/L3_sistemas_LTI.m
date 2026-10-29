%% Leccion 3 - Sistemas LTI: probar con numeros si un sistema es lineal, invariante, causal, sin memoria y estable
% Un "sistema" es una regla que convierte una entrada x[n] en una salida y[n].
% Se prueban 8 sistemas distintos con las mismas pruebas. Solo MATLAB base.

clear; clc; close all
rng(1);
n  = 0:59;                                   % instantes 0..59
d  = 5;                                      % retraso para la prueba de invariancia
tol = 1e-9;

sistemas = {
  'y = 2 x',                  @(x,n) 2*x;
  'y = x + 3',                @(x,n) x + 3;
  'y = n x',                  @(x,n) n.*x;
  'y = x^2',                  @(x,n) x.^2;
  'y[n] = x[n] + x[n-1]',     @(x,n) x + [0 x(1:end-1)];
  'y[n] = x[n+1]',            @(x,n) [x(2:end) 0];
  'y[n] = 0.5 y[n-1] + x[n]', @(x,n) filter(1, [1 -0.5], x);
  'y[n] = 1.1 y[n-1] + x[n]', @(x,n) filter(1, [1 -1.1], x)};

% dos entradas aleatorias que solo "viven" entre n = 10 y n = 40 (el resto es cero)
x1 = zeros(1,60);  x1(11:41) = randn(1,31);
x2 = zeros(1,60);  x2(11:41) = randn(1,31);
a = 2;  b = -3;

fprintf('%-26s %-8s %-10s %-8s %-12s %-8s\n', 'Sistema', 'Lineal', 'Invariante', 'Causal', 'Sin memoria', 'Estable');
for s = 1:size(sistemas,1)
    T = sistemas{s,2};

    % 1) LINEALIDAD: T(a x1 + b x2) debe ser igual a a T(x1) + b T(x2)
    lineal = max(abs(T(a*x1 + b*x2, n) - (a*T(x1,n) + b*T(x2,n)))) < tol;

    % 2) INVARIANCIA: retrasar la entrada d pasos = retrasar la salida d pasos
    xs  = [zeros(1,d) x1(1:end-d)];                  % entrada retrasada
    y_a = T(xs, n);                                  % salida de la entrada retrasada
    y_b = T(x1, n);  y_b = [zeros(1,d) y_b(1:end-d)];% salida retrasada
    zona = (d+2):(numel(n)-1);                       % se ignoran los bordes
    invariante = max(abs(y_a(zona) - y_b(zona))) < tol;

    % 3) CAUSALIDAD: si cambio la entrada solo del instante n0 en adelante, la salida ANTERIOR a n0 no debe cambiar
    n0 = 31;  x3 = x1;  x3(n0+1:end) = randn(1, numel(x3)-n0);
    yA = T(x1,n);  yB = T(x3,n);
    causal = max(abs(yA(1:n0) - yB(1:n0))) < tol;          % salidas de los instantes ANTERIORES al primero que cambio

    % 4) SIN MEMORIA: la salida en n0 solo depende de x[n0] (si cambio x en OTROS instantes, y[n0] no cambia)
    x4 = x1;  otros = [1:n0-1, n0+1:numel(x4)];  x4(otros) = randn(1, numel(otros));
    yC = T(x4,n);
    sin_mem = abs(yC(n0) - yA(n0)) < tol;

    % 5) ESTABILIDAD (BIBO): con una entrada acotada (todo 1), ¿la salida se mantiene acotada o sigue creciendo?
    nn = 0:199;  m200 = max(abs(T(ones(1,200), nn)));
    nn = 0:399;  m400 = max(abs(T(ones(1,400), nn)));
    estable = (m400/m200) < 1.5;

    si = {'NO', 'SI'};
    fprintf('%-26s %-8s %-10s %-8s %-12s %-8s\n', sistemas{s,1}, si{lineal+1}, si{invariante+1}, si{causal+1}, si{sin_mem+1}, si{estable+1});
end

%% Figura: cuatro pruebas visuales
figure('Position', [100 100 1000 700]);
T = sistemas{4,2};                            % y = x^2: NO es lineal
subplot(2,2,1); stem(n, T(x1+x2,n), 'filled'); hold on; stem(n, T(x1,n)+T(x2,n), 'r');
grid on; legend('T(x1+x2)', 'T(x1)+T(x2)'); title('Linealidad de y = x^2: NO coinciden');
T = sistemas{3,2};                            % y = n x: NO es invariante
xs = [zeros(1,d) x1(1:end-d)];  ya = T(xs,n);  yb = T(x1,n);  yb = [zeros(1,d) yb(1:end-d)];
subplot(2,2,2); stem(n, ya, 'filled'); hold on; stem(n, yb, 'r'); grid on;
legend('salida de la entrada retrasada', 'salida retrasada'); title('Invariancia de y = n x: NO coinciden');
subplot(2,2,3); semilogy(0:59, filter(1,[1 -0.5],ones(1,60)), 'b', 0:59, filter(1,[1 -1.1],ones(1,60)), 'r', 'LineWidth', 1.5); grid on
legend('0.5 (estable)', '1.1 (inestable)', 'Location', 'northwest'); title('Entrada acotada (todo 1): salida'); xlabel('n');
T = sistemas{6,2};  y0 = T(x1,n);  x3 = x1;  x3(32:end) = randn(1, numel(x3)-31);  y3 = T(x3,n);
subplot(2,2,4); stem(n, y0, 'filled'); hold on; stem(n, y3, 'r'); xlim([25 38]); grid on;
legend('original', 'cambiada desde n=31'); title('y[n] = x[n+1]: la salida CAMBIA ANTES (no causal)');
