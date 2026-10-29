%% Repaso de la Tarea 1 de ENOVA (Assignment no. 1) - Problema 3: propiedades de sistemas
% (1) estable, (2) causal, (3) lineal, (4) invariante en el tiempo, (5) sin memoria.
%   (a) T(x[n]) = g[n] * x[n]        con g[n] dado   -> se prueba con tres g[n] distintas
%   (b) T(x[n]) = x[n] + 3 u[n+1]    con u[n] el escalon unitario (u[n] = 1 para n >= 0, 0 si n < 0)
% Cada propiedad se PRUEBA con numeros, como en la Leccion 3. Solo MATLAB base.

clear; clc; close all
rng(3);
n   = -10:59;                                  % incluye n = -10..-1 para ver el escalon u[n+1] (empieza en n = -1)
ust = @(m) double(m >= 0);                     % escalon unitario u[m]

sistemas = {
  '(a) g[n] = cos(0.3 n)  (acotada)',  @(x,n) cos(0.3*n).*x;
  '(a) g[n] = n           (no acotada)', @(x,n) n.*x;
  '(a) g[n] = 2           (constante)', @(x,n) 2*x;
  '(b) x[n] + 3 u[n+1]',               @(x,n) x + 3*ust(n+1)};

% entradas aleatorias que solo "viven" entre n = 0 y n = 30
x1 = zeros(size(n));  x1(n>=0 & n<=30) = randn(1,31);
x2 = zeros(size(n));  x2(n>=0 & n<=30) = randn(1,31);
a = 2;  b = -3;  d = 5;  tol = 1e-9;
si = {'NO','SI'};

fprintf('%-34s %-8s %-8s %-10s %-12s %-8s\n', 'Sistema', 'Lineal', 'Causal', 'Invariante', 'Sin memoria', 'Estable');
for s = 1:size(sistemas,1)
    T = sistemas{s,2};

    % LINEALIDAD: T(a x1 + b x2) = a T(x1) + b T(x2)   (incluye que T(0) = 0)
    lineal = max(abs(T(a*x1 + b*x2, n) - (a*T(x1,n) + b*T(x2,n)))) < tol;

    % INVARIANCIA: retrasar la entrada d pasos = retrasar la salida d pasos
    xs  = [zeros(1,d) x1(1:end-d)];
    ya  = T(xs, n);                                   % salida de la entrada retrasada
    yb  = T(x1, n);  yb = [zeros(1,d) yb(1:end-d)];   % salida original retrasada
    zona = (d+1):numel(n);
    % para (b) el escalon ya valia 3 antes de n = -1; se compara solo donde ambos lados estan definidos
    inv = max(abs(ya(zona) - [yb(zona)])) < tol;
    if s == 4, yb2 = T(x1,n); yb2 = [yb2(1)*ones(1,d) yb2(1:end-d)]; inv = max(abs(ya(zona) - yb2(zona))) < tol; end

    % CAUSALIDAD: si cambio la entrada solo desde n0, la salida ANTERIOR a n0 no cambia
    i0 = find(n == 20);
    x3 = x1;  x3(i0+1:end) = randn(1, numel(x3)-i0);
    yA = T(x1,n);  yB = T(x3,n);
    causal = max(abs(yA(1:i0) - yB(1:i0))) < tol;

    % SIN MEMORIA: y[n0] depende solo de x[n0]
    x4 = x1;  otros = [1:i0-1, i0+1:numel(x4)];  x4(otros) = randn(1, numel(otros));
    yC = T(x4,n);
    sin_mem = abs(yC(i0) - yA(i0)) < tol;

    % ESTABILIDAD (BIBO): entrada acotada (todo 1) y ver si la salida se queda acotada
    n200 = 0:199;  m200 = max(abs(T(ones(size(n200)), n200)));
    n400 = 0:399;  m400 = max(abs(T(ones(size(n400)), n400)));
    estable = (m400/m200) < 1.5;

    fprintf('%-34s %-8s %-8s %-10s %-12s %-8s\n', sistemas{s,1}, si{lineal+1}, si{causal+1}, si{inv+1}, si{sin_mem+1}, si{estable+1});
end

% el dato clave de (b): con entrada CERO la salida no es cero
Tb = sistemas{4,2};
y0 = Tb(zeros(size(n)), n);
fprintf('\n(b) con x = 0:  y[n] = 3 u[n+1]  ->  y[-2] = %g, y[-1] = %g, y[0] = %g  (T(0) ~= 0: no es lineal)\n', y0(n==-2), y0(n==-1), y0(n==0));
% y el dato clave de (a) con g = n: entrada acotada, salida que crece sin limite
Tg = sistemas{2,2};
fprintf('(a) g[n] = n con x = 1:  y[10] = %g,  y[100] = %g,  y[300] = %g  (acotada la entrada, no la salida)\n', Tg(1,10), Tg(1,100), Tg(1,300));

%% Figura
figure('Position', [80 60 1100 750]);
Ta = sistemas{1,2};
subplot(2,2,1); stem(n, Ta(a*x1+b*x2,n), 'filled'); hold on; stem(n, a*Ta(x1,n)+b*Ta(x2,n), 'r'); grid on; xlim([-2 35])
legend('T(a x_1 + b x_2)','a T(x_1) + b T(x_2)'); title('(a) g = cos(0.3n): LINEAL (coinciden)'); xlabel('n');

xs = [zeros(1,d) x1(1:end-d)];  ya = Ta(xs,n);  yb = Ta(x1,n);  yb = [zeros(1,d) yb(1:end-d)];
subplot(2,2,2); stem(n, ya, 'filled'); hold on; stem(n, yb, 'r'); grid on; xlim([-2 40]);
legend('salida de la entrada retrasada','salida retrasada'); title('(a) g = cos(0.3n): NO invariante (no coinciden)'); xlabel('n');

subplot(2,2,3); stairs(n, y0, 'b', 'LineWidth', 2); grid on; ylim([-1 4]); hold on; plot(n, zeros(size(n)), 'k:');
title('(b) con entrada CERO la salida es 3 u[n+1] (no es cero)'); xlabel('n'); ylabel('y[n]');

nn = 0:100;
subplot(2,2,4); plot(nn, Tg(ones(size(nn)),nn), 'r', 'LineWidth', 2); hold on; plot(nn, Ta(ones(size(nn)),nn), 'b', 'LineWidth', 2); grid on
legend('g = n (no acotada): sale ilimitada','g = cos(0.3n): se queda acotada','Location','northwest'); title('Estabilidad: entrada x = 1 (acotada)'); xlabel('n');
print(gcf, fullfile(fileparts(mfilename('fullpath')), 'Tarea1_P3.png'), '-dpng', '-r110');
