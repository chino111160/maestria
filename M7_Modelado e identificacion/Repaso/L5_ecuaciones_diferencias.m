%% Leccion 5 - Ecuaciones en diferencias: la "receta" de un sistema discreto
% Una ecuacion en diferencias dice como calcular la salida de ahora con valores pasados:
%       y[n] = a1*y[n-1] + a2*y[n-2] + ... + b0*x[n] + b1*x[n-1] + ...
% Parte 1: resolver paso a paso (recursion)   Parte 2: resolver con una formula (raices)
% Parte 3: polos y estabilidad                 Parte 4: condiciones iniciales
% Parte 5: la valvula: recursion = convolucion
% Solo MATLAB base.

clear; clc; close all

%% PARTE 1: recursion a mano:  y[n] = 0.5*y[n-1] + x[n],  con x = escalon (todo 1) y reposo inicial y[-1] = 0
fprintf('PARTE 1: y[n] = 0.5 y[n-1] + x[n], entrada = escalon\n');
yprev = 0;  y1 = zeros(1,8);
for n = 0:7
    y1(n+1) = 0.5*yprev + 1;                 % se calcula UN valor con el anterior
    fprintf('   n = %d:  y = 0.5 * %.5f + 1 = %.5f\n', n, yprev, y1(n+1));
    yprev = y1(n+1);
end
fprintf('   formula cerrada 2(1 - 0.5^(n+1)):  %s\n', mat2str(2*(1 - 0.5.^((0:7)+1)), 5));
fprintf('   (la salida se acerca a 2 = 1/(1-0.5), la ganancia estatica)\n\n');

