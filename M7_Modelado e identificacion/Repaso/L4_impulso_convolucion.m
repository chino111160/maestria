%% Leccion 4 - Respuesta al impulso y convolucion
% Idea: en un sistema LTI, TODO su comportamiento cabe en una lista de numeros h[n] (su "huella"):
% la respuesta a un golpe unitario. Con h se calcula la salida para CUALQUIER entrada (convolucion).
% Solo MATLAB base.

clear; clc; close all

%% PARTE 1: cualquier senal es una suma de golpes (impulsos) desplazados y escalados
x = [2 1 3];                                  % x[0] = 2, x[1] = 1, x[2] = 3
N = 8;  d0 = zeros(1,N);  d0(1) = 1;          % impulso unitario: 1 en n = 0 y 0 en los demas
fprintf('PARTE 1: x = 2*delta[n] + 1*delta[n-1] + 3*delta[n-2]\n');
armada = 2*[1 0 0] + 1*[0 1 0] + 3*[0 0 1];
fprintf('   suma de impulsos = %s  (igual a x = %s)\n\n', mat2str(armada), mat2str(x));

%% PARTE 2: convolucion a mano (superposicion) y con conv()
h = [1 0.5 0.25];                             % la "huella" del sistema: h[0] = 1, h[1] = 0.5, h[2] = 0.25
fprintf('PARTE 2: h = %s (respuesta al impulso),  x = %s\n', mat2str(h), mat2str(x));
y = zeros(1, numel(x) + numel(h) - 1);
for k = 1:numel(x)                            % cada muestra de x produce una copia de h, escalada y retrasada
    copia = zeros(size(y));
    copia(k : k+numel(h)-1) = x(k) * h;
    fprintf('   x[%d] = %g  ->  copia de h escalada y retrasada %d pasos: %s\n', k-1, x(k), k-1, mat2str(copia, 4));
    y = y + copia;
end
fprintf('   suma de las copias  y = %s\n', mat2str(y, 4));
fprintf('   conv(x, h)          y = %s   (diferencia %.1e)\n\n', mat2str(conv(x, h), 4), max(abs(y - conv(x,h))));

%% PARTE 3: el sistema y[n] = 0.5 y[n-1] + x[n]:  su huella, su escalon y su ganancia
n = 0:19;
hh = filter(1, [1 -0.5], [1 zeros(1,19)]);    % respuesta al impulso (se le da un golpe)
s_cum = cumsum(hh);                           % respuesta al escalon = suma acumulada de h
s_fil = filter(1, [1 -0.5], ones(1,20));      % respuesta al escalon, directa
s_cer = 2*(1 - 0.5.^(n+1));                   % formula cerrada
fprintf('PARTE 3: h[n] = 0.5^n  (primeros: %s)\n', mat2str(hh(1:5), 4));
fprintf('   escalon por cumsum(h) vs filter vs formula 2(1-0.5^(n+1)): dif = %.1e, %.1e\n', ...
        max(abs(s_cum - s_fil)), max(abs(s_cum - s_cer)));
fprintf('   ganancia en regimen permanente = suma de h = %.4f  (teoria 1/(1-0.5) = 2)\n', sum(hh));
fprintf('   constante de tiempo = -1/ln(0.5) = %.2f pasos\n\n', -1/log(0.5));

%% PARTE 4: la suma de |h| decide la estabilidad
for a = [0.5 0.9 1.1]
    hk = a .^ (0:199);
    fprintf('PARTE 4: a = %.1f -> suma de |h| (200 terminos) = %.4g   %s\n', a, sum(abs(hk)), ...
            ternario(sum(abs(hk)) < 1e3, '(acotada: ESTABLE)', '(se dispara: INESTABLE)'));
end
fprintf('\n');

%% PARTE 5: con tu valvula: predecir el escalon de 2 V a 6 V CONVOLUCIONANDO con la huella del modelo FOPDT
ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Valve', 'valve_id_matlab', 'data', 'valveProp.csv');
M = readmatrix(ruta);  u = M(:,1);  q = M(:,2);
K = 0.2259;  tau = 8.522;  theta = 4.59;  Ts = 1;          % modelo de Miller (flujo), bloque A1
a_ = exp(-Ts/tau);  dly = round(theta/Ts);
m = 0:80;
hv = zeros(size(m));  idx = m >= dly+1;
hv(idx) = (1 - a_) * K * a_.^(m(idx) - dly - 1);           % huella de la valvula (en desviaciones)
cambios = find(diff(u) ~= 0) + 1;  k0 = cambios(3);        % tercer escalon: 2 V -> 6 V
du = zeros(numel(u),1);  du(k0:k0+80) = u(k0) - u(k0-1);   % salto de voltaje (4 V) desde k0
y0 = mean(q(k0-20:k0-1));
dy = conv(du, hv');  dy = dy(1:numel(u));                  % <- la convolucion
ypred = y0 + dy;
rr = k0-10 : k0+50;                                      % el siguiente cambio de voltaje llega a los 56 s: se evita
fit = 100*(1 - norm(q(rr) - ypred(rr)) / norm(q(rr) - mean(q(rr))));
fprintf('PARTE 5: valvula: suma de h = %.4f = K (ganancia) -> escalon de 4 V sube %.3f l/min\n', sum(hv), 4*sum(hv));
fprintf('   nivel inicial %.3f -> final predicho %.3f  (medido: %.3f)\n', y0, ypred(k0+50), mean(q(k0+40:k0+50)));
fprintf('   FIT de la prediccion por convolucion en la ventana del escalon = %.1f %%\n', fit);

%% Figura
figure('Position', [100 100 1000 700]);
subplot(2,2,1); stem(0:numel(y)-1, y, 'filled'); grid on; title('2: y = x * h  (convolucion, por superposicion)'); xlabel('n');
subplot(2,2,2); stem(n, hh, 'filled'); hold on; plot(n, s_cum, 'r.-'); grid on
legend('h[n] = 0.5^n (huella)', 'escalon = suma acumulada de h'); title('3: la huella y el escalon'); xlabel('n');
subplot(2,2,3); stem(m, hv, 'filled'); grid on; title('5: huella de la valvula (espera + subida suave)'); xlabel('n [s]');
subplot(2,2,4); plot(rr - k0, q(rr), 'k', rr - k0, ypred(rr), 'r--', 'LineWidth', 1.5); grid on
legend('medido', 'prediccion por convolucion'); title(sprintf('5: escalon 2 V -> 6 V, FIT = %.0f %%', fit)); xlabel('segundos desde el escalon');

function s = ternario(cond, a, b)
if cond, s = a; else, s = b; end
end
