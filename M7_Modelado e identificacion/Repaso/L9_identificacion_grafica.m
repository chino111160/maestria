%% Leccion 9 - Identificacion grafica: el modelo de primer orden con tiempo muerto (FOPDT)
%       G(s) = K * exp(-theta*s) / (tau*s + 1)       K = ganancia, theta = espera, tau = lentitud
% Parte 1: un FOPDT "perfecto": de donde salen el 63.2 % y el 28.3 %, y los 3 metodos lo recuperan exacto
% Parte 2: un sistema que NO es FOPDT (como casi todos): los 3 metodos dan resultados distintos
% Parte 3: efecto del ruido en cada metodo (500 repeticiones)
% Parte 4: tu valvula real
% Solo MATLAB base.

clear; clc; close all
rng(1);

%% PARTE 1: un FOPDT perfecto con K = 2, tau = 5 s, theta = 3 s (escalon unitario en t = 0)
K = 2;  tau = 5;  theta = 3;
t = (0:0.05:60)';
y_id = K * (1 - exp(-(t - theta)/tau)) .* (t >= theta);                % respuesta al escalon, formula exacta
fprintf('PARTE 1: FOPDT con K = %g, tau = %g s, theta = %g s\n', K, tau, theta);
fprintf('   en t = theta + tau = %g s la respuesta vale %.4f*K  (1 - e^-1 = %.4f)\n', theta+tau, interp1(t, y_id, theta+tau)/K, 1 - exp(-1));
fprintf('   en t = theta + tau/3 = %.3f s vale %.4f*K  (1 - e^-1/3 = %.4f)\n', theta+tau/3, interp1(t, y_id, theta+tau/3)/K, 1 - exp(-1/3));
m_id = ident3(t, y_id, 1, 1);
fprintf('   los tres metodos sobre la curva perfecta:\n');
imprimir(m_id);
fprintf('   (con tau y theta reales %g y %g, los tres aciertan: aqui la teoria coincide con el modelo)\n\n', tau, theta);

%% PARTE 2: un sistema de segundo orden, suave y en forma de "S": G = 1/((6 s + 1)(3 s + 1))
t1 = 6;  t2 = 3;  K2 = 1;
y2 = K2 * (1 - (t1*exp(-t/t1) - t2*exp(-t/t2)) / (t1 - t2));
m2 = ident3(t, y2, 1, 1);
fprintf('PARTE 2: sistema de segundo orden (K = 1, constantes 6 s y 3 s), que NO es un FOPDT\n');
fprintf('   %-16s %-7s %-8s %-8s %s\n', 'metodo', 'K', 'tau', 'theta', 'FIT frente a la curva real');
nombres = {'Miller', 'Analitico', 'Ziegler-Nichols'};
campos  = {'miller', 'analitico', 'zn'};
for i = 1:3
    mm = m2.(campos{i});
    ym = mm.K * (1 - exp(-(t - mm.theta)/mm.tau)) .* (t >= mm.theta);
    fit_i = 100*(1 - norm(y2 - ym)/norm(y2 - mean(y2)));
    fprintf('   %-16s %-7.3f %-8.3f %-8.3f %.1f %%\n', nombres{i}, mm.K, mm.tau, mm.theta, fit_i);
    Ym{i} = ym;
end
fprintf('   (ninguno es perfecto: un FOPDT solo aproxima una "S" suave; Ziegler-Nichols suele quedar mas lejos)\n\n');

%% PARTE 3: ruido de medicion (Ts = 0.5 s, como la valvula) -> ¿que tan variable es cada metodo?
tm = (0:0.5:60)';
y2m = K2 * (1 - (t1*exp(-tm/t1) - t2*exp(-tm/t2)) / (t1 - t2));
R = 500;  sigma = 0.02;  est = zeros(R, 3);  esth = zeros(R, 3);
for r = 1:R
    mr = ident3(tm, y2m + sigma*randn(size(tm)), 1, 9);                % suavizado de 9 muestras
    for i = 1:3, est(r,i) = mr.(campos{i}).tau;  esth(r,i) = mr.(campos{i}).theta; end
end
fprintf('PARTE 3: ruido de desviacion %.2f (2 %% de la subida), %d repeticiones\n', sigma, R);
fprintf('   %-16s %-22s %s\n', 'metodo', 'tau (media +- desv.)', 'theta (media +- desv.)');
for i = 1:3
    fprintf('   %-16s %6.2f +- %-12.2f %6.2f +- %.2f\n', nombres{i}, mean(est(:,i)), std(est(:,i)), mean(esth(:,i)), std(esth(:,i)));
end
fprintf('\n');