%% PARTE 2: segundo orden con formula:  y[n] - 0.75 y[n-1] + 0.125 y[n-2] = 2 x[n-1]   (Problema 5 de la Tarea 1)
%  Paso A: ecuacion caracteristica  z^2 - 0.75 z + 0.125 = 0  -> sus raices son los "modos" r^n
r = roots([1 -0.75 0.125]);
fprintf('PARTE 2: raices de z^2 - 0.75 z + 0.125 = %s\n', mat2str(sort(r)', 3));
%  Paso B: la respuesta al impulso es h[n] = c1*r1^n + c2*r2^n.  Con h[0] = 0 y h[1] = 2 se hallan c1 y c2:
%          c1 + c2 = 0,   c1*r1 + c2*r2 = 2
r = sort(r, 'descend');                      % r1 = 0.5, r2 = 0.25
c = [1 1; r(1) r(2)] \ [0; 2];
fprintf('   h[0] = 0 y h[1] = 2  ->  c1 = %.1f, c2 = %.1f   =>   h[n] = %.0f*(0.5^n - 0.25^n)\n', c(1), c(2), c(1));
n = 0:15;
h_formula = c(1)*r(1).^n + c(2)*r(2).^n;
h_recur = filter([0 2], [1 -0.75 0.125], [1 zeros(1,15)]);
fprintf('   formula vs recursion: diferencia maxima = %.1e\n\n', max(abs(h_formula - h_recur)));

%% PARTE 3: polos (raices) y estabilidad: estable si TODOS los polos estan DENTRO del circulo unidad (|p| < 1)
fprintf('PARTE 3: polos de varios sistemas (raices de z^n - a1 z^(n-1) - ... )\n');
lista = {
  'y[n] = 0.5 y[n-1]',              [1 -0.5];
  'y[n] = 1.1 y[n-1]',              [1 -1.1];
  'valvula (posicion), 1er orden',  [1 -0.93522];
  'valvula (posicion), 2do orden',  [1 -1.7699 0.7879];
  'motor DC (clase de observadores)', [1 -1.245 0.3448];
  'AR(2) de la Actividad 1',        [1 -0.898208 0.613929]};
fprintf('   %-34s %-26s %-8s %s\n', 'sistema', 'polos', '|p| max', 'estabilidad');
for i = 1:size(lista,1)
    p = roots(lista{i,2});
    fprintf('   %-34s %-26s %-8.4f %s\n', lista{i,1}, mat2str(p.', 3), max(abs(p)), ternario(max(abs(p)) < 1, 'estable', 'INESTABLE'));
end
fprintf('   Nota: el "|raiz| = 1.2763" de la Actividad 1 es de 1 - phi1 x - phi2 x^2 (variable x = 1/z): |polo| = 1/1.2763 = %.4f\n\n', 1/1.2763);

%% PARTE 4: condiciones iniciales: lo que la ecuacion "recuerda" de antes de empezar
fprintf('PARTE 4: y[n] = 0.9 y[n-1] + x[n], entrada cero, pero y[-1] = 5 (arranca "cargada")\n');
yprev = 5;  y4 = zeros(1,10);
for j = 0:9, y4(j+1) = 0.9*yprev;  yprev = y4(j+1); end
fprintf('   y[0..4] = %s   (= 5*0.9^(n+1): se apaga sola)\n\n', mat2str(y4(1:5), 4));

%% PARTE 5: la valvula: la recursion y la convolucion dan lo mismo
K = 0.2259;  tau = 8.522;  theta = 4.59;  Ts = 1;
a = exp(-Ts/tau);  d = round(theta/Ts);
N = 80;  du = zeros(1,N);  du(11:end) = 4;                 % salto de 4 V en n = 10
dy = zeros(1,N);                                           % recursion (receta):  dy[k+1] = a dy[k] + (1-a) K du[k-d]
for k = 1:N-1
    ud = 0;  if k-d >= 1, ud = du(k-d); end
    dy(k+1) = a*dy(k) + (1-a)*K*ud;
end
m = 0:N-1;  hv = zeros(1,N);  idx = m >= d+1;
hv(idx) = (1-a)*K*a.^(m(idx) - d - 1);                     % huella (bloque L4)
dyc = conv(du, hv);  dyc = dyc(1:N);
fprintf('PARTE 5: valvula (Miller): recursion vs convolucion: diferencia maxima = %.1e\n', max(abs(dy - dyc)));
fprintf('   la receta es: dy[k+1] = %.4f*dy[k] + %.4f*du[k-%d]   (a = e^(-Ts/tau), espera de %d pasos)\n', a, (1-a)*K, d, d);

%% Figura
figure('Position', [100 100 1000 700]);
subplot(2,2,1); stem(0:7, y1, 'filled'); hold on; plot(0:7, 2*(1 - 0.5.^((0:7)+1)), 'r--'); yline(2, ':'); grid on
legend('recursion', 'formula cerrada'); title('1: y[n] = 0.5 y[n-1] + x[n], escalon'); xlabel('n');
subplot(2,2,2); stem(n, h_recur, 'filled'); hold on; plot(n, c(1)*r(1).^n, 'b:'); plot(n, c(2)*r(2).^n, 'g:'); grid on
legend('h[n]', '8*0.5^n', '-8*0.25^n'); title('2: h = suma de dos "modos"'); xlabel('n');
subplot(2,2,3); th = linspace(0, 2*pi, 200); plot(cos(th), sin(th), 'k'); hold on; axis equal; grid on
cols = lines(size(lista,1));
for i = 1:size(lista,1), p = roots(lista{i,2}); plot(real(p), imag(p), 'x', 'Color', cols(i,:), 'MarkerSize', 9, 'LineWidth', 2); end
title('3: polos (x) y circulo unidad'); xlabel('parte real'); ylabel('parte imaginaria');
subplot(2,2,4); plot(0:N-1, dy, 'b', 0:N-1, dyc, 'r--', 'LineWidth', 1.4); grid on
legend('recursion', 'convolucion'); title('5: valvula: salto de 4 V'); xlabel('n [s]');

function s = ternario(cond, a, b)
if cond, s = a; else, s = b; end
end
