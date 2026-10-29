%% Repaso M7 - Articulo de Minchala (2010): minimos cuadrados RECURSIVOS con factor de olvido
% Reproduce la idea de las figuras 7-10 del articulo "Id_Min_cuadrados_recursivo.pdf":
%   - Una planta de segundo orden que CAMBIA dos veces (765 muestras, 3 tramos de 255).
%   - Excitacion: secuencia PRBS (pulsos binarios que parecen ruido).
%   - Estimador RLS que sigue los 4 parametros [a1 a2 b1 b2] del modelo
%         y(k) = a1 y(k-1) + a2 y(k-2) + b1 u(k-1) + b2 u(k-2)
%   - Se compara un factor de olvido pequeno (0.1) con uno cercano a 1 (0.98).
% Misma recursion que choi3 simulaciones/minimos_recursivos.m (la gamma de ese codigo es el lambda del articulo).
% Solo necesita MATLAB base.

clear; clc; close all

%% 1) La senal de entrada: PRBS de 63 muestras (archivo data.txt), repetida y cortada a 255
datos = load(fullfile(fileparts(mfilename('fullpath')), '..', 'choi3 simulaciones', 'data.txt'));
prbs = datos(:,1)';                         % 63 valores de -1 / +1
R    = repmat(prbs, 1, 5);  R = R(1:255);   % 255 muestras
Rt   = [R R R];                             % la misma PRBS en cada tramo (765 muestras)

%% 2) Tres plantas (una por tramo): cada una es y(k) = a1 y(k-1) + a2 y(k-2) + b1 u(k-1) + b2 u(k-2)
%    numerador [0 b1 b2], denominador [1 -a1 -a2]
G = {[0 0.6806 0.4834],  [1 -0.7859  0.3679];    % planta 1
     [0 0.2642 0.1353],  [1 -0.7358  0.1353];    % planta 2
     [0 0.9986 0.8300],  [1  0.2222  0.6065]};   % planta 3
y = [];  theta_real = zeros(3, 4);
for s = 1:3
    y = [y, filter(G{s,1}, G{s,2}, R)];                      % respuesta de cada planta a la PRBS
    theta_real(s,:) = [-G{s,2}(2), -G{s,2}(3), G{s,1}(2), G{s,1}(3)];
end
u = Rt;
fprintf('Parametros verdaderos [a1 a2 b1 b2]:\n'); disp(theta_real)

%% 3) RLS con factor de olvido (misma recursion del codigo del curso)
N = 10;                                     % primeras muestras para la estimacion inicial por lotes
lambdas = [0.1 0.98];
TH = cell(1, numel(lambdas));
for i = 1:numel(lambdas)
    TH{i} = rls_articulo(y, u, lambdas(i), N);
end

%% 4) ¿Cuanto tarda en seguir el cambio de planta (muestra 256) y cuanto se "pasa"?
fprintf('\nTras el cambio a la planta 2 (muestra 256):\n');
fprintf('  lambda   muestras para quedar a +-0.05   maximo |theta| en 30 pasos (sobreimpulso)\n');
for i = 1:numel(lambdas)
    k0 = 256 - N;                                          % columna de TH que corresponde a la muestra 256
    err = max(abs(TH{i}(:, k0:end) - theta_real(2,:)'), [], 1);
    n_conv = find(err < 0.05, 1) - 1;
    pico = max(max(abs(TH{i}(:, k0:k0+30))));
    fprintf('  %.2f     %4d                           %.2f\n', lambdas(i), n_conv, pico);
end
fprintf('(los parametros verdaderos de la planta 2 no pasan de 0.74: lo que sobre es sobreimpulso)\n');

%% 5) Figura: los 4 parametros estimados, para cada lambda
k = (N+1):765;
true_k = repelem(theta_real, 255, 1)';                     % 4 x 765: valor verdadero en cada muestra
colores = {'b', [0.11 0.48 0.26], 'r', [0.04 0.72 0.72]};
nombres = {'a1', 'a2', 'b1', 'b2'};
figure('Position', [100 100 1000 650]);
for i = 1:numel(lambdas)
    subplot(2,1,i); hold on; grid on
    for p = 1:4
        plot(k, TH{i}(p,:), 'Color', colores{p}, 'LineWidth', 1.3);
    end
    for p = 1:4
        plot(1:765, true_k(p,:), '--', 'Color', colores{p}, 'LineWidth', 0.8, 'HandleVisibility', 'off');
    end
    xline(255, ':k'); xline(510, ':k'); ylim([-1 1.5]);
    legend(nombres, 'Location', 'northeast', 'Orientation', 'horizontal');
    title(sprintf('Factor de olvido \\lambda = %.2f  (lineas punteadas: valores verdaderos)', lambdas(i)));
    xlabel('muestra k'); ylabel('parametro');
end

%% ---------------------- funcion local ----------------------------------
function TH = rls_articulo(y, u, gama, N)
na = 2;  nb = 2;  nm = 2;  a = 1 - gama;
% (a) estimacion inicial por lotes ponderados con las primeras N muestras
idx   = (nm+1):N;
Psi   = [y(idx-1)', y(idx-2)', u(idx-1)', u(idx-2)'];      % filas: [y(k-1) y(k-2) u(k-1) u(k-2)]
Y     = y(idx)';
W     = diag(a * gama .^ (N - idx));                       % pesos: mas peso a lo reciente
theta = (Psi' * W * Psi) \ (Psi' * W * Y);
% (b) recursion para k = N+1 ... fin
P  = 1000 * eye(na + nb);
TH = zeros(na + nb, numel(y) - N);
for k = N+1 : numel(y)
    psi = [y(k-1); y(k-2); u(k-1); u(k-2)];
    c   = 1/a + psi' * (P/gama) * psi;
    L   = (1/(gama*c)) * P * psi;                          % ganancia de correccion
    theta = theta + L * (y(k) - psi' * theta);             % nuevo = viejo + ganancia * error de prediccion
    P   = (eye(na+nb) - L*psi') * P / gama;
    TH(:, k-N) = theta;
end
end