%% PARTE 4: tu valvula real (flujo, tercer escalon: 2 V -> 6 V)
ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Valve', 'valve_id_matlab', 'data', 'valveProp.csv');
M = readmatrix(ruta);  u = M(:,1);  q = M(:,2);
cambios = find(diff(u) ~= 0) + 1;  k0 = cambios(3);  k1 = cambios(4) - 1;
tv = (0:(k1-(k0-1)))';                                                  % tiempo desde el escalon (1 s por muestra)
yv = q(k0-1:k1);                                                        % desde el ultimo dato antes del escalon
mv = ident3(tv, yv, u(k0) - u(k0-1), 9, mean(q(k0-20:k0-1)), mean(q(k1-14:k1)));
fprintf('PARTE 4: valvula (flujo), escalon de %g V a %g V\n', u(k0-1), u(k0));
imprimir(mv);

%% Figura
figure('Position', [100 100 1050 720]);
subplot(2,2,1); plot(t, y_id, 'b', 'LineWidth', 1.6); hold on; grid on; xlim([0 25]);
yline(0.632*K, '--', '63.2 %'); yline(0.283*K, '--', '28.3 %'); yline(K, ':k');
plot([theta theta+tau], [0 K], 'r', 'LineWidth', 1.2); plot(theta+tau, 0.632*K, 'ko'); plot(theta+tau/3, 0.283*K, 'ko');
xlabel('t [s]'); title('1: FOPDT perfecto: puntos clave y tangente');
subplot(2,2,2); plot(t, y2, 'k', 'LineWidth', 2); hold on; grid on; xlim([0 40]);
plot(t, Ym{1}, 'b--', t, Ym{2}, 'g--', t, Ym{3}, 'r--', 'LineWidth', 1.3);
legend('sistema real (2do orden)', 'Miller', 'Analitico', 'Ziegler-Nichols', 'Location', 'southeast'); xlabel('t [s]'); title('2: tres FOPDT para una misma "S"');
subplot(2,2,3); hold on; grid on; edges = 3:0.4:14;
for i = 1:3, histogram(est(:,i), edges, 'FaceAlpha', 0.45); end
legend(nombres); xlabel('tau estimado [s]'); title('3: variabilidad de tau con ruido');
subplot(2,2,4); plot(tv, yv, 'Color', [0.7 0.7 0.7]); hold on; grid on;
for i = 1:3
    mm = mv.(campos{i});  ym = mv.y0 + mm.K * du_(mv) * (1 - exp(-(tv - mm.theta)/mm.tau)) .* (tv >= mm.theta);
    plot(tv, ym, 'LineWidth', 1.5);
end
legend('medido', 'Miller', 'Analitico', 'Ziegler-Nichols', 'Location', 'southeast'); xlabel('segundos desde el escalon'); title('4: tu valvula (flujo)');

%% ---------------------- funciones locales ------------------------------
function m = ident3(t, y, du, win, y0, yinf)
% Estima K, tau, theta con los tres metodos graficos. du = tamano del escalon de entrada, win = suavizado.
if nargin < 5, y0 = y(1); end
if nargin < 6, yinf = mean(y(end-round(numel(y)*0.05):end)); end
Ts = t(2) - t(1);
ys = movmean(y, win);
dy = yinf - y0;
m.K = dy/du;  m.y0 = y0;  m.du = du;
cruce = @(nivel) cruzar(t, ys, y0 + nivel*dy);
t632 = cruce(0.632);  t283 = cruce(0.283);
ds = diff(ys)/Ts;  [smax, i] = max(ds);                                  % punto de maxima pendiente
t_i = t(i) + Ts/2;  y_i = (ys(i) + ys(i+1))/2;
th_zn  = max(t_i - (y_i - y0)/smax, 0);                                  % la tangente corta la linea base
tau_zn = dy/smax;                                                        % ... y la linea final
m.zn        = struct('K', m.K, 'tau', tau_zn,                  'theta', th_zn);
m.miller    = struct('K', m.K, 'tau', max(t632 - th_zn, eps),  'theta', th_zn);
tau_an      = 1.5*(t632 - t283);
m.analitico = struct('K', m.K, 'tau', tau_an,                  'theta', max(t632 - tau_an, 0));
end

function tc = cruzar(t, ys, nivel)
% primer instante en que la curva (creciente) alcanza 'nivel', con interpolacion lineal
j = find(ys >= nivel, 1);
if isempty(j), tc = NaN; return; end
if j == 1, tc = t(1); return; end
tc = t(j-1) + (nivel - ys(j-1)) * (t(j) - t(j-1)) / (ys(j) - ys(j-1));
end

function imprimir(m)
fprintf('   %-16s K = %.4f   tau = %.3f s   theta = %.3f s\n', 'Miller', m.miller.K, m.miller.tau, m.miller.theta);
fprintf('   %-16s K = %.4f   tau = %.3f s   theta = %.3f s\n', 'Analitico', m.analitico.K, m.analitico.tau, m.analitico.theta);
fprintf('   %-16s K = %.4f   tau = %.3f s   theta = %.3f s\n', 'Ziegler-Nichols', m.zn.K, m.zn.tau, m.zn.theta);
end

function d = du_(m)
d = m.du;
end
