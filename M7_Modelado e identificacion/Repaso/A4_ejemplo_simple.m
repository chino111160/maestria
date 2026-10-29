%% Repaso M7 - Bloque A4: minimos cuadrados (Activity no. 2)
% Idea: dados unos puntos, encontrar la curva de una familia (recta, parabola, ...)
% que quede "lo mas cerca posible" de todos a la vez. Se mide la cercania con la
% suma de los errores al cuadrado, y se resuelve con UNA operacion:  theta = Phi \ y
% No necesita ningun toolbox ni archivos de datos.

clear; clc; close all

%% PARTE 1: un ejemplo tan pequeno que se puede hacer a mano (4 puntos, una recta)
x = [1 2 3 4]';
y = [2 3 5 4]';
Phi = [ones(4,1), x];              % cada fila: [1  x]  ->  y = theta0*1 + theta1*x
theta = Phi \ y;                   % minimos cuadrados
yh = Phi * theta;
e  = y - yh;
fprintf('PARTE 1: recta y = %.2f + %.2f x\n', theta(1), theta(2));
fprintf('  predicciones = %s\n', mat2str(yh', 3));
fprintf('  errores      = %s\n', mat2str(e', 3));
fprintf('  suma de errores al cuadrado J = %.2f\n', sum(e.^2));
otras = [1 1; 2 0.5; 1.5 0.7];     % tres rectas "al ojo" para comparar
for i = 1:size(otras,1)
    ei = y - Phi*otras(i,:)';
    fprintf('  recta %.1f + %.1f x -> J = %.2f  (mayor)\n', otras(i,1), otras(i,2), sum(ei.^2));
end

%% PARTE 2: la actividad: aproximar tan() con un polinomio
N  = 100;
u0 = linspace(0, 1, N)';
y0 = tan(u0 * 0.9 * pi/2);                 % la funcion "real" (la valvula desconocida)

ns = [2 3 5];
figure('Position', [100 100 1000 380]);
fprintf('\nPARTE 2: ajuste polinomial de y0 = tan(u0*0.9*pi/2)\n');
for i = 1:numel(ns)
    n = ns(i);
    Phi = u0 .^ (0:n);                     % columnas: 1, u0, u0^2, ... u0^n
    theta = Phi \ y0;                      % <- minimos cuadrados
    yh = Phi * theta;
    ecm = mean((y0 - yh).^2);              % error cuadratico medio
    fprintf('  n = %d: theta = %s   ECM = %.5f\n', n, mat2str(theta', 4), ecm);
    subplot(1, 3, i); plot(u0, y0, 'b', u0, yh, 'r--', 'LineWidth', 1.8); grid on
    title(sprintf('grado n = %d (ECM = %.4f)', n, ecm)); xlabel('u_0');
    if i == 1, legend('real', 'polinomio', 'Location', 'northwest'); end
end

%% PARTE 3: ¿mas grados = mejor ajuste? (barrido n = 1..8)
fprintf('\nPARTE 3: ECM segun el grado\n');
for n = 1:8
    Phi = u0 .^ (0:n);
    ecm = mean((y0 - Phi*(Phi \ y0)).^2);
    fprintf('  n = %d -> ECM = %.6f\n', n, ecm);
end
