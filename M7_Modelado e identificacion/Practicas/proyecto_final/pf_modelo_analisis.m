% PROYECTO FINAL - MODELO DEL MOTOR: ANALISIS (no usa la myDAQ; lee pf_modelo_datos.mat de pf_modelo_adquisicion).
% 1) Curva estatica: velocidad en regimen permanente contra ciclo de trabajo (ganancia y no linealidad).
% 2) Modelo dinamico de primer orden ajustado por minimos cuadrados con la PRBS (experimento B):
%        y(k) = a*y(k-1) + b0*u(k) + b1*u(k-1) + c        y = pulsos/s,  u = ciclo de trabajo (0 a 1)
%    de donde  tau = -Ts/ln(a)  y  K = (b0+b1)/(1-a)  [pulsos/s por unidad de ciclo de trabajo].
%    El termino c absorbe el punto de operacion (el motor no es lineal en todo el rango).
% 3) Validacion con la PRBS independiente (experimento C): simulacion libre del modelo y comparacion con lo medido.
clear; clc; close all;
load('pf_modelo_datos.mat');
vel = @(c, t) diff(c) ./ diff(t);              % pulsos/s de cada muestra
vA = vel(cA, tA);  vB = vel(cB, tB);  vC = vel(cC, tC);
Ts = mean([diff(tB) diff(tC)]);
fprintf('Ts real: media %.4f s, desviacion %.4f s\n', Ts, std([diff(tB) diff(tC)]));

%% 1) Curva estatica
nsk = 15;                                      % muestras de acomodo que se descartan en cada escalon (0.75 s)
vm = zeros(size(nivA));  vs = vm;
for i = 1:numel(nivA)
    idx = (i-1)*nA + (nsk+1:nA);
    vm(i) = mean(vA(idx));  vs(i) = std(vA(idx));
end
fprintf('\nCurva estatica:\n  ciclo [%%]   pulsos/s   (desv. entre muestras)\n');
fprintf('   %5.0f     %7.0f     (%.0f)\n', [100*nivA; vm; vs]);
vest = interp1(nivA, vm, niveles);             % velocidad estatica en los niveles de la PRBS
Kest = (vest(2) - vest(1)) / diff(niveles);
fprintf('Pendiente estatica entre %.0f %% y %.0f %%: %.0f pulsos/s por unidad de ciclo\n', 100*niveles(1), 100*niveles(2), Kest);
figure;  errorbar(100*nivA, vm, vs, 'o-', 'LineWidth', 1.2);  grid on;
xlabel('ciclo de trabajo [%]');  ylabel('pulsos/s');  title('Curva estatica del motor (sin freno)');

%% 2) Modelo dinamico (PRBS, experimento B)
k0 = 11;                                       % se descartan las primeras muestras (acomodo desde el barrido)
[theta, rmse1] = ajusta(vB, uB, k0);
a = theta(1);  b0 = theta(2);  b1 = theta(3);  c = theta(4);
K = (b0 + b1) / (1 - a);
if a > 0 && a < 1, tau = -Ts / log(a); else, tau = NaN; end
fprintf('\nModelo ajustado (Ts = %.4f s):\n  a = %.4f   b0 = %.2f   b1 = %.2f   c = %.1f\n', Ts, a, b0, b1, c);
fprintf('  constante de tiempo tau = %.3f s\n  ganancia dinamica K = %.0f pulsos/s por unidad de ciclo (estatica: %.0f)\n', tau, K, Kest);
fprintf('  error de prediccion a 1 paso (identificacion): RMSE = %.1f pulsos/s\n', rmse1);

save('pf_modelo_parametros.mat', 'a', 'b0', 'b1', 'c', 'K', 'tau', 'Ts', 'Tpwm', 'niveles', 'rmse1');   % lo usa el filtro de Kalman

%% 3) Validacion con los datos independientes (experimento C) y con los propios (B)
[yB, fitB, rmseB] = simula(theta, vB, uB, k0);
[yC, fitC, rmseC] = simula(theta, vC, uC, k0);
fprintf('\nSimulacion libre (el modelo no ve la velocidad medida):\n');
fprintf('  identificacion (B): ajuste %.1f %%, RMSE %.1f pulsos/s\n', fitB, rmseB);
fprintf('  validacion     (C): ajuste %.1f %%, RMSE %.1f pulsos/s\n', fitC, rmseC);
figure;
subplot(2, 1, 1);  plot((0:numel(vB)-1)*Ts, vB, (k0-1:numel(vB)-1)*Ts, yB, 'LineWidth', 1);  grid on;
ylabel('pulsos/s');  title(sprintf('Identificacion (B): ajuste %.1f %%', fitB));  legend('medido', 'modelo');
subplot(2, 1, 2);  plot((0:numel(vC)-1)*Ts, vC, (k0-1:numel(vC)-1)*Ts, yC, 'LineWidth', 1);  grid on;
ylabel('pulsos/s');  xlabel('t [s]');  title(sprintf('Validacion con datos independientes (C): ajuste %.1f %%', fitC));  legend('medido', 'modelo');

function [theta, rmse] = ajusta(y, u, k0)
    % Minimos cuadrados de y(k) = a y(k-1) + b0 u(k) + b1 u(k-1) + c
    k = k0:numel(y);
    Phi = [y(k-1)', u(k)', u(k-1)', ones(numel(k), 1)];
    theta = Phi \ y(k)';
    rmse = sqrt(mean((y(k)' - Phi*theta).^2));
end

function [ys, fit, rmse] = simula(theta, y, u, k0)
    % Simulacion libre: parte de la velocidad medida en k0-1 y solo usa la entrada u.
    a = theta(1);  b0 = theta(2);  b1 = theta(3);  c = theta(4);
    k = k0:numel(y);
    ys = zeros(1, numel(k));  prev = y(k0-1);
    for i = 1:numel(k)
        prev = a*prev + b0*u(k(i)) + b1*u(k(i)-1) + c;
        ys(i) = prev;
    end
    ym = y(k);
    rmse = sqrt(mean((ym - ys).^2));
    fit = 100 * (1 - norm(ym - ys) / norm(ym - mean(ym)));
end
