%% Repaso M7 - Bloque A1: identificacion grafica de la valvula (version simple)
% Idea: la valvula es como la llave de una ducha. Se sube el voltaje de golpe (escalon)
% y se miran tres cosas de la curva del flujo:
%   K     = cuanto cambia la salida por cada voltio de entrada
%   theta = cuanto se espera antes de que empiece a subir
%   tau   = que tan lenta es la subida
% Metodo usado: Miller (tau = tiempo al 63.2 % de la subida, menos theta).
% No necesita ningun toolbox.

clear; clc; close all

%% 1) Cargar los datos (voltaje, flujo, posicion), una fila por segundo
aqui = fileparts(mfilename('fullpath'));
ruta = fullfile(aqui, '..', 'Practicas', 'Valve', 'valve_id_matlab', 'data', 'valveProp.csv');
M  = readmatrix(ruta);
u  = M(:,1);            % voltaje de control [V]  (la entrada)
q  = M(:,2);            % flujo de salida [l/min] (la respuesta)
Ts = 1;                 % un dato por segundo
t  = (0:numel(u)-1)' * Ts;

%% 2) Elegir el escalon: el tercer cambio de voltaje del registro (de 2 V a 6 V)
cambios = find(diff(u) ~= 0) + 1;      % posiciones donde el voltaje cambia
k0 = cambios(1);                       % inicio del escalon
k1 = cambios(2) - 1;                   % ultimo dato antes del siguiente cambio
u0 = u(k0-1);   u1 = u(k0);            % voltaje antes y despues
fprintf('Escalon de %g V a %g V, aplicado en t = %d s\n', u0, u1, t(k0-1));

%% 3) K: cuanto subio la salida dividido entre cuanto subio la entrada
y0   = mean(q(k0-10:k0-1));            % flujo "de antes" (promedio de 10 datos)
yinf = mean(q(k1-14:k1));              % flujo "de despues" (promedio de los ultimos 15)
K = (yinf - y0) / (u1 - u0);
fprintf('K = (%.4f - %.4f)/(%g - %g) = %.4f (l/min)/V\n', yinf, y0, u1, u0, K);

%% 4) Suavizar la curva (el flujo medido tiene ruido)
qs = movmean(q, 9);                    % promedio movil de 9 datos

%% 5) theta: tangente en el punto donde la curva sube mas rapido
rango = k0 : k0+30;                    % solo miramos los 30 s despues del escalon
pend  = diff(qs) / Ts;                 % pendiente en cada instante
[pmax, i] = max(pend(rango));          % pendiente maxima
k_infl = rango(i);                     % instante del punto de inflexion
% la tangente corta la linea de y0 en...
t_corte = t(k_infl) - (qs(k_infl) - y0) / pmax;
theta = t_corte - t(k0-1);             % tiempo muerto [s]

%% 6) tau (Miller): momento en que la curva llega al 63.2 % de su subida
nivel = y0 + 0.632 * (yinf - y0);
j = find(qs(k0:end) >= nivel, 1) + k0 - 1;      % primer dato que lo supera
t632 = t(j) - t(k0-1);                 % tiempo desde el escalon [s]
tau = t632 - theta;
fprintf('theta = %.2f s,  t(63.2%%) = %.2f s,  tau = %.2f s\n', theta, t632, tau);
fprintf('Modelo:  G(s) = %.4f * exp(-%.2f s) / (%.2f s + 1)\n', K, theta, tau);

%% 7) Simular el modelo con el mismo voltaje y compararlo con lo medido
a = exp(-Ts/tau);                      % "memoria" de la valvula en cada segundo
d = round(theta/Ts);                   % espera, en numero de datos
yh = zeros(size(q));  yh(1:k0-1) = y0;
for k = k0-1 : numel(q)-1
    ud = u(max(k-d, 1));               % voltaje de hace d segundos
    yh(k+1) = a*yh(k) + (1-a)*(y0 + K*(ud - u0));
end

figure('Position', [100 100 900 600]);
rr = k0-10 : k1;
subplot(3,1,1:2); hold on; grid on
plot(t(rr)-t(k0-1), q(rr),  'Color', [0.7 0.7 0.7], 'LineWidth', 1);
plot(t(rr)-t(k0-1), qs(rr), 'b', 'LineWidth', 2);
plot(t(rr)-t(k0-1), yh(rr), 'r--', 'LineWidth', 2);
yline(y0, ':k'); yline(yinf, ':k');
legend('medido', 'suavizado', 'modelo (K, theta, tau)', 'Location', 'southeast');
ylabel('Flujo [l/min]'); title('La valvula como una "ducha": espera, sube, se estabiliza');
subplot(3,1,3); stairs(t(rr)-t(k0-1), u(rr), 'k', 'LineWidth', 1.5); grid on
ylabel('Voltaje [V]'); xlabel('Tiempo desde el escalon [s]');
